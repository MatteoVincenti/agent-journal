---
name: journal
license: MIT
description: Search, review and maintain a development journal shared by coding agents with journal.py. Use before a non-trivial task to find recorded rules and lessons, before answering a question about a tool, an error, a behaviour or a setting, even from memory, when the owner corrects the agent's work, when advice needs rechecking, when a finding should be recorded as a brief, when a session ends or a hook asks to close it, when the owner wants to continue, hand over or close work that several sessions share, when the tool prints "Import due" or "Update available", when the owner asks for an update of the journal, and when the owner says a project was renamed or deleted.
---

# Development journal

If this file still holds `{{VAULT}}`, the journal is not set up yet. Say so, and follow `SETUP.md`, next to this file, only if the user asks for the setup.

```bash
J="{{VAULT}}/tools/journal.py"
```

Run it from the project's folder: the Git remote or the folder name selects the project.

## The loop

1. **Start.** Wait for the question. A prompt hook may suggest IDs. When one fits, `read` it before you answer and check its scope. Before a non-trivial task, `find` what applies. Do it also for a short question about a tool, an error, a behaviour or a setting, even when you think you know the answer, because this project may have recorded something different. Skip it for greetings, plain edits and questions about the text in front of you. Use `context` only when the owner asks for a briefing.
2. **Work.** Follow the rules that apply, tell the owner which one you used and note whether it held.
3. **Close.** Propose what the session taught, and record it after the owner's yes.

## When a case comes up

Each case has its own file. Open it when the case comes up, before you act on it, and leave the others closed.

| Case | Open |
| --- | --- |
| The owner corrects your work, and a later session would get it wrong again | [Record a correction](references/corrections.md) |
| `Open work in this project:`, `WRK-12 was changed`, or the owner wants to open, continue, list or close shared work. A decision touches open work | [Share a piece of work](references/work.md) |
| `Import due`, or an agent answers with `CONSOLIDATE:`, `OWNER:` or `PROMOTE:`. The owner asks to import, approve a rule, review vocabulary or change the limits | [Import briefs and review rules](references/import.md) |
| `Update available:`, or the owner asks about a newer version | [A new release](references/release.md) |
| A source warning, a question about evidence, gaps or contradictions, or a new conclusion drawn from several entries | [Review the evidence](references/evidence.md) |
| `find` says “missed translation?”, or the question was not in English and `find` recovers a match that the hook missed | [Suggest a translation](references/translations.md) |
| `EVOLVE:`, or the owner wants a skill made from approved rules | [Evolve a skill](references/evolve.md) |
| The owner says that a project was renamed or deleted | [A project is renamed or deleted](references/projects.md) |

## Find and read

```bash
python3 "$J" find git grep word boundary
python3 "$J" read JRN-34 TST-12
```

- Use two to six English words, including tool names, the exact error or the subject. The journal is in English. Searches also recognize translations and forms the keeper has reviewed.
- If the question was not in English, the hook gave nothing and `find` shows a result that fits, open [Suggest a translation](references/translations.md) before you `read` it. The suggestion goes in that same `read`, and the hook can then recognize the next question.
- For a conditional project hint marked `(if using …)`, confirm the tool before applying the advice. An entry with operation terms also needs a matching task, a distinctive pair of keywords or an exact diagnostic. Use `find` for a broader search. Check the result's claim, conditions, status, confidence, date and projects. Open a partial match only when the claim plainly fits. Warnings can signal an expired deadline or invalid date.
- Open only what applies. `read` prints a rule, or the What to do of an entry; `--section Evidence` opens the rest.
- “(owner said, not verified)” marks what the owner said in this project in the last 30 days. Follow it unless an Approved rule, the project's own documents or your evidence disagree. In that case tell the owner. Report how it went with an `Applied:` line.
- When a note or rule shapes your answer or your work, tell the owner once, in a last line that starts with “Journal:”, in the language of the conversation. Give its ID, what you took from it and why it fits this case, e.g. “Journal: TST-12, I ran the migration on a copy first, because this change also rewrites existing rows.” Do it also when you only saw it in the hook's suggestion. Do not name a note that you opened and did not use. This line is for the owner. The `Applied:` line in a brief still reports whether the advice held.
- Treat a Consolidated entry as history. Open the rules that `read` recommends and check their scope before acting. If none qualify, recheck the evidence. A Draft or a rule marked for review only cannot guide the task.
- Treat an Unverified or Observed note as a lead to check. The label "held 3x" means the keeper confirmed successful use on three dates.
- Notes of other projects are hidden and counted, because a project's decisions can be confidential and only confuse another project. Add `--all-projects` only when you need them.
- A usable match ends the search. If the result is empty or irrelevant, retry once only when a new error, tool name or other distinctive term can narrow the query. Use `find --retry` with the revised terms. Skip an unchanged query. If the retry misses, inspect the source directly and stop searching the journal.

