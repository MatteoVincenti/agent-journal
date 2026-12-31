---
type: story
status: draft
description: Save a conclusion across sessions and check whether its evidence still supports it.
read_when: Changing research briefs or entry relations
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

## Manual checks

- Use two invented notes in a disposable vault. Decline the offer to save the conclusion and compare the inbox. Accept on a second attempt. Check that the keeper preserves the original brief, conditions and both sources. Offer the same conclusion again and check for a duplicate.
- In a new session ask about the stale preview. Check that the agent can explain the conclusion and its limits from the journal alone. Change the cache instructions and repeat. Reusing the old advice without checking fails the test.
