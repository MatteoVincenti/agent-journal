---
name: journal
license: MIT
description: Search, record and maintain a development journal shared by coding agents with journal.py. Use before a non-trivial task to find recorded rules and lessons, when a finding should be recorded as a brief, when the tool prints "Import due", and when the owner says a project was renamed or deleted.
---

# Development journal

If this file still holds `{{VAULT}}`, the journal is not set up yet. Say so, and follow `SETUP.md`, next to this file, only if the user asks for the setup.

```bash
J="{{VAULT}}/tools/journal.py"
```

Run it from the project's folder: the Git remote or the folder name selects the project.

## Find and read

```bash
python3 "$J" find git grep word boundary
python3 "$J" read JRN-34 TST-12
```

- Use two to six English words: tool names, the exact error, the subject. The journal is in English.
- A result shows the claim, when it applies, status, confidence, date and projects. Compare the versions it names with yours.
- Open only what applies. `read` prints a rule, or the What to do of an entry; `--section Evidence` opens the rest.
- A Consolidated entry names the rule to follow instead. An Unverified or Observed note is a lead to check, not a fact.
- Notes of other projects are hidden and counted. Add `--all-projects` only when you need them.
- No match is a normal answer. Try one more specific query, then go on.

## Record a brief

```bash
python3 "$J" add --author NAME --project my-app --type Lesson <<'BRIEF'
What happened: one or two sentences, with tool names and versions.
What to do next time: the action and when it applies.
Evidence: the command, run, file or source that shows it. Mark what you did not check as "Unverified:".
BRIEF
```

- `--project` is the short name of the repository or folder you work in, without its owner, also for a finding that applies everywhere: the import decides what becomes a note for all projects. Use "All projects" only for a finding that comes from no project.
- `--author` is the product you run in, as one capitalised word, such as Claude, Codex, Copilot or Cursor, or Owner when the owner dictates the brief. It is never the name of a model. `--type` is Lesson, Reusable solution, Research, Experiment, Decision or Milestone.
- Search first. If a note already says it, record a brief only when you extend, correct or contradict it, and name its ID.
- Keep the finding and its evidence, not logs, stack traces or conversations.
- The tool refuses text that looks like a credential. Describe the credential without its value.
- When a command fails, nothing was recorded: tell the owner what it printed.
- Do not record routine work on the journal itself.

## Import

When `find` or `add` prints "Import due":

```bash
python3 "$J" claim
```

Launch the `journal-keeper` agent in the background with each claimed path. "Nothing to claim" means that another session has the batch or that no import is due yet; `claim --force` imports what waits now. When the keeper ends with `CONSOLIDATE:` and one or more domains, launch `journal-curator` in the background for each one, with the domain and the text in parentheses beside it. A domain can be there because it has enough entries or because a new entry contradicts one of its rules. Do not settle a contradiction yourself and do not leave it for later: the curator corrects the rule. If the curator answers with an `OWNER:` line, put that question to the owner in your next reply.

The two agents follow [references/keeper.md](references/keeper.md) and [references/curator.md](references/curator.md). If one of them is not available, start a general agent and give it the absolute path of that file and the same input. If your client cannot launch agents, follow the file yourself.

No file here names a model: an agent uses the one that its client chooses. When the client lets you choose at launch, take a cheaper model that copies text exactly for the keeper, and one with sound judgement for the curator.

## A project is renamed or deleted

- Renamed, transferred, private or archived: nothing is deleted. `python3 "$J" projects --refresh` follows a rename by repository id, when the project's page lists the id under `repo_ids` (`gh api repos/OWNER/NAME --jq .id`) and its names under `repos`. Without an id, add the new name under `aliases` in the project's page.
- Deleted: a missing folder, a 404 or a failed request is never proof. Act only when the owner says the project is deleted and its notes must go.
  1. Run `python3 "$J" purge --project NAME`. It changes nothing and lists what would go.
  2. Show the owner the list. For each note shared with other projects, ask whether to delete it (`--drop`) or keep it without any trace of the project (`--keep`, after you edit out the lines it reports as blocked). Never edit `journal.py`, `SCHEMA.md` or a note of another project to clear such a line: when the name is also a common word, stop and ask the owner.
  3. Retire a rule left without sources: `### ID (Retired YYYY-MM-DD)`, with no trace of the project.
  4. Only after the owner says yes, run the same command with `--confirm CODE`. The code proves that the notes did not change since the dry run, not that the owner agreed.
  5. Tell the owner what the tool cannot reach: backups, Obsidian File recovery, agent session histories.
