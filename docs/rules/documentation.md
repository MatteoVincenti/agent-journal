---
type: rule
status: stable
read_when: Adding, moving or editing a document or changing the map
applies_to: [docs/**, scripts/docs.py]
---

# Keep the documentation map current

Start from [the map](../../AGENTS.md#documentation-map). Update the document that owns the subject. Keep commands used during installation in [SETUP.md](../../skills/journal/SETUP.md) so that a user without this checkout can run them.

## Describe the task

Start each Markdown file under `docs/` with a block like this one. Use one field per line between `---` markers. The checker reads the following subset of YAML with the Python standard library.

```yaml
---
type: guide
status: stable
read_when: Checking a documentation change before opening a pull request
requires: [rules/documentation.md]
---
```

- `type` is `rule`, `guide`, `reference`, `decision`, `research`, `caveat` or `story`.
- `status` is `draft`, `stable` or `deprecated`. The map labels drafts and deprecated documents.
- `read_when` names the task in plain English. Keep it short and omit vertical bars.
- Use `requires` only for documents that must be read first. List their paths from `docs/` in brackets, separated by commas. A link to further reading does not create a prerequisite.
- Use `applies_to` only when every edit to the listed files needs the rule. Use paths from the repository root. A trailing `/**` covers a directory. No hook runs when you edit a file.
- For facts that can change, link the original source beside the claim. Give `verified` and `stale_after` as `YYYY-MM-DD` dates. The [Obsidian and Notion comparison](../obsidian-or-notion.md) is an example. When the check warns, revisit the sources before relying on them. Move the dates only after a new review.

## Connect a story to its checks

Put stories in [docs/stories](../stories/) and link each from its task. The map leaves stories out to keep the initial reading short.

Follow the [update story](../stories/update-an-existing-journal.md). In the `Automated checks` table, give each expected result the exact name of a method on `JournalTest` in [the test suite](../../tests/test_journal.py). Put observations requiring a client or owner under `Manual checks`. Explain what to observe and how to tell whether it passed.

## Regenerate and verify

Run the [documentation commands](../../DEVELOPMENT.md#check-the-documentation). The generator replaces only the table between the two markers in `AGENTS.md`. Review the diff before committing it.

The check covers local Markdown links and images in the repository root, `docs/`, `skills/journal/`, `.agents/skills/`, `.claude/agents/` and `design-kit/`, including heading links. Use simple relative paths and Markdown headings. The checker skips code examples and makes no network requests. Review external links and the meaning of each prerequisite yourself.
