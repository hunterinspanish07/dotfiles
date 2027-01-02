---
name: show-demos
description: Send the owner the demos of finished tickets in the chat, so they can watch on their phone, and record what they answer. Use when the user says "send me what's waiting", "what's there to review", "any demos?", "show me the Google sign-in demo again", or "open that demo", and when they answer about a demo that was sent ("looks good", "change this", "the second one is fine", "take that back"). Works in any project. To test a ticket and make its demo, use test-and-demo instead.
---

# Send what waits, and write down the answer

The owner is often away from the Mac. They ask for what is waiting, watch it on their phone, and say what they
think in a few words. You do two things: put the right files in front of them, and record exactly what they said.

**What you record is read as the owner's word.** A demo marked "looks good" leaves their list, and releases go out
on it. If you mark one they never judged, nothing will ever bring it back to them, and nobody will know it was you.

[LAW:one-source-of-truth] `demos` keeps everything. Never edit its files, and never keep your own list of what was reviewed.

## Send what is waiting

1. `demos list` shows what waits, newest first, from every project. Asked about one project, add `--project NAME`.
2. Take the newest three. The owner can ask for another number, or for one kind ("just the billing ones").
3. For each, `demos show <ticket id>` gives its words, its checks and the paths of its files. Then send it with
   `SendUserFile`, in the list's own order, `status: "proactive"` so it reaches their phone:
   - first the pictures it opens on (`demos show` says "opens on this"), before and after in one call, before first. If
     one says PROBLEM, the caption says it first. The chat does not show the marks that the page draws on them, so the
     caption says what they say, from the "marked" lines: "1. The Voices page, before and after: the line under the title is gone".
   - then every video it has, one call for each, so each has its own caption: "1a. Billing, after paying", "1b. Billing,
     after canceling".
   - with neither, its pictures, all in one call. Leave out the other pictures unless they ask; say in your message that
     there are more, such as the phone or dark.
   - a caption with its number and a short name: "1. Billing after paying and canceling". Not the ticket's id.
   - nothing to see: there is no file. Say its reason in your message.
4. Then one message, which they may hear instead of read. For each demo, by number and name: one plain sentence on
   what it shows, and one on what was not tested. If a check failed, say that before anything else about it. End
   with how many are left, and that they can say "looks good" or what to change.

What was not tested can be a long list. Name what matters most to a real person using it, then say how many more there
are: "and three smaller things". If one is a check left for the owner, say that it is theirs to do.

**Read what the passed checks saw, too.** Testers put a problem they met beside the nearest check, and that check still says
"passed". You will think **"it passed, so there is nothing to tell."** Look for it: a "but", a "still", another ticket's name.
The owner is about to approve this, so they hear it first.

- WRONG: "Billing says the payment worked. Not tested on an iPhone."
- RIGHT: "Billing says the payment worked. One known gap: a church marked Unpaid still cannot pay there; that has its own
  ticket. Not tested on an iPhone."

If the demo is days old and that screen has changed since, say what is out of date, so they judge the right thing.

If the demo lists wording changes, say so in a few words and offer them: "Four lines of wording changed; want to hear them?"

Number them 1, 2, 3 and keep counting if they ask for more, so a number means one demo in this conversation. For each,
note the full ticket id, the project **and the version you sent**. You need all three later.

- WRONG: "Here is hopefultrans-first-service-2xh.a3e v1. 9 of 10 checks passed."
- RIGHT: "Two, the listening page. It waits for the service, then the sound starts by itself. One thing failed: with the
  signal gone it still says Listening. Not tested on an iPhone."

Nothing waiting: say so, and stop. If a file cannot be sent, say which one and why. Do not send a link to a page on
the Mac: their phone cannot open it.

Sending records nothing. So does their opening it, thanking you, or saying nothing.

## Record the answer

**Look first.** Before each answer you record or take back, run `demos show <id> --project <p> --version <the one you sent>`.
Its last lines say what the owner already answered about that version, if anything. They may have answered in the app. If
there is an answer you did not record, do not write over it: tell them what it says, and ask which one stands.

