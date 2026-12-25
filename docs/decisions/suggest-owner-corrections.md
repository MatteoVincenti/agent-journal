---
type: decision
status: draft
description: Import one confirmed correction at a time, then suggest it with a mark and a time limit.
read_when: Building or reviewing suggestions from owner corrections
tags: [corrections, briefs, search, testing]
related: [guides/test-search.md]
---

# Suggest a correction before it is verified

The owner has approved steps 1 to 4 of this proposal, which are implemented. Step 5 still needs approval. The [story](../stories/correct-an-agent-once.md) describes what the owner would see.

## What delays a correction today

A confirmed correction passes three gates before the prompt hook can suggest it.

1. **Import.** The keeper starts at 40 waiting briefs or 72 hours by default. An agent notices only at the next `find` or `add`.
2. **Confidence.** `prompt_eligible` in [journal.py](../../skills/journal/journal.py) accepts Approved rules and Current, Verified entries. The [schema](../../skills/journal/SCHEMA.md) calls a claim seen once without a full proof Observed, so many corrections never pass.
3. **Wording.** The hook recognises a question in other words mainly through the examples that the keeper writes. A brief has none.

## Proposed choice

Send the correction through the existing keeper, alone and at once. Add a mark for the owner's word. This keeps one kind of note, one ID, one search and one deletion path.

- **Record.** `add --correction` adds the line `Owner said: YYYY-MM-DD` below the brief. `add` refuses that line inside the text, as it does for `Brief ID:`. It also refuses a correction for all projects. The script cannot check that the owner agreed. The skill requires the yes, as for every brief.
- **Import one brief.** `claim --receipt ID` moves that brief to its own claimed file and leaves the others in the inbox. The archive and its decisions work as they do now.
- **Mark the entry.** `new` copies the date into an optional `owner_said` field when one of its briefs carries the line. It reads the line from the claimed file, not from the keeper's copy, and refuses the field in the keeper's JSON.
- **Suggest it last.** The hook searches Verified entries and Approved rules exactly as today. Only when they give nothing, it searches entries of the current project that have the mark, are Current and are no more than 30 days old. It suggests one at most and adds “owner said, not verified”.
- **Keep it local.** `new` accepts only the project of the correction until the claim is verified.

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

Each step works on its own and can be released alone.

1. **Report which notes help (done).** `stats --notes` lists how often each note was suggested, opened, held or failed. The [schema](../../skills/journal/SCHEMA.md#operations) describes the log and the setting that turns it off. This step came first because it gives a baseline.
2. **Import one brief (done).** `claim --receipt ID` gives one brief its own batch. The keeper imports it without the 20 older items of a regular import. This already helps when the keeper can verify the claim.
3. **Use the owner's word (done).** `add --correction`, the `owner_said` field and the second search exist. The search is skipped when the project has no correction. `vocabulary` and `synonyms --entry` accept corrections too, so the keeper can write their examples. The [story](../stories/correct-an-agent-once.md#automated-checks) lists the tests.
4. **Change the procedures (done).** The [skill](../../skills/journal/SKILL.md#record-a-correction) proposes a correction as soon as the work is fixed, once per correction. The [keeper](../../skills/journal/references/keeper.md#an-owners-correction) creates a new entry for it unless a rule or a Verified entry already says the same, because only `new` writes `owner_said`. It replaces an older entry of the same project. When a correction contradicts an Approved rule, the agent tells the owner in the same session and launches the curator. The curator writes the proposed text under Open points and leaves the rule alone. The first plan was to edit the rule as a Draft, but an edited rule stops appearing until the owner approves it, which would break the third decision below.
5. **Try it for 30 days** with the manual checks of the story and a new blind set, following [Measure examples](../guides/test-search.md#measure-examples). The sets used for 1.6.1 are already open.

The condition for step 3 was that the keeper leaves many entries below Verified. On 25 December 2026 that was true for more than half of the entries in the owner's journal.

The new options are optional and existing notes need no migration, so the change fits a minor version. A journal with marked entries passes `check` with the 1.8.0 script.

A rule outranks a correction only when the hook finds the rule for that question. A question that matches the correction alone still shows it, with the mark. The script cannot tell that the two contradict each other. The notice to the owner in step 4 covers this case.

## When to stop

Stop or redesign if one of these happens during the trial.

- An existing suggestion changes or disappears.
- A wrong correction misleads an agent twice.
- More than half of the suggested corrections are never opened or applied, or are reported as failed.
- The median time from the yes to a searchable entry exceeds 15 minutes, or the owner finds the keeper's cost too high.

On 25 December 2026 four imports with Claude Sonnet, on an almost empty journal in English and Italian, took 47 to 81 seconds from the yes until the keeper reported the entry ID. The keeper used between 32,000 and 48,000 tokens each time. A journal with many notes and languages will take longer, so the trial must measure it again.

## Decided by the owner

- 25 December 2026: the journal may log note IDs in the vault, with a setting to turn it off.
- 25 December 2026: an unverified correction may appear for 30 days from the date in `owner_said`. Review the number after the trial.
- 25 December 2026: an Approved rule stays in force until the owner approves a change, even when a correction contradicts it. The agent tells the owner about the conflict as soon as the keeper reports it.
