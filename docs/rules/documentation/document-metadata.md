---
type: rule
status: stable
description: Fields, ownership and evidence for a repository document.
read_when: Writing or revalidating a document in docs
tags: [documentation, evidence, metadata]
related: [references/obsidian-or-notion.md, stories/update-an-existing-journal.md]
applies_to: [docs/**, AGENTS.md, CLAUDE.md, scripts/docs.py, tests/test_docs.py]
---

# Give each document an owner and a reason to read it

Start from [the map](../../../AGENTS.md#documentation-map). Update the document that owns the subject. Keep commands used during installation in [SETUP.md](../../../skills/journal/SETUP.md) so that a user without this checkout can run them.

Write in English. Describe how the current revision works. Link a source of truth instead of repeating it. Keep private notes, transcripts and decisions from unrelated products out of the documentation.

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
- Choose `requires`, `related` or `replaces` using the [guide on relations](../../../.agents/skills/write-document/references/relations-and-map.md#choose-a-relation). List paths from `docs/` in brackets, separated by commas. A link to further reading does not create a prerequisite.
- Use `applies_to` only when every edit to the listed files needs the rule. Use paths from the repository root. A trailing `/**` covers a directory. No hook runs when you edit a file.
- For external facts that can change, link the original source beside the claim. Give `verified` and `stale_after` as `YYYY-MM-DD` dates. The [Obsidian and Notion comparison](../../references/obsidian-or-notion.md) is an example. Revisit sources before relying on a page past its review date. Leave dates unchanged if verification fails. Use Git history for authorship and revisions of local rules.

## Regenerate and verify

Run the [documentation commands](../../../DEVELOPMENT.md#check-the-documentation). The generator replaces only the table between the two markers in `AGENTS.md`. Review the diff before committing it. The [write-document](../../../.agents/skills/write-document/SKILL.md) skill holds the templates, the choice of the type and what the check covers.
