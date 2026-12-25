---
type: decision
status: draft
description: Import one confirmed correction at a time, then suggest it with a mark and a time limit.
read_when: Building or reviewing suggestions from owner corrections
tags: [corrections, briefs, search, testing]
related: [guides/test-search.md]
---

# Suggest a correction before it is verified

This is a proposal for the owner to approve. No code implements it. The [story](../stories/correct-an-agent-once.md) describes what the owner would see.

## What delays a correction today

A confirmed correction passes three gates before the prompt hook can suggest it.

1. **Import.** The keeper starts at 40 waiting briefs or 72 hours by default. An agent notices only at the next `find` or `add`.
2. **Confidence.** `prompt_eligible` in [journal.py](../../skills/journal/journal.py) accepts Approved rules and Current, Verified entries. The [schema](../../skills/journal/SCHEMA.md) calls a claim seen once without a full proof Observed, so many corrections never pass.
3. **Wording.** The hook recognises a question in other words mainly through the examples that the keeper writes. A brief has none.

## Proposed choice

Send the correction through the existing keeper, alone and at once. Add a mark for the owner's word. This keeps one kind of note, one ID, one search and one deletion path.

- **Record.** `add --correction` adds the line `Owner said: YYYY-MM-DD` below the brief. `add` refuses that line inside the text, as it does for `Brief ID:`. The script cannot check that the owner agreed. The skill requires the yes, as for every brief.
- **Import one brief.** `claim --receipt ID` moves that brief to its own claimed file and leaves the others in the inbox. The archive and its decisions work as they do now.
- **Mark the entry.** `new` copies the date into an optional `owner_said` field when one of its briefs carries the line. It refuses the field in the keeper's JSON.
- **Suggest it last.** The hook searches Verified entries and Approved rules exactly as today. Only when they give nothing, it searches entries of the current project that have the mark, are Current and are no more than 30 days old. It suggests one at most and adds “owner said, not verified”.
- **Keep it local.** The keeper lists only the project of the correction until the claim is verified.

The two-second limit, the 480 characters, the silence on a miss and the approval of rules stay as they are. Questions are still not stored.

## Alternatives

| Alternative | Why it was set aside |
| --- | --- |
| Let the hook read waiting briefs | A brief has no separate title, conditions or examples. In the [blind evaluation](https://github.com/MatteoVincenti/agent-journal/pull/24), search without examples found 22 of 258 relevant items. The hook would also need a second kind of ID for reading, reporting and deletion. |
| Show recent corrections when a session starts | The text would appear whatever the question. Setup deliberately registers no startup hook. |
| Suggest every Observed entry | Nobody confirmed those claims. The mark would lose its meaning. |
| Save corrections without asking | The owner's yes is what separates this journal from automatic memory. |
| Block a command that breaks a correction | Hook errors are silent, so a block could disappear without notice. A note is evidence and should not stop work. |

## Build order

Each step works on its own and can be released alone. The names of the tests are proposals.

1. **Report which notes help.** The hook and `read` append the date, the action and the note ID to `tools/note-use.tsv` in the vault, beside `usage.tsv`. Only the owner's account can read the file. The log is on by default. One command turns it off and saves the choice in the vault, so every client follows it. `stats --notes` adds the `Applied:` results from the briefs. `purge` removes the rows of deleted notes. This step comes first because it gives a baseline.
   - `test_note_use_lists_suggested_opened_and_applied_without_question_or_project`
   - `test_note_use_stays_off_in_every_client_after_the_owner_disables_it`
   - `test_purge_removes_the_use_of_deleted_notes`
2. **Import one brief.** Add `claim --receipt`. It already helps when the keeper can verify the claim. Cover an unknown ID, a brief that is already claimed, a second call and an interruption.
   - `test_claim_by_receipt_moves_one_brief_and_leaves_the_inbox_order`
   - `test_claim_by_receipt_refuses_unknown_and_already_claimed_briefs`
3. **Use the owner's word.** Add `add --correction`, the `owner_said` field and the second search. Skip that search when no entry has the mark, because most questions match nothing. Let `vocabulary` and `synonyms --entry` accept marked entries too. Today they take only what the hook may already suggest, so the keeper could not write examples for a correction.
   - `test_correction_line_comes_from_the_tool_only`
   - `test_owner_correction_appears_in_its_project_with_a_mark_until_day_30`
   - `test_owner_correction_never_changes_an_existing_suggestion`
   - `test_an_approved_rule_outranks_a_correction_that_contradicts_it`
   - `test_the_keeper_can_write_examples_for_a_marked_entry`
   - `test_a_replaced_correction_is_no_longer_suggested`
4. **Change the procedures.** The skill proposes a correction as soon as the work is fixed, once per correction. The keeper handles one brief without taking the 20 older items of a regular import. When it reports a contradiction with an Approved rule, the agent tells the owner in the same session and launches the curator, which prepares the change as a Draft. Update the README, the schema, the setup guide and the changelog.
5. **Try it for 30 days** with the manual checks of the story and a new blind set, following [Measure examples](../guides/test-search.md#measure-examples). The sets used for 1.6.1 are already open.

Before step 3, count how many corrections the keeper left below Verified. If there are few, stop after step 2.

The new options are optional and existing notes need no migration, so the change fits a minor version. Test that a journal with marked entries still passes `check` with the previous script.

## When to stop

Stop or redesign if one of these happens during the trial.

- An existing suggestion changes or disappears.
- A wrong correction misleads an agent twice.
- More than half of the suggested corrections are never opened or applied, or are reported as failed.
- The median time from the yes to a searchable entry exceeds 15 minutes, or the owner finds the keeper's cost too high.

The cost of importing one brief is not measured. Two vocabulary runs on 25 December 2026 took about 7 and 11 minutes and wrote no entries.

## Decided by the owner

- 25 December 2026: the journal may log note IDs in the vault, with a setting to turn it off.
- 25 December 2026: an unverified correction may appear for 30 days from the date in `owner_said`. Review the number after the trial.
- 25 December 2026: an Approved rule stays in force until the owner approves a change, even when a correction contradicts it. The agent tells the owner about the conflict as soon as the keeper reports it.
