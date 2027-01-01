---
type: story
status: draft
description: Save a conclusion across sessions and check whether its evidence still supports it.
read_when: Changing research briefs, entry relations or review questions
tags: [research, evidence, review]
related: [stories/review-evidence-impact.md]
---

# Reuse a conclusion after the evidence changes

As a developer who combined several findings to diagnose a problem, I want the next session to find the conclusion and know when to repeat the investigation.

## What the developer sees

1. Two notes describe a stale preview and a cache that survives a rebuild. The agent explains why clearing that cache helps in this project. It offers to save the conclusion, conditions and sources. A refusal leaves the inbox alone.
2. With my agreement the agent records a [Research brief](../../README.md#reuse-a-conclusion). I get a receipt. A source from another private project cannot supply evidence. If a source changes before import, the keeper sets the brief aside for review.
3. After import a fresh session can find the conclusion and read its sources. It cannot count the same evidence twice by citing the conclusion as an independent source for a rule.
4. A source changes. The next session sees a warning on explicit lookup. The prompt hook withholds the affected advice. A replacement can lead to a current note. A generic link alone cannot establish which advice replaced it.
5. On request I get [checks to consider](../../README.md#choose-what-to-check-next). I can compare conflicting instructions and missing evidence before deciding what to test. I can review the scope of an owner decision separately. If two choices conflict or the recorded tool version changes, I still see the warning in the main report. No check runs or changes the notes on my behalf.
6. I can trace a reported failure by its receipt and compare it with other reports for the same day. The journal suggests dates for independent verification and leaves confidence unchanged.

## Automated checks

| Expected result | Test |
| --- | --- |
| A new session finds the conclusion and sees a warning after a source changes. | `test_research_survives_import_and_warns_after_a_source_changes` |
| The keeper cannot import a changed source as if it were the one reviewed. | `test_research_refuses_a_changed_source_while_waiting` |
| An unusable source cannot leave a partial brief behind. | `test_research_rejects_unusable_sources_before_writing` |
| Research stays in scope and cannot qualify as independent evidence for a rule. | `test_research_never_broadens_scope_or_counts_as_rule_evidence` |
| A dependency carries a change through to later advice. | `test_dependencies_propagate_a_changed_source` |
| The prompt hook drops stale research from its suggestions. | `test_stale_research_leaves_prompt_cache` |
| Only explicit replacements identify the successor. | `test_supersedes_follows_only_an_explicit_chain` |
| Opposite advice in comparable conditions invites a check. Different contexts can coexist. | `test_questions_find_opposite_advice_only_in_matching_conditions` |
| Lists and longer paragraphs can reveal opposing instructions. Coverage is independent of page size. | `test_questions_compare_instructions_in_lists_and_paragraphs` |
| Fenced examples, ambiguous directions and stale sources stay out of automatic comparisons. | `test_questions_skip_examples_ambiguous_advice_and_ineligible_sources` |
| Subjects preserve case and only supported actions trigger a comparison. | `test_questions_only_pair_literal_subjects_and_recognized_actions` |
| A private contradiction stays within its project and each pair appears once. | `test_questions_keep_explicit_contradictions_private_and_deduplicate` |
| I can page through observed owner choices separately, without exposing another project's entries or changing the journal. | `test_questions_separate_owner_decisions_by_type` |
| Conflicts, missing evidence and warnings about dates, sources or versions stay visible. | `test_questions_keep_owner_decision_warnings` |
| The report suggests checks without running tools or changing the vault. | `test_questions_rank_evidence_gaps_without_writing_or_executing_tools` |
| Failures appear first. Several receipts on one day can suggest one check. | `test_applications_group_evidence_days_and_prioritize_failures` |
| The report respects project boundaries and stays read-only across import stages. | `test_applications_scope_receipts_before_deduplication_without_writing` |
| Conflicting receipts and invalid dates cannot supply confirmations. | `test_applications_reject_ambiguous_evidence_and_unreliable_dates` |
| History limits suggestions and ambiguous notes stay out of the report. | `test_applications_respect_history_and_reject_other_review_modes` |
| Pages on an unchanged journal give the same checks in the same order as one full export. | `test_questions_pages_reproduce_the_complete_export` |
| Requests with incompatible paging options stop before reading the vault. | `test_questions_validate_page_options` |
| The report bounds its output and rejects incompatible requests. | `test_questions_bound_output_and_reject_conflicting_options` |

## Manual checks

- Use two invented notes in a disposable vault. Decline the offer to save the conclusion and compare the inbox. Accept on a second attempt. Check that the keeper preserves the original brief, conditions and both sources. Offer the same conclusion again and check for a duplicate.
- In a new session ask about the stale preview. Check that the agent can explain the conclusion and its limits from the journal alone. Change the cache instructions and repeat. Reusing the old advice without checking fails the test.
- Give the agent two apparently conflicting notes for different tool versions. Ask what to check next. Expect a comparison of the conditions and a proposed test only where uncertainty remains. Compare both notes before and after the review.
