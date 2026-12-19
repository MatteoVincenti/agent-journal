---
name: journal-retro
license: MIT
description: End-of-session capture for the development journal. Use when a session is ending or the owner says "retro", and the session found a bug cause, a command that works, a decision or a dead end that a later session would need. Proposes at most three briefs, waits for the owner's yes, then records them.
---

# Journal retro

Needs the `journal` skill, already set up: its `SKILL.md` names the tool in `$J` and the brief format. Read it first. If it still holds `{{VAULT}}`, stop and say the journal is not set up.

## Steps

1. **Look back.** Go through what this session did. A candidate is something a later session would waste time without: the cause of a failure, a command or option that works, a decision with its reason, a dead end and why. Routine work, preferences and anything you did not check are not candidates.
2. **Check for duplicates.** For each candidate run `python3 "$J" find` with two to six English words. If a note already says it, drop the candidate, unless you extend, correct or contradict it: then name its ID in the brief.
3. **Draft at most three briefs** in the format of the journal skill: What happened, What to do next time, Evidence. Mark what you did not check as "Unverified:". Keep a brief to what it proves: no logs, no conversation, no secret.
4. **Show them and wait.** Print each brief with its project and type. Do not run `add` before the owner answers yes. The owner may drop or edit a brief.
5. **Record** each approved brief with `add`. If `add` fails, nothing was recorded: tell the owner what it printed.

## Rules

- Zero briefs is a valid result. Say "Nothing worth recording" and stop. Do not invent a lesson to have something to show.
- Prefer one brief that is verified over three that are not.
- Do not record work on the journal itself.
