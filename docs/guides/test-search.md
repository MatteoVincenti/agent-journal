---
type: guide
status: stable
description: Compare eligible results, irrelevant suggestions and deadlines on invented examples.
tags: [testing, search, performance]
read_when: Changing how a question selects or ranks journal suggestions
---

# Test search

Start with the [prompt behaviour](../../README.md#hooks) and the [matching rules](../../skills/journal/SCHEMA.md#operations). Use an invented vault. Keep the entries and reviewed vocabulary fixed while comparing two versions of the code.

## Run focused tests

Run from the repository root with the [development requirements](../../DEVELOPMENT.md).

```bash
python3 -m unittest discover -s tests -v \
  -k test_prompt_starts_with_first_useful_question \
  -k test_prompt_checks_the_operation \
  -k test_scattered_reviewed_evidence \
  -k test_prompt_skips_chitchat \
  -k test_slow_prompt \
  -k test_rule_approval_hands_only_confirmed_ids \
  -k test_rule_approval_splits_keeper_work \
  -k test_recurring_task_fragment \
  -k test_task_fragments_need_a_qualifier \
  -k test_indirect_descriptions \
  -k test_configured_hooks_reject_a_remote_fragment
```

Check that all 13 tests ran. They cover first use, task selection, separated clues, indirect descriptions, silent prompts, deadlines and [approval through vocabulary review](../stories/approve-a-rule.md). Run the [full suite](../../DEVELOPMENT.md#run-the-full-suite) before opening a pull request.

## Investigate a change in results

1. Decide which advice applies before seeing the results. Pair each relevant question with one about the same tool and subject that asks for a different action. Include a greeting and a question that names no tool.
2. Use a fresh session for each independent case. Reuse a session only to check a change of topic or a repeated suggestion. Keep test questions and expected IDs out of vocabulary generation.
3. Compare the first result and both available positions. Count unrelated suggestions even when the expected ID appears. List the cases gained and lost separately, including useful alternatives.
4. Check [the search budget](../../README.md#prompt-response-time-and-privacy) before counting silence as a miss. Report timeouts separately. Compare the whole command with a cold cache and then with a warm one.
5. If vocabulary also changes, repeat with the same code and only the vocabulary changed. Report which languages and clients you actually checked.

For [indirect descriptions](../../README.md#when-you-describe-the-result-in-other-words), try a subject and an outcome in the same sentence. Move an optional condition one sentence away, then two. Check that the product name alone cannot supply either clue. Try moving the outcome into a separate request. Keep cases used to adjust expressions out of the blind comparison. Freeze the code and vocabulary before evaluating new questions.
