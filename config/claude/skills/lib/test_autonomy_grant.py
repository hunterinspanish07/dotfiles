#!/usr/bin/env python3
"""Behavior tests for autonomy-grant: its lit workspace seam, and the proof `complete` asks for.

`lit workspace` text is the only surface. A caller that still passes `--json` must
fail here, because that flag is an unknown flag and the grant check must not depend
on it.

In a project that uses demos, a ticket is recorded complete only once `demos` accepts
its proof for the merged commit. What makes proof acceptable is tested with `demos`
itself; `CompleteWithRealDemos` runs the real command, so the two are seen to agree.
"""

import importlib.util
import json
import os
import shutil
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "autonomy-grant.py"

WORKSPACE_TEXT = """\
workspace_id: ws-test
issue_prefix: example
git_common_dir: /tmp/repo/.git
traces_dir: http://example.test:9/traces
"""


def load_module():
    spec = importlib.util.spec_from_file_location("autonomy_grant", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_fake_lit(directory, body):
    path = Path(directory) / "lit"
    path.write_text(body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


class ParseWorkspaceText(unittest.TestCase):
    def test_reads_workspace_id_and_keeps_colons_in_values(self):
        fields = load_module().parse_workspace_text(WORKSPACE_TEXT)
        self.assertEqual(fields["workspace_id"], "ws-test")
        self.assertEqual(fields["traces_dir"], "http://example.test:9/traces")

    def test_rejects_a_non_field_line(self):
        with self.assertRaises(ValueError) as caught:
            load_module().parse_workspace_text("This is a preamble\n")
        self.assertIn("not 'key: value'", str(caught.exception))

    def test_rejects_empty_output(self):
        with self.assertRaises(ValueError):
            load_module().parse_workspace_text("\n")


class ResolveAgainstFakeLit(unittest.TestCase):
    def run_status(self, lit_body):
        with tempfile.TemporaryDirectory() as tmp:
            write_fake_lit(tmp, lit_body)
            grant_dir = Path(tmp) / "grants"
            env = os.environ.copy()
            env["PATH"] = tmp + os.pathsep + env.get("PATH", "")
            return subprocess.run(
                [str(SCRIPT), "--dir", str(grant_dir), "status"],
                capture_output=True,
                text=True,
                env=env,
            )

    def test_status_reads_text_and_refuses_json(self):
        # The fake fails closed on --json. A script that still passes the flag
        # cannot reach the "no grant" result this asserts.
        lit = textwrap.dedent(
            """\
            #!/bin/sh
            if [ "$1" = "workspace" ] && [ "$2" = "--json" ]; then
              echo "unknown flag: --json" >&2
              exit 2
            fi
            if [ "$1" = "workspace" ]; then
              printf '%s\\n' 'workspace_id: ws-test' 'issue_prefix: example'
              exit 0
            fi
            echo "unexpected: $*" >&2
            exit 2
            """
        )
        proc = self.run_status(lit)
        self.assertEqual(proc.returncode, 3, proc.stderr)
        self.assertIn("ws-test", proc.stdout)

    def test_malformed_workspace_text_fails_loud(self):
        lit = textwrap.dedent(
            """\
            #!/bin/sh
            echo "not a field"
            exit 0
            """
        )
        proc = self.run_status(lit)
        self.assertEqual(proc.returncode, 4)
        self.assertIn("not 'key: value'", proc.stderr)
        self.assertNotIn("no active autonomy grant", proc.stdout + proc.stderr)


TICKET = "example-probe-abc"
COMMIT = "0123456789abcdef0123456789abcdef01234567"


class Project:
    """A throwaway project with an active grant, and stand-ins for `lit` and `demos`."""

    def __init__(self, folder, uses_demos):
        self.folder = Path(folder)
        self.root = self.folder / "Example"
        self.worktree = self.root / ".claude" / "worktrees" / "w"
        self.worktree.mkdir(parents=True)
        self.bin = self.folder / "bin"
        self.bin.mkdir()
        self.asked = self.folder / "asked"
        self.path = str(self.bin) + os.pathsep + "/usr/bin:/bin"
        if uses_demos:
            (self.root / "demos.toml").write_text('folder = "."\n')
        self.command(
            "lit",
            f"printf '%s\\n' 'workspace_id: ws-test' 'git_common_dir: {self.root}/.git'",
        )
        self.command("python3", f'exec {shutil.which("python3")} "$@"')
        done = self.grant("grant", "--scope", f"{TICKET} example-probe-next")
        assert done.returncode == 0, done.stderr

    def command(self, name, shell):
        path = self.bin / name
        path.write_text(f"#!/bin/sh\n{shell}\n")
        path.chmod(0o755)

    def demos_answers(self, code, said):
        self.command("demos", f"echo \"$@\" > {self.asked}\necho '{said}'\nexit {code}")

    def grant(self, *arguments):
        return subprocess.run(
            [str(SCRIPT), "--dir", str(self.folder / "grants"), *arguments],
            cwd=self.worktree, env=os.environ | {"PATH": self.path},
            capture_output=True, text=True,
        )

    def completed(self):
        return json.loads(self.grant("status", "--json").stdout)["completed"]


class CompleteNeedsProof(unittest.TestCase):
    def project(self, uses_demos=True):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return Project(folder.name, uses_demos)

    def test_a_project_without_demos_completes_as_before(self):
        project = self.project(uses_demos=False)
        project.demos_answers(1, "must not be asked")
        done = project.grant("complete", TICKET)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(project.completed(), [TICKET])
        self.assertFalse(project.asked.exists())

    def test_accepted_proof_is_asked_about_the_merged_commit(self):
        project = self.project()
        project.demos_answers(0, "Acceptable")
        done = project.grant("complete", TICKET, "--commit", COMMIT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(project.completed(), [TICKET])
        self.assertEqual(project.asked.read_text().split(), ["check", TICKET, "--commit", COMMIT])

    def test_refused_proof_says_what_is_missing_and_records_nothing(self):
        project = self.project()
        project.demos_answers(1, "  it has no proof")
        done = project.grant("complete", TICKET, "--commit", COMMIT)
        self.assertEqual(done.returncode, 1)
        self.assertIn("it has no proof", done.stderr)
        self.assertEqual(project.completed(), [])

    def test_without_the_commit_it_refuses_and_names_the_flag(self):
        project = self.project()
        project.demos_answers(0, "Acceptable")
        done = project.grant("complete", TICKET)
        self.assertEqual(done.returncode, 4)
        self.assertIn("--commit", done.stderr)
        self.assertEqual(project.completed(), [])

    def test_demos_that_cannot_tell_is_not_a_yes(self):
        project = self.project()
        project.demos_answers(2, "git could not look up the commit")
        done = project.grant("complete", TICKET, "--commit", COMMIT)
        self.assertEqual(done.returncode, 4)
        self.assertIn("could not look up", done.stderr)
        self.assertEqual(project.completed(), [])

    def test_a_broken_lit_is_not_reported_as_missing_proof(self):
        for shell in ("echo broken >&2; exit 1", "echo 'workspace_id: ws-test'"):
            with self.subTest(shell):
                project = self.project()
                project.demos_answers(0, "Acceptable")
                project.command("lit", shell)
                done = project.grant("complete", TICKET, "--commit", COMMIT)
                self.assertEqual(done.returncode, 4, done.stderr)
                self.assertIn("lit workspace", done.stderr)
                self.assertFalse(project.asked.exists())

    def test_an_unreadable_grant_is_not_reported_as_missing_proof(self):
        project = self.project()
        (project.folder / "grants" / "ws-test.json").write_text("{")
        done = project.grant("complete", TICKET, "--commit", COMMIT)
        self.assertEqual(done.returncode, 4, done.stderr)
        self.assertIn("cannot read the grant", done.stderr)

    def test_a_missing_demos_command_is_not_a_yes(self):
        project = self.project()
        done = project.grant("complete", TICKET, "--commit", COMMIT)
        self.assertEqual(done.returncode, 4)
        self.assertIn("demos", done.stderr)
        self.assertEqual(project.completed(), [])


@unittest.skipUnless(
    all(map(shutil.which, ("demos", "lit", "git"))), "needs the real demos, lit and git"
)
class CompleteWithRealDemos(unittest.TestCase):
    """The same promises with nothing standing in: real tickets, proof and commits."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()
        self.root = self.folder / "Example"
        self.root.mkdir()
        who = {f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER")
               for k, v in (("NAME", "Test"), ("EMAIL", "test@example.com"))}
        self.env = os.environ | who | {"DEMOS_HOME": str(self.folder / "kept")}
        self.run_("git", "init", "-q", "-b", "main")
        self.before = self.commit("before")
        self.merged = self.commit("the ticket")
        self.run_("lit", "init", "--skip-agents", "--skip-hooks")
        (self.root / "demos.toml").write_text('folder = "."\n')
        self.ticket = self.run_("lit", "new", "--title", "A thing", "--topic", "probe").split()[0]
        self.assertEqual(self.grant("grant", "--scope", self.ticket).returncode, 0)

    def run_(self, *command):
        return subprocess.run(command, cwd=self.root, env=self.env, check=True,
                              capture_output=True, text=True).stdout

    def commit(self, message):
        self.run_("git", "commit", "-q", "--allow-empty", "-m", message)
        return self.run_("git", "rev-parse", "HEAD").strip()

    def grant(self, *arguments):
        return subprocess.run([str(SCRIPT), "--dir", str(self.folder / "grants"), *arguments],
                              cwd=self.root, env=self.env, capture_output=True, text=True)

    def add_nothing_to_see(self, tested, *more_checks):
        proof = self.folder / "proof.json"
        proof.write_text(json.dumps({
            "commit": tested, "where": "https://staging.example.com",
            "tested_at": "2026-12-28T14:05:00-05:00", "tested_by": "a tester",
            "changed": "The nightly job is faster.",
            "evidence": {"kind": "nothing to see", "reason": "Nobody sees the nightly job."},
            "checks": [{"outcome": "passed", "check": "Run it", "saw": "Two seconds"},
                       *more_checks],
            "wording": [],
        }))
        self.run_("demos", "add", self.ticket, "--from", str(proof))

    def complete(self):
        return self.grant("complete", self.ticket, "--commit", self.merged)

    def test_no_proof(self):
        done = self.complete()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("has no proof", done.stderr)

    def test_proof_of_an_older_build(self):
        self.add_nothing_to_see(self.before)
        done = self.complete()
        self.assertEqual(done.returncode, 1, done.stderr)

    def test_a_failed_check(self):
        self.add_nothing_to_see(
            self.merged, {"outcome": "failed", "check": "Run it twice", "saw": "It stopped",
                          "said": "Stopped"})
        done = self.complete()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("Run it twice", done.stderr)

    def test_a_reasoned_nothing_to_see(self):
        self.add_nothing_to_see(self.merged)
        done = self.complete()
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_later_build_that_has_the_commit(self):
        self.add_nothing_to_see(self.commit("somebody else's ticket"))
        done = self.complete()
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
