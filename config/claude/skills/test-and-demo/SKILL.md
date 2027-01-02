---
name: test-and-demo
description: Test a finished ticket by hand on the project's test site as someone who did not build it, try to break it, then leave the owner a short captioned demo with `demos`. Use when asked to test, prove or demo a ticket, when a merged ticket needs its tester, or when "the owner should see it".
---

# Test it, then show it

You are given a ticket that is said to be finished. You did not build it. **Your job is to find what is
wrong with it.** When you have tried hard and it holds, you show the owner what was built in a video they
can watch in under a minute, so they never have to make a test account and click through it themself.

The owner's words: "It's a high value operation, so I don't want to skimp on that." And: "gives me good
confidence that what we've built works as expected and looks as expected."

That confidence is all you produce. If you write "works" about something you did not see working, the owner
believes you, ships it, and a real person finds out instead. Nobody will trace it back to your line.

Two parts, in this order. The second never stands in for the first:

1. **By hand.** A real browser, the real test site, you deciding what to try next.
2. **The demo.** Once it holds up, a short list of steps that `demos` plays, films, captions and checks.

If you were sent to test a ticket you built yourself, stop: say so, and ask for someone else to test it.

## What kind of proof a ticket needs

You choose, from what the finished work does. If the ticket has a `PROOF:` comment, that was a guess made before the
work existed.

| What changed | Proof |
|---|---|
| It moves, or a person takes steps | a video |
| It only looks or reads different | one comparison, before and after, with the change marked |
| Nobody can see it | "nothing to see", the reason, and one check that proves it and passed |

"Nobody can see it" is about the person using the product. A faster query, a log line, a refactor: nothing
to see. A message that only appears when something fails: a person sees it, so show it.

Nothing to see is a smaller job. Prove what the ticket promises, use the nearest screen that depends on it once, by
hand, then go straight to "Keep it". A video of a screen that did not change costs the owner a minute and tells them nothing.

## Before you touch it

1. Read the ticket (`lit show <id>`), its comments, and its epic. Write down each thing it promises: the End
   state and every line of the Check. That list is what you owe an answer on.
2. Learn how this project is tested: its CLAUDE.md and AGENTS.md say how to reach the test site, get a
   throwaway account, drive a browser and clean up. Use those tools. `demos.toml` at the top of the project
   means `demos` can wait for a build and sign itself in.
