---
type: rule
status: stable
description: File limits, privacy and export checks for repository images.
tags: [design, images, files]
requires: [rules/design/keep-approved-designs.md]
read_when: Reviewing repository images or changing the design kit
applies_to: [design-kit/**, assets/**, scripts/check_art.py]
---

# Check files at their destination

Use the [kit rule](keep-approved-designs.md) for ownership, approval and placement. Choose dimensions from the actual destination. Check a raster export at its displayed size and inspect the source at full resolution. For a vector, preserve a meaningful viewBox and inspect clipping, font substitution, linked resources and legibility at the smallest size. Inspect the final file separately from its editor preview.

Keep each regular file within 1 MiB. Store larger editable originals with Git LFS and scope the attributes to their paths. Commit public exports as ordinary Git blobs so a reader can open them. Verify source rights and remove private metadata. Use invented content for any journal example.

Keep essential instructions in text. Give informative images a useful description at the point of use. For an animated preview, check a still alternative. Follow the [approval procedure](../../../.agents/skills/prepare-image/references/check-and-record.md) when adding, replacing or removing a file. Publishing an image to a hosting service is a separate action. An image on a web page also follows the [page rule](write-web-pages.md#images).
