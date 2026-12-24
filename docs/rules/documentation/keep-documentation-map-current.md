---
type: rule
status: stable
description: How to connect documents, find the relevant prerequisites and check a change before a commit.
read_when: Adding, moving, replacing or connecting documentation
tags: [documentation, map, review]
requires: [rules/documentation/document-metadata.md]
related: [caveats/what-the-checks-prove.md]
applies_to: [docs/**, AGENTS.md, CLAUDE.md, scripts/docs.py, tests/test_docs.py]
---

# Keep the map and its relations current

[AGENTS.md](../../../AGENTS.md#documentation-map) is the entry point. Claude Code imports it through [CLAUDE.md](../../../CLAUDE.md). The map lists tasks and prerequisites for both clients. A story belongs beside the task that uses it, outside the generated table.

## Find the reading order

Run this from the checkout before editing. Include new paths and both ends of a move.

```sh
python3 scripts/docs.py --for scripts/docs.py tests/test_docs.py
```

The path selects documents by `applies_to`. The command reads the documentation and checks metadata. It expands `requires`, prints prerequisites before dependants and lists each page once. It accepts a future file inside a declared directory. No output means no matching path rule. Check the task and `read_when` as well. A change to a word in a script may require the writing rule even when the file normally needs only code review.

## Choose a relation

Use repository links for navigation. Add a relation when it changes how to maintain or read the document. Use paths relative to `docs/` and state the relationship once.

| Field | Decision | Effect |
| --- | --- | --- |
| `requires` | The reader could make a wrong change without the other page. | The map links the prerequisite. The path command follows it transitively. |
| `related` | The other document helps investigate a particular case. | Validated but excluded from the initial reading order. |
| `replaces` | A stable page supersedes a retained deprecated page. | The map on the old page's row points to its successor. Redirect incoming prerequisites first. |

Do not add a relation in both directions for convenience. For documents that only share a topic, reuse a tag. Do not retain obsolete instructions just to demonstrate the replacement mechanism.

## Check the exact revision

1. Find callers with `git grep -n -F 'old-name.md'`, including text in code blocks, tests, skills and client profiles. Check headings, task routes and what a person with just the installed skill can reach.
2. Run `python3 scripts/docs.py --write`. Inspect the diff of the map and the affected documents. Stage the reviewed changes together.
3. Run `python3 scripts/docs.py --check` and the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files). Repeat after a correction. For a checker change run `python3 -m unittest discover -s tests -p test_docs.py`.
4. Review the [limits of these checks](../../caveats/what-the-checks-prove.md). Verify the meaning of each relationship and run the commands that changed with invented input.

A missing or repeated marker stops regeneration. Restore one pair in order. A cycle means at least one prerequisite is wrong or two documents need the same fact. Move that fact to one shared reference. If the generated table exceeds 8 KiB, review duplicate tasks and overly broad prerequisites before expanding the initial context.
