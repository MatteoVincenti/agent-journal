---
name: write-document
description: Create, edit, move or remove an Agent Journal document under docs/ and maintain the generated AGENTS.md map. Use for a new project rule, guide, decision or user story. Skip private journal entries and standalone README edits.
metadata:
  internal: "true"
---

# Write a repository document

1. Read the [metadata rule](../../../docs/rules/documentation/document-metadata.md) and [map procedure](../../../docs/rules/documentation/keep-documentation-map-current.md). Run `python3 scripts/docs.py --for PATH` on each affected path and locate the existing subject in [the map](../../../AGENTS.md#documentation-map). Check the command or source that establishes the facts.
2. Update the owning page. Add a new one only when a distinct task needs it. For a user story follow the [story rule](../../../docs/rules/development/test-the-stories.md). Repair inbound links and prerequisites after a move.
3. Run `python3 scripts/docs.py --write`, inspect the map diff and run `python3 scripts/docs.py --check`. Resolve errors and repeat. Check changed commands in isolation and run any named tests.

Report which task now leads to the document, the checks and any facts still awaiting verification.
