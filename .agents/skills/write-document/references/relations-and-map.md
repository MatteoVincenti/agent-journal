# Keep the map and its relations current

[AGENTS.md](../../../../AGENTS.md#documentation-map) is the entry point. Claude Code imports it through [CLAUDE.md](../../../../CLAUDE.md). The map lists tasks and prerequisites for both clients. A story belongs beside the task that uses it, outside the generated table. The guides of a skill stay out of the map, because their `SKILL.md` says when to open them.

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

## Move or remove a document

1. Find what only this document says and give it a new home. Say what you drop and why.
2. Find who names it with `git grep -n -F 'old-name.md'`, including text in code blocks, tests, skills and client profiles. Check headings, task routes and what a person with just the installed skill can reach.
3. Move it with `git mv` and correct its own links, which start from its folder. Correct every place of the previous step in the same commit.
4. Delete it when nothing names it. Git keeps the old text. A [document that left](../examples/document-that-left.md) shows the result.

## Check the exact revision

1. Run `python3 scripts/docs.py --write`. Inspect the diff of the map and the affected documents. Stage the reviewed changes together.
2. Run `python3 scripts/docs.py --check` and the [staged checks](../../../../DEVELOPMENT.md#check-the-staged-files). Repeat after a correction. For a checker change run `python3 -m unittest discover -s tests -p test_docs.py`.
3. Review the [limits of these checks](../../../../docs/caveats/what-the-checks-prove.md). Verify the meaning of each relationship and run the commands that changed with invented input.

A missing or repeated marker stops regeneration. Restore one pair in order. A cycle means at least one prerequisite is wrong or two documents need the same fact. Move that fact to one shared reference. If the generated table exceeds 8 KiB, review duplicate tasks and overly broad prerequisites before expanding the initial context.

## What the check covers

`python3 scripts/docs.py --check` stops on missing or invalid metadata, a relation to a document that does not exist, a circular `requires`, a broken local link or heading, a story that names a missing test, an old map, and a file of a contributor skill that no page of the skill links.

It reads the Markdown files of the repository root, `docs/`, `skills/journal/`, `.agents/skills/`, `.claude/agents/`, the Claude-specific Impeccable entry, `design-kit/`, `site/README.md` and `vendor/README.md`. Use simple relative paths and Markdown headings. It skips code examples and makes no network requests. Review links inside third-party snapshots, external links and the meaning of each prerequisite yourself.
