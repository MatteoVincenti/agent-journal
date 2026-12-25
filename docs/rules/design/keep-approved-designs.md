---
type: rule
status: stable
description: How to preserve editable sources and review a replacement or withdrawal.
read_when: Approving, replacing or retiring a design or its source
tags: [design, provenance, approval]
related: [guides/design/prepare-image.md]
---

# Preserve the approved version

The [design kit](../../../design-kit/README.md) records work approved for this repository. An empty kit is valid. Design tools, sample palettes, upstream examples and a reference from another project carry no approval for this project.

## From brief to source

Start from the destination and current approved record. Where the work changes a user path, check the [story](start-from-a-user-story.md) first. Use the minimum copy of an editable source needed for the draft, under `.design/`. Keep intermediate variants, backups, prompts, local paths and camera originals out of Git. Watch for metadata, linked fonts, external images and text that identifies a private vault.

Show the actual export in context and identify the exact revision the owner is evaluating. Approval of a direction, an earlier crop or a folder structure does not approve the current export. For a revision, start from the editable source and produce the export again. Do not repair only the exported copy.

## After approval

- Give the approved version one canonical home under `design-kit/<purpose>/<name>/`, using `shared`, `repository` or `readme` as the purpose. Use lowercase letters, digits and hyphens for names. Place public exports in `assets/`. Follow the [record format](../../guides/design/prepare-image.md) and [file checks](images.md).
- Record why the design works, what the owner saw, tool versions, licence and origin of third-party material, reproduction steps and any dependency that cannot be embedded. Preserve enough detail for a second person to export it again.
- The project page is the exception: its sources, its exports and the [record of its approval](../../../site/README.md#approval) stay together in `site/`, because the page is built and tested there.
- Commit source, record, export, kit index and changed uses together. Keep one record for a reused export. An additional use does not authorize an external publication.
- Before retiring a record, inspect inbound links and all uses. Preserve any source or export still serving an approved use. Confirm removal and verify the resulting page and kit. Protect drafts when retiring a worktree.
