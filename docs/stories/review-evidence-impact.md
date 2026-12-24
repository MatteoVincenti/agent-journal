---
type: story
status: stable
description: Review shared rules after a tool change without modifying stored evidence.
read_when: Changing evidence review, citation handling or source validity
tags: [review, evidence, testing]
---

# Follow a changed source to its rules

As a maintainer who knows which tool version is in use, I want to identify the shared rules whose evidence needs another look. I need to decide which sources to retest without changing an approval or hiding useful advice on the strength of a version difference.

## What the maintainer sees

1. Run [evidence review](../../README.md#which-rules-need-review) with a known version and `--impact`. Use a separate run for each environment. Inspect skipped inputs before assuming the comparison ran.
2. Follow the source ID under each rule. Repeated links on a single rule count once. Drafts remain distinguishable from approved versions. An already withheld rule can still require a decision.
3. Check applicability against the operation and workspace. A tool used to capture evidence may play no part in the recommendation. Read the original evidence before proposing a correction.
4. For missing or ambiguous links run `check`. Resolve uncertainty with the owner. Use the existing curator and approval procedures for changes.

## Automated checks

Run the [review tests](../../DEVELOPMENT.md#test-evidence-review) on an invented vault.

| Expected result | Test |
| --- | --- |
| Exact active citations retain individual approval states. Matching one recorded version is sufficient. Ordinary review is unchanged. | `test_impact_follows_exact_sources_and_per_rule_approval_without_changing_review` |
| A rule can need a version check and already be withheld. The last day remains valid. | `test_impact_keeps_expiry_and_compatibility_separate_on_the_same_rule` |
| A private or missing source excludes the rule. No inbox, usage file or new lock is required. | `test_impact_skips_ineligible_rules_and_never_opens_briefs_or_usage` |
| Conflicting version facts and receipt replay fail explicitly. | `test_impact_rejects_conflicting_facts_and_receipt_options` |
| Ambiguous eligible IDs cannot silently combine two findings. | `test_impact_rejects_ambiguous_shared_ids_without_printing_note_contents` |
| The self-contained script works without site packages, topic or domain pages. | `test_impact_runs_from_the_standalone_copy_and_skips_unrelated_files` |

## Manual checks

Before a comparison, write down both the full citations and the shorter list of rules that actually need a decision. Include an incidental tool, two workspaces using different versions, a change already verified in the target environment and a source with an invalid date. Keep the scenarios separate from the answer key.

Give independent reviewers the same standard `review --tool` and source `read` output. Alternate which reviewer also sees `--impact` for each case. Record missing and unnecessary rule IDs separately. Distinguish an unavailable answer from a wrong one. Give reviewers interactive access to invented rule IDs in a separate trial if testing whether the report saves manual lookups. A comparison of fixed packets alone cannot establish time savings.