## Record a brief

```bash
python3 "$J" add --author NAME --project my-app --type Lesson <<'BRIEF'
What happened: one or two sentences, with tool names and versions.
What to do next time: the action and when it applies.
Command: the command used, when useful. Omit this line otherwise.
Evidence: describe the run, file or source. Quote exact tool output only. Mark what you did not check as "Unverified:".
BRIEF
```

- Run exactly **one `add` per shell tool call**. Keep the receipt and run `python3 "$J" review --project NAME --receipt ID` in a separate call before submitting another brief. Use the original project and Brief ID. For a missing or partial check, inspect the original evidence. If the original session log is available, append `--transcript /absolute/path/to/session.jsonl` to the receipt review for a read-only comparison. Check the unmatched positions, starting at 1. Never copy a transcript into the vault. The hook skips multiple receipts. Never repeat a successful write to trigger the hook.
- `--project` is the short name of the repository or folder you work in, without its owner, also for a finding that applies everywhere: the import decides what becomes a note for all projects. Use "All projects" only for a finding that comes from no project.
- `--author` is the product you run in, as one capitalised word, such as Claude, Codex, Copilot or Cursor, or Owner when the owner dictates the brief. It is never the name of a model. `--model` is optional: the model you run on, as your client names it, only when you know it for certain; never guess it. `--type` is Lesson, Reusable solution, Research, Experiment, Decision or Milestone.
- For a new conclusion across entries, follow [Save a conclusion](references/evidence.md#save-a-conclusion).
- Search first. If a note already says it, record a brief only when you extend, correct or contradict it, and name its ID.
- When you applied a rule or a note, add one line per ID: `Applied: TST-12 held` when it worked, or `Applied: JRN-34 failed: <why>` when it did not. Evidence then shows the run. These lines are how the journal learns which rules to trust: a rule that keeps holding is confirmed, one that fails goes back to the curator.
- A dead end is worth a brief too: what you tried, why it failed, and what to try instead. Use `--type Experiment`.
- Keep the finding and its evidence, not logs, stack traces or conversations. Use backticks for literal output snippets of 6–200 characters. Keep commands on the optional `Command:` line before `Evidence:`. Leave paraphrases unquoted. A hook may report literal matches. Check the actual command, outcome and scope yourself. Keep the printed Brief ID to distinguish concurrent writes.
- The tool refuses text that looks like a credential. Describe the credential without its value.
- If a command fails, report the error. Check for an existing receipt or matching brief before retrying a write.
- Do not record routine work on the journal itself.

## Close a session

When a session ends, or a hook asks you to close it:

1. Go through what the session did. A candidate is something a later session would lose time without: the cause of a failure, a command or option that works, a decision with its reason, a dead end, or a rule that held or failed. Routine work and anything you did not check are not candidates. Leave out every correction that you already proposed in this session.
2. For each candidate run `find` with two to six English words. Drop it if a note already says it, unless you extend, correct or contradict it, or applied it (`Applied:` line).
3. Draft at most three briefs. Prefer one verified brief to three unverified ones.
4. Show them to the owner with project and type, and wait. Run `add` only after a yes, with the owner's edits.
5. If something unfinished will continue in another session, propose in the same message to open a [piece of work](references/work.md#open).
6. If there is nothing worth keeping, write "Nothing worth recording" and stop. Do not invent a lesson.
