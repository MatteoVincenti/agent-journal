---
type: rule
status: stable
description: Fields, ownership and evidence for a repository document.
read_when: Writing or revalidating a document in docs
tags: [documentation, evidence, metadata]
related: [references/obsidian-or-notion.md, stories/update-an-existing-journal.md]
applies_to: [docs/**, scripts/docs.py]
---

# Give each document an owner and a reason to read it

Start from [the map](../../../AGENTS.md#documentation-map). Update the document that owns the subject. Keep commands used during installation in [SETUP.md](../../../skills/journal/SETUP.md) so that a user without this checkout can run them.

Write in English. Describe how the current revision works. Link a source of truth instead of repeating it. Keep private notes, transcripts and decisions from unrelated products out of the documentation.

| Type | What the reader needs |
| --- | --- |
| `rule` | A recurring constraint, its reason, exceptions and a check that can fail. |
| `guide` | Steps for one task, inputs, success, failure and recovery. |
| `story` | An actor, a goal, an observable flow and checks for its outcomes. |
| `reference` | A changing fact, its primary source, scope and review date. |
| `research` | A question, alternatives, method, result, limits and conditions for a different decision. |
| `decision` | The choice, evidence, rejected alternatives and reason to revisit it. |
| `caveat` | An accepted, reproducible limitation. Start with a warning and show how to recognise and handle it. |

## Describe the task

Start each Markdown file under `docs/` with a block like this one. Use one field per line between `---` markers. The checker reads the following subset of YAML with the Python standard library.

```yaml
---
type: guide
status: stable
read_when: Checking a documentation change before opening a pull request
description: Checks for changes to a contributor guide.
tags: [documentation, review]
requires: [rules/documentation/document-metadata.md]
---
```

- `type` is `rule`, `guide`, `reference`, `decision`, `research`, `caveat` or `story`.
- `status` is `draft`, `stable` or `deprecated`. The map labels drafts and deprecated documents.
- `read_when` names the task in plain English. Keep it short and omit vertical bars.
- Give a short `description` for subject searches. Use `tags` for shared lowercase topics. Find candidates with `git grep -l '^tags:.*review' -- docs`.
- Choose `requires`, `related` or `replaces` using the [map rule](keep-documentation-map-current.md#choose-a-relation). List paths from `docs/` in brackets, separated by commas. A link to further reading does not create a prerequisite.
- Use `applies_to` only when every edit to the listed files needs the rule. Use paths from the repository root. A trailing `/**` covers a directory. No hook runs when you edit a file.
- For external facts that can change, link the original source beside the claim. Give `verified` and `stale_after` as `YYYY-MM-DD` dates. The [Obsidian and Notion comparison](../../references/obsidian-or-notion.md) is an example. Revisit sources before relying on a page past its review date. Leave dates unchanged if verification fails. Use Git history for authorship and revisions of local rules.

## Connect a story to its checks

Put stories in [docs/stories](../../stories/) and link each from its task. The map leaves stories out to keep the initial reading short.

Follow the [update story](../../stories/update-an-existing-journal.md). In the `Automated checks` table, give each expected result the exact name of a method on `JournalTest` in [the test suite](../../../tests/test_journal.py), or the exact title of a [browser test](../development/test-web-pages.md#write-a-test). A skipped test does not count. Put observations requiring a client or owner under `Manual checks`. Explain what to observe and how to tell whether it passed.

## Regenerate and verify

Run the [documentation commands](../../../DEVELOPMENT.md#check-the-documentation). The generator replaces only the table between the two markers in `AGENTS.md`. Review the diff before committing it.

The check covers local Markdown links and images in the repository root, `docs/`, `skills/journal/`, `.agents/skills/`, `.claude/agents/`, the Claude-specific Impeccable entry, `design-kit/`, `site/README.md` and `vendor/README.md`. Heading checks apply between scanned pages. Use simple relative paths and Markdown headings. The checker skips code examples and makes no network requests. Review links inside third-party snapshots, external links and the meaning of each prerequisite yourself.
