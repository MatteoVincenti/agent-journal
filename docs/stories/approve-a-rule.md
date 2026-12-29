---
type: story
status: stable
description: Search newly approved advice in the vault's languages without importing waiting briefs.
read_when: Changing rule approval, vocabulary review or prompt selection
tags: [approval, search, vocabulary]
related: [guides/test-search.md, guides/verify-client-setup.md]
---

# Search for a rule after approving it

As a journal owner, I want to ask about a rule in my usual languages as soon as the keeper finishes reviewing it. I need to know if a language is missing without repeating my approval or importing unrelated briefs.

## What the owner sees

1. Review the [changes by ID](../../README.md#review-imports-and-rule-changes). Leave one rule in Draft. A stale confirmation requires another review. Neither a preview nor a refusal starts the keeper.
2. Confirm the selected versions. The [skill](../../skills/journal/references/import.md#review-a-rule-change) sends each printed batch to the keeper. A standalone shell prints the batches for the owner to pass to an agent.
3. Check language coverage. A deliberate skip completes that language for the current revision but adds no expressions. If interrupted, ask the keeper to resume the same batch. Existing reviews of the current revision, approval decisions and waiting briefs survive.
4. Use a fresh session for each question. Ask about the problem and then about a different operation on the same object. Only the first should surface the rule.

## Automated checks

Run the [focused checks](../guides/test-search.md#run-focused-tests) with an invented vault.

| Expected result | Test |
| --- | --- |
| Only the confirmed rule enters review. Both configured hook commands can find it in two languages after a simulated keeper save. | `test_rule_approval_hands_only_confirmed_ids_to_vocabulary_before_import` |
| More than 20 selections produce separate batches that the keeper can read in full. | `test_rule_approval_splits_keeper_work_at_the_vocabulary_batch_limit` |
| An isolated word in a separate request cannot stand for a symptom across different languages. | `test_recurring_task_fragment_cannot_borrow_distant_topic_words` |
| An unrelated request stays silent and a later relevant question returns the advice once per client session. | `test_configured_hooks_reject_a_remote_fragment_even_after_a_direct_title_hit` |

## Manual checks

In an isolated client, approve one invented rule with another still pending. Observe whether the agent actually launches the keeper before another import. Withhold the questions and expected results from the keeper. Check coverage and client delivery separately. Interrupt a second trial after approval and resume the selected IDs. Verify the inbox and the other rule are unchanged.
