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
  -k test_examples \
  -k test_example_models \
  -k test_items_whose_models \
  -k test_alternative_descriptions_without_spaces \
  -k test_expressions_from_an_earlier_release \
  -k test_configured_hooks_reject_a_remote_fragment
```

Check that all 20 tests ran. They cover first use, task selection, separated clues, indirect descriptions, examples and their fitted weights, silent prompts, deadlines and [approval through vocabulary review](../stories/approve-a-rule.md). Run the [full suite](../../DEVELOPMENT.md#run-the-full-suite) before opening a pull request.

## Investigate a change in results

1. Decide which advice applies before seeing the results. Pair each relevant question with one about the same tool and subject that asks for a different action. Include a greeting and a question that names no tool.
2. Use a fresh session for each independent case. Reuse a session only to check a change of topic or a repeated suggestion. Keep test questions and expected IDs out of vocabulary generation.
3. Compare the first result and both available positions. Count unrelated suggestions even when the expected ID appears. List the cases gained and lost separately, including useful alternatives.
4. Check [the search budget](../../README.md#prompt-response-time-and-privacy) before counting silence as a miss. Report timeouts separately. Compare the whole command with a cold cache and then with a warm one.
5. If vocabulary also changes, repeat with the same code and only the vocabulary changed. Report which languages and clients you actually checked.

For [indirect descriptions](../../README.md#when-you-describe-the-result-in-other-words), try a subject and an outcome in the same sentence. Move an optional condition one sentence away, then two. Check that the product name alone cannot supply either clue. Try moving the outcome into a separate request. Keep cases used to adjust expressions out of the blind comparison. Freeze the code and vocabulary before evaluating new questions.

## Measure examples

The keeper's [examples](../../skills/journal/SCHEMA.md#operations) decide what the hook can recognise, so test the instructions as well as the code.

1. Prepare invented advice, neutral situations, questions and vocabulary with separate authors. The author of the questions sees only the situations. The keeper sees only the journal and its procedure. Texts from related language models share wording, so add questions from real use when their owner agrees, and report them separately.
2. For every situation that fits an item, add one about the same tool and object that needs something else. Include unrelated messages that mention the tool in passing.
3. Compare the earlier code and vocabulary, the new code with the same vocabulary, and the new code with the new vocabulary. The second comparison should show almost no change. Give each version its own copy of the vault. Two versions in one vault replace each other's cached files, so both look slower than they are. Send each question from the folder of its item's project. Otherwise an item limited to one project counts as a miss.
4. Choose the score limits and training weights on one set. Use another set once, after recording the digests of the code and the vocabulary. If you change either afterwards, prepare a new set.
5. Try a vault with a single item as well as one with several items for the same tool.