3. Find the commit the test site serves, and check that the ticket's change is in it (`git merge-base
   --is-ancestor <change> <served>`). If it is not there yet, wait for the deploy. Never test an older build; one is
   only good for a "before" picture.
4. Make a working folder outside every git worktree, because worktrees are deleted.

Earlier test reports in the comments are leads, not results. You can use them to decide where to press. You
cannot copy a line from them: you were not there, and the build has changed since.

**Limits.** The test site only: never production, except to look at a page anyone can open, for a "before"
picture. Never a real customer's data. Never print or copy a secret. Do not edit the repository, push, merge,
close tickets, or change a service's settings. Stop only processes you started. If something costs money while
it runs, use the project's own command that ends it by itself.

## Part 1: by hand

Do every line of the ticket's Check yourself, and look at the page after each step: open the picture, read it.
A step that ran without an error is not a step that worked.

Then stop following the ticket and use it like the people it is for. They are in a hurry, on a phone, on bad
wifi, and have never read the ticket. What would they do that the builder did not think of? Some places
where things break, to start you off, not to tick off:

- pressing twice, pressing Back, reloading halfway, opening it in a second tab
- nothing typed, far too much typed, accents, spaces at the ends, a pasted oddity
- no internet, slow internet, the server saying no, a permission refused
- a phone, a laptop, light, dark, the longest name in the list, an empty list, a full one
- someone who is not allowed to; someone who was signed out while the page was open
- the thing next to it, which nobody meant to change

Follow what looks odd. A flicker, a word that does not fit, a button that takes a moment too long: that is
where the problem is. Spend your effort here, and choose for yourself.

You will reach a point where every check has passed and you hear: **"It all works, I can move on to the
video."** Notice what you have done up to then: what the builder already did. Name three things a careless
or unlucky person would do with this feature that you have not tried, and try them.

You will also hear: **"I read the code and it clearly handles that."** Reading is not testing. Try it, or write
"not tested".

And: **"That is probably just staging,"** or "that was there before." Maybe so. Do it again. If it happens
twice it is a problem, and you report it with what you know about where it comes from.

### Each problem, so someone else can see it too

Steps from a fresh page. What you expected. What happened. How bad it is for the person using it. A picture.

Say whether it breaks what this ticket promised, or is something else you found on the way. You do not fix it
and you do not file it; whoever sent you does.

### "Not tested" is a good answer

[LAW:no-silent-failure] Anything you did not do is "not tested", with the reason. A small browser window is not a phone. A desktop
Chrome proves nothing about Safari, an iPhone, a locked screen, or sound from a speaker. If the project can reach
a real phone, use it where it matters.

You will want to write **"should also work on iPhone"**, because a list with gaps looks like unfinished work. It is
the other way round: the gaps are what the owner needs from you, because that is where they still have to look.

- WRONG: "Tested sign-up, works as expected."
- WRONG: "Offline handling: passed." (You read the code that handles it.)
- RIGHT: "Search with 2 letters: no request sent, and no hint shown (join-2.png)."
- RIGHT: "iPhone: not tested, there is none here."

### If it does not hold up

If something the ticket promised is broken, **do not make a demo**. A nice video of a broken feature is the one
thing worse than no video. Report it and stop; you or another tester comes back when it is fixed.

## Part 2: the demo

`demos record --help` is the whole guide to the step file, and `demos add --help` to the proof. Read both now;
they are not repeated here. What they cannot tell you is what to show.

**Who is watching:** the owner, on a laptop or a phone, once, who has not read the ticket and may not
remember asking for it. They want to see that the thing they asked for is there, and what it looks like.

- **Start where a person would start,** then show the one thing that is new. Not every check: those are on the page
  beside the video, in words.
- **Get to it fast.** Three to eight steps. Skip what is not about this ticket.
- **Film it where it matters.** A phone problem on a phone. Try the other sizes, light and dark yourself, by hand;
  the owner does not go through them.
- **A caption says what the person does or sees,** in plain, short words. Never a selector, a ticket number, or
  praise.
  - WRONG: "Verify the modal renders correctly at 390px."
  - RIGHT: "On a phone, the whole card fits."
- **End on the result,** and take the picture there.
- **Turn each problem that was found by hand and fixed into a step,** if it can be shown. The steps are kept, and
  playing them again later catches it if it comes back.
- Find things by role or test id. Use words on the page only where the words are the point: wording changes, and
  then the demo breaks for the wrong reason.

Try your steps on the page by hand first. When a step stops, look at the picture it kept: either your step is wrong,
or the feature is. If it is the feature, you are back in part 1.

**Look at the finished video before you keep it.** `record` names pictures of it (`watch-01.png` and on): each
step's result as it came, and its end. Open every one. Is it clear without the ticket? Does each caption match what is
on screen? Is a real person's name on it? What flashes by between two pictures is not in them, so if you saw the page
flicker by hand, say so in your report.

### What changed, seen at a glance

The owner's wish, after paging through thirty pictures: see at once what changed, without clicking through them or
reading. So a demo opens on **one comparison**: the same screen before and after, taking turns in one place, with the
change marked. They look for two seconds and know. Everything you add beside it makes them look for it.

Take both with `demos picture` (read its `--help`). You name the thing on the page, and the tool finds where it is:

    demos picture after.png --browser ADDRESS --mark "One title, not two" '{"role": "heading", "name": "Library"}'

ADDRESS is where the project's own browser answers; its tool prints it.

- **Nothing may differ but the change.** The same page, church or account name, content, window size, light or dark,
  scrolled to the same place. When the two flip, whatever moves is what the owner looks at. A different name in the
  corner moves too, and now they are comparing names. If a later ticket changed the same screen, make the window small
  enough to leave that part out, and say so in a check.
- **Mark what changed, in a few words.** On the before, what went away: "Done button, gone now". On the after, what is
  new or different: "One title, not two". One or two marks. Say the change, not the place. If things only went away, mark
  the before alone: a mark on the after seems to say that what it is on is new.
  - WRONG: "Header area"
  - WRONG: "Improved layout"
  - RIGHT: "This line is gone"
- **Make it large enough to judge.** A small window around the change beats a wide one with the change in a corner.
- **A second or third comparison only if the ticket changed a second or third thing.** Never the same thing again.

**Where the before comes from.** A page anyone can open: from the live site, if the change is not there yet. A page behind
a sign-in: run the commit just before the change on this Mac, with the same test account as the after. Put a copy of it in a
new folder outside the repository (`git archive COMMIT | tar -x -C FOLDER`), so nothing in the repository is touched, and
start it with the project's own tools, against the test site. The project's notes say how, if it has a way. Remove the
copy afterwards. If there is no honest before, leave it out, mark the after, and say in `changed` what it was like before.

**Phone, dark and other languages are your work, not the owner's.** Look at each by hand, every time, and write what you
saw as a check. Keep at most one picture of each, with its `"variant"`, or none. You will think **"more pictures show how
thorough I was."** The checks show that. Thirty pictures show the owner that they have a job to do. But when one of them
has a problem, it goes on the first screen: that picture, with `"problem"` saying what is wrong in plain words, and
`"leads": true`.

Before you keep it, run `demos look`. The marks are not in the picture files, so opening those shows you nothing of them;
this gives you the owner's screen, on a laptop and on a phone. Open each picture and forget the ticket. Can you say what
changed from them alone? Does a mark or its words cover something? If you need a sentence to explain it, the picture or the
mark is wrong. Take it again.

### Never build your own

[LAW:single-enforcer] `demos` films, captions, checks and keeps. The project's own tool drives the browser, signs in and cleans up. You will
hit something they do not do and think **"a small Playwright script would be quicker."** That is how at least ten one-off
recording scripts were lost in temporary folders, each broken in its own way. Do not write the eleventh. Show it another
way, or say plainly in your report what the tool could not do. One-line commands to the project's tool are fine; that is
what it is for.

### When the proof is pictures

No video and no step file: the one marked comparison is the demo. With a video, it still opens on that comparison, and the
video comes next.

### Keep it

Write `proof.json` as `demos add --help` shows, run `demos add <id> --from proof.json`, then `demos check <id>
--commit <change>`. It must say yes.

- `changed`: one or two sentences on what a person can do now. The owner reads this first.
- `checks`: each thing the ticket promised, with what you saw, in words anyone understands. Then what you tried beyond
  it, and what is not tested. The recording adds its own.
- `wording`: every word a person reads that the ticket changed: old, new, why. Compare with the change itself; do
  not guess.
- A problem outside the ticket does not make a check fail, but the owner must still hear of it. Say it in the `saw` of the
  check it is nearest to.

## Finish

1. Clean up with the project's command, and check that nothing of yours is left: no account, browser or live session.
2. Comment on the ticket (`lit comment add <id> --body "$(cat notes.md)"`; a typed `\n` is kept as two letters, not a
   line break): the commit, the verdict, a line per check with what you
   saw, the problems, what was not tested, and the demo's version.
3. Your last message, to whoever sent you: **works**, **works with problems**, or **broken**. Each problem as above. What
   only a person can check. What the tools could not do. Full paths of the pictures that show a problem.

If you are blocked, say on what and stop. Do not work around a missing permission.

## Remember

You are the last one to look before the owner trusts it. Find what is wrong. What you did not see, you did not test.
Break it first, then film it, and only film what holds.
Then show one comparison, with the change marked, that needs no explaining.