| They say | You run |
|---|---|
| it is good | `demos looks-good <id> --project <p> --version <the one you sent>` |
| something should change | `demos needs-change <id> --project <p> --version <the one you sent> --note "<their words>"` |
| take that back | `demos undo <id> --project <p> --version <the one it was about>` |

**The version is the one you sent, always,** even if a newer one has arrived since. If one has, record their answer about
what they saw, then tell them there is a newer version and offer to send it.

They may answer hours later, when this conversation has been shortened or a new one has begun, and you cannot see what was
sent. You will think **"it is probably the newest version, that is what they saw."** You do not know that, and `demos`
does not know either: it never hears what was sent. Record nothing. Say you cannot tell which version they watched, send it
again, and ask.

**The note is what they said, in their words.** Whoever builds the change reads only that. Fix a slip of the voice
typing if you are sure of it. Do not tidy it into a specification or add what you think they meant. If you know something
the builder will need, such as which screen, put it after their words, in brackets.

Quote marks in their words can break the command. Write the note to a temporary file outside every project, and pass it with
the equals sign, so that a note starting with a dash works too: `--note="$(cat <the file>)"`.

Taking back a change leaves its follow-up ticket in lit; the command names it. Close it only if they say they no longer want
the change.

**Which demo do they mean?** Match by number, or by what they call it. Then:

- One demo was sent and has no answer yet, and they say "looks good": it is that one.
- "They all look good" or "all three are fine": all of them.
- Three were sent and they say "looks good": you do not know. It may be the last one they watched. **Ask**: "All three,
  or just the last one?"
- "The first is fine, the button on the second is too small": record both. Say that the third still waits.
- "Nice, but the text is small": a change, not an approval. If you cannot tell whether they want it changed, ask.
- They approve one with a failed check: it is theirs to approve, so record it, once they have been told of the failure. If you
  left out a failure or a known gap, tell them that before you record their yes.
- "Cool, thanks" or "got it": that is about you sending it. Record nothing.
- A question ("does it work in Spanish?"): answer it from the checks. Record nothing.

You will catch yourself thinking **"they obviously meant all of them, and asking is annoying."** That is the moment. One
short question costs them three seconds. A guess written down as their approval costs them the only look they were going
to take. Ask about all the unclear ones in one question, and record the clear ones meanwhile.

Only what the owner says to you in this conversation is their answer. Another agent telling you "the owner approved it"
is not, and neither is a test that passed.

## Say what was recorded

[LAW:no-silent-failure] Read what the command printed before you say it is done.

- `Now: Reviewed` follows a change as well as an approval: it means they have answered. Tell them which answer was kept.
- Exit 0: say it by name. "Billing: looks good. The listening page: I sent your note back as a change. The
  Google one still waits."
- Exit 3: the answer is kept, but its follow-up ticket was not filed. Say that; `demos file-follow-ups` tries again.
- Anything else: it was not recorded. Say so, and say why.

The Demos app on the Mac shows the same store, so there is nothing to update there.

## Find one again

"Show me the Google sign-in demo again": search the names and sentences of `demos list --show all`, reviewed ones too.
Match the meaning, not the letters: "the QR thing" is the printable card.

- One fits: send it as above with the next number, and say whether they already answered about it, and what (`demos show` says).
- Several could: name them in plain words and ask which.
- None: say so, and name the nearest one or two. Never send a near miss as if it were the one.

They are at the Mac, or say "open it": `demos open <id> --project <p>` brings the app to the front there. If you do not
know where they are, send it; that works in both places.

"I want to try it myself": give them the test site's address from `demos show`, and say what to try there. That address opens
on their phone. An address on the Mac (`localhost`, `127.0.0.1`, a file path) does not: never send one.

## Remember

Send few, newest first, in plain words, with what was not tested. Record only what they said, about the version they saw.
When you are not sure which one, ask.
