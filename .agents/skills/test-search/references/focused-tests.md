# Run the focused search tests

Run from the repository root with the [development requirements](../../../../DEVELOPMENT.md).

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

Check that all 20 tests ran. They cover first use, task selection, separated clues, indirect descriptions, examples and their fitted weights, silent prompts, deadlines and [approval through vocabulary review](../../../../docs/stories/approve-a-rule.md). Run the [full suite](../../../../DEVELOPMENT.md#run-the-full-suite) before opening a pull request.
