---
type: story
status: draft
description: Trace prerequisites and explicit replacements across sessions.
read_when: Changing entry relations
tags: [research, evidence, review]
related: [stories/review-evidence-impact.md]
---

# Follow changes to earlier advice

As a developer who relied on a note, I want to find its replacement and know which advice still depends on it.

## What the developer sees

1. An agent records a prerequisite for a project. A change to that note puts dependent advice up for review.
2. A replacement keeps the same project scope. I can follow the chain without mistaking an ordinary related note for a successor.

## Automated checks

| Expected result | Test |
| --- | --- |
| A dependency carries a change through to later advice. | `test_dependencies_propagate_a_changed_source` |
| Only explicit replacements identify the successor. | `test_supersedes_follows_only_an_explicit_chain` |

## Manual checks

- In a disposable vault, compare a replaced entry with one that only links to a related note. Check which source IDs each one shows.
