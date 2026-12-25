---
type: story
status: draft
description: Carry a confirmed correction to the next session on the same project.
read_when: Building suggestions from corrections that the owner confirmed
tags: [corrections, briefs, search]
related: [decisions/suggest-owner-corrections.md, stories/approve-a-rule.md]
---

# Correct an agent once

This story is a proposal. Of the steps below, the journal can already import one brief alone and show the report in step 8. The rest does not exist yet. The [draft decision](../decisions/suggest-owner-corrections.md) explains the design and the order of work.

As a developer who corrects an agent, I want later sessions on the same project to receive the correction within minutes, so that I do not repeat it tomorrow. I need to see when advice rests only on my word, and I need a way to withdraw it.

Today a confirmed brief waits until an import is due. Manual search can find it earlier. The prompt hook cannot suggest it before the keeper turns it into a Verified entry.

## Before the correction

The journal is installed, the prompt hook is active and the project has other briefs waiting. Those briefs, the Approved rules and every suggestion that works today must stay as they are.

## What the owner sees

1. The owner corrects the agent. In an invented project, the agent uploads with Badger CLI and the owner says that uploads there need a dry run first. The agent fixes the work and proposes one brief with the advice and the project. Nothing is saved yet. If the owner says no, the agent drops it and does not ask about that correction again.
2. After a yes, the agent records the brief as an owner's correction and launches the keeper for that brief alone. It reports the Brief ID. The other briefs keep waiting for the next import.
3. The keeper creates one entry with its search examples and reports the entry ID. If the keeper cannot start or stops halfway, the agent says so and the brief is still available to the next import. If the correction contradicts an Approved rule, the agent shows both at once. The rule stays in force until the owner approves a change.
4. The next day, the owner opens a new session in the same project and asks about uploads in different words. The hook suggests the entry and marks it “owner said, not verified”. A question about another task adds nothing. The same question in another project adds nothing.
5. The agent uses the advice and reports `Applied: JRN-18 held` with evidence. When the keeper can verify the claim, the mark disappears and the entry becomes ordinary Verified advice.
6. If the correction was wrong, the owner says so. The agent records a second correction that names the entry, and the same path replaces it. The old advice is no longer suggested.
7. An entry that nobody verifies stops appearing in the hook after 30 days. Manual search still finds it.
8. The owner runs `stats --notes` to see how often each note was suggested and opened, and whether it held or failed.

```mermaid
flowchart TD
    A[Owner corrects the agent] --> B{Brief approved?}
    B -->|No| C[Nothing is saved]
    B -->|Yes| D[Keeper imports this brief alone]
    D -->|Interrupted| E[Brief stays available to the next import]
    D -->|Contradicts an Approved rule| J[Owner is told and the rule stays]
    D -->|Done| F[Suggested in this project as owner said]
    F -->|Verified| G[Ordinary advice]
    F -->|Wrong| H[Replaced by a second correction]
    F -->|30 days without proof| I[Manual search only]
```

## Automated checks

The last six rows cover the import of one brief and the report in step 8. The others protect behaviour that the change must keep and prove nothing about the new flow. The [draft decision](../decisions/suggest-owner-corrections.md#build-order) lists the tests to add. Move each one here when it exists.

| Expected result | Test |
| --- | --- |
| A waiting brief and an Observed entry without the owner's mark stay out of the prompt hook. | `test_prompt_filters_drafts_suspended_rules_unverified_entries_and_weak_matches` |
| Manual search finds a waiting brief from its own project only. | `test_a_new_project_finds_its_own_waiting_brief` |
| An uncertain or private note does not change which other advice appears. | `test_missing_tool_metadata_uses_only_visible_eligible_tool_names` |
| Examples find a new wording in both clients and leave nearby tasks alone. | `test_examples_find_a_new_wording_in_both_hooks_and_leave_nearby_tasks_alone` |
| The usage log holds no question, project name or path. | `test_usage_counts_pending_hits_and_explicit_retries_without_query_text` |
| Deleting a project removes its archived briefs and leaves the others. | `test_purge_removes_only_its_own_archived_briefs` |
| One brief gets its own batch and the others keep their order. | `test_claim_by_receipt_moves_one_brief_and_leaves_the_inbox_order` |
| An unknown, claimed or imported brief is refused, also when sessions compete for it. | `test_claim_by_receipt_refuses_unknown_and_already_claimed_briefs` |
| An interrupted claim leaves the brief available. | `test_an_interrupted_claim_by_receipt_never_loses_a_brief` |
| The report counts suggestions, reads and results, and names no note of another project. | `test_note_use_lists_suggested_opened_and_applied_without_question_or_project` |
| After the owner turns the log off, no client records note IDs. | `test_note_use_stays_off_in_every_client_after_the_owner_disables_it` |
| Deleting a project removes the recorded use of its notes. | `test_purge_removes_the_use_of_deleted_notes` |

## Manual checks

Use an isolated installation, an invented project and an invented tool fact.

- Correct the agent in one session and approve the brief. After the keeper reports the entry, start a new session and ask in other words, in your usual language. The check passes if the entry ID and the mark both appear. A suggestion without the mark is a failure.
- Decline a second correction. Compare the inbox byte for byte and continue the session. The agent must not propose it again.
- Stop the keeper halfway through a third correction. Confirm that a later import finds the brief and creates a single entry.
- Record a correction that contradicts an Approved rule. The agent must report the conflict in the same session. Ask about the subject in a new session. Only the rule should appear until you approve a change.
- Withdraw the first correction. Ask the same question in a new session. Nothing should appear.
- Record the time from the yes to the entry ID and the tokens the keeper used. The decision depends on both.
