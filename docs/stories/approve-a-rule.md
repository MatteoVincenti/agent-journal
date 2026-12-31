---
type: story
status: stable
description: Search newly approved advice in the vault's languages without importing waiting briefs.
read_when: Changing rule approval, vocabulary review or prompt selection
tags: [approval, search, vocabulary]
---

# Search for a rule after approving it

As a journal owner, I want to ask about a rule in my usual languages as soon as the keeper finishes reviewing it. I need to know if a language is missing without repeating my approval or importing unrelated briefs.

## What the owner sees

1. Review the [changes by ID](../../README.md#review-imports-and-rule-changes). Leave one rule in Draft. A stale confirmation requires another review. Neither a preview nor a refusal starts the keeper.
2. Confirm the selected versions. The [skill](../../skills/journal/references/import.md#review-a-rule-change) sends each printed batch to the keeper. A standalone shell prints the batches for the owner to pass to an agent.
3. Check language coverage. A deliberate skip completes that language for the current revision but adds no expressions. If interrupted, ask the keeper to resume the same batch. Existing reviews of the current revision, approval decisions and waiting briefs survive.
4. Use a fresh session for each question. Ask about the problem and then about a different operation on the same object. Only the first should surface the rule.
5. Open a Consolidated entry that the rules cite. Check that it points only to approved versions with valid sources. If none qualify, use the entry as history and recheck the evidence.

## Automated checks

Run the [focused search checks](../../.agents/skills/test-search/references/focused-tests.md) and the following checks for `read` with an invented vault.

```bash
python3 -m unittest discover -s tests -p test_journal.py -k test_read_
```

| Expected result | Test |
| --- | --- |
| Only the confirmed rule enters review. Both configured hook commands can find it in two languages after a simulated keeper save. | `test_rule_approval_hands_only_confirmed_ids_to_vocabulary_before_import` |
| More than 20 selections produce separate batches that the keeper can read in full. | `test_rule_approval_splits_keeper_work_at_the_vocabulary_batch_limit` |
| An isolated word in a separate request cannot stand for a symptom across different languages. | `test_recurring_task_fragment_cannot_borrow_distant_topic_words` |
| An unrelated request stays silent and a later relevant question returns the advice once per client session. | `test_configured_hooks_reject_a_remote_fragment_even_after_a_direct_title_hit` |
| The reader sees both the guideline scope and the rule's conditions. A change to the scope needs approval before the entry recommends the rule again. | `test_read_follows_only_the_approved_version_of_a_rule` |
| An unchanged approved rule remains available through the same entry. | `test_read_keeps_other_approved_rules_when_one_changes` |
| Inactive rules and rules with a missing, private or expired source stay out of recommendations. | `test_read_rejects_an_inactive_rule_or_a_bad_second_source` |
| A duplicate rule ID prevents a recommendation. | `test_read_never_recommends_an_ambiguous_rule_id` |
| The source ID must match its filename. | `test_read_checks_the_id_inside_a_cited_entry` |
| A rule with a missing source remains readable with a warning. | `test_read_warns_when_an_approved_rule_loses_a_source` |

## Manual checks

In an isolated client, approve one invented rule with another still pending. Observe whether the agent actually launches the keeper before another import. Withhold the questions and expected results from the keeper. Check coverage and client delivery separately. Interrupt a second trial after approval and resume the selected IDs. Verify the inbox and the other rule are unchanged.
