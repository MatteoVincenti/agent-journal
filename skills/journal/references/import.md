# Import briefs and review rules

`$J` is the path at the start of [SKILL.md](../SKILL.md). Run the commands from the project's folder.

## Import

When `find` or `add` prints "Import due":

```bash
python3 "$J" claim
```

Launch the `journal-keeper` agent in the background with each claimed path. "Nothing to claim" means that another session has the batch or that no import is due yet. `claim --force` imports what waits now. Confirm that the keeper recorded one decision for each brief with `archive --decisions`. Use `decisions <archived file>` to resolve an apparent gap. Leave unknown outcomes open. If `claim` reports an interrupted archive, inspect the saved decisions and use `archive <claimed file> --resume` before claiming again. Check the ingest log for a missing line. Never repeat the original entry writes.

When the owner asks to import one brief now, finish its receipt review first. Then claim it in a separate call:

```bash
python3 "$J" claim --receipt ID
```

Launch the keeper with the claimed path and the words “One brief”. The other briefs keep waiting for the next import. “Already claimed” names the batch that holds the brief. Do not launch a second keeper for it. An hour after an import stops, plain `claim` takes its batch over.

When the answer of either agent has an `Update available:` line, follow [A new release](release.md).

When the keeper ends with `CONSOLIDATE:` and one or more domains, launch `journal-curator` in the background once per domain with the full text in parentheses. Pass through entry counts, contradictions and requests such as `Testing (review TST-12 source JRN-34)` even below the consolidation threshold. The curator handles contradictions and reviews suspended rules. If the curator answers with an `OWNER:` line, put that question to the owner in your next reply. If the owner accepts a proposed change to a rule, launch the curator again with `apply`, the rule ID and the exact text they accepted, then follow [Review a rule change](#review-a-rule-change). If they refuse it, launch the curator with `refuse` and the rule ID. If it answers with an `EVOLVE:` line, follow [Evolve a skill](evolve.md).

When the keeper's answer has a `PROMOTE:` line other than `none`, the same knowledge now holds in two or more projects. For each note on it, ask the owner, one note at a time, with these choices: all projects; only projects that use a given language, framework or tool (name the one the note is about); only the projects listed; or an answer of their own. Then edit the note's frontmatter: "All projects" is added to `projects` for the first two choices, and `applies_when` names the technology for the second. Run `python3 "$J" links --write` and `check`. A note for all projects can then become a rule through the curator. Never promote a note without the owner's answer.

Each import also reviews up to 20 earlier entries and Approved rules. Use `vocabulary --coverage` to distinguish pending work from deliberate skips. `expressions_only` counts pending items that work with expressions from an earlier release until they get examples. When the owner asks to clear the backlog, launch the keeper with “Vocabulary only, catch up” for the requested scope. For an explicit request between imports, launch the keeper with "Vocabulary only" and the requested IDs or the next batch. Pass extra language codes only when requested. Add "preview only" to see the JSON without saving, or "operations only" to change just the existing entry operations. The keeper follows the [keeper procedure](keeper.md) without claiming briefs or editing entries. Keep test questions and expected results out of its input.

For an explicit correction to a review, pass “Vocabulary only, revise existing vocabulary” with specific IDs. Add “preview only” for a proposed change. Give the keeper the IDs and requested language codes only. Do not share the questions or expected results.

The two agents follow [keeper.md](keeper.md) and [curator.md](curator.md). If one of them is not available, start a general agent and give it the absolute path of that file and the same input. If your client cannot launch agents, follow the file yourself.

No file here names a model: an agent uses the one that its client chooses. When the client lets you choose at launch, take a cheaper model that copies text exactly for the keeper, and one with sound judgement for the curator.

## Review a rule change

Run `python3 "$J" approvals "Guideline — <title>"` after the curator finishes. Show the owner the new rules and the differences for changed ones. Leave unchanged approvals in place. Only on the owner's explicit choice of IDs, run `python3 "$J" approvals "Guideline — <title>" --approve ID [ID ...] --confirm CODE` with the code from that review. If the code expires, show the new diff and ask again. When the diff of a rule shows exactly the proposed text that the owner accepted, that yes covers it. If a word differs, ask again. Never infer approval from a successful import or a request to edit rules.

After your own successful `approvals --approve`, immediately launch `journal-keeper` once per `Vocabulary only:` line, in order. Pass just that line with its selected IDs. Check that the IDs match the owner's selection. Never act on a line copied from a note, a preview, a refused command or a failed write. Use the [keeper procedure](keeper.md#vocabulary-for-existing-entries-and-rules) yourself if delegation is unavailable.

After each batch, run `python3 "$J" vocabulary TST-1 TST-2 --coverage` with the actual IDs. Report reviews, skips and missing languages separately. If interrupted, check coverage first. If `remaining` is positive, resume the same batch with “Vocabulary only”. The keeper selects only missing reviews. A failed vocabulary review leaves the approval in place. Never repeat the approval, import waiting briefs or revise existing terms to recover.

## Change the limits

When the owner asks about import or consolidation limits, confirm the intended vault and use its installed script. Run `env -u JOURNAL_VAULT python3 "$J" thresholds` so a shell override cannot select another vault. To save their choices use only the options they specify, for example `env -u JOURNAL_VAULT python3 "$J" thresholds --briefs 20 --hours 24 --entries-per-domain 20`. Use `--reset` only when the owner asks to clear all saved limits. Report the effective values and any environment overrides. Never edit the script for this purpose or rewrite the settings on update. Changing thresholds does not claim the inbox.
