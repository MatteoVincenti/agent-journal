---
type: guide
status: stable
description: Check editable sources, reproduce an export and record the approved bytes.
tags: [design, provenance, images]
read_when: Preparing a new draft or recording an approved export
requires: [rules/design/images.md]
---

# Check an image before it enters the kit

## Choose an editable source

| Input | Preserve while working | Verify in the export |
| --- | --- | --- |
| Layout | Frames, constraints, text styles and dimensions of the approved frame | Compare line breaks, alignment and cropping with the rendered destination. |
| Photograph | The private original and a non-destructive edit recipe, including crop and colour settings | Check the colour profile, orientation, shadows and removed location metadata. Share only material cleared for the kit. |
| Composite | Separate layers, masks and adjustment settings | Reopen with external assets disconnected. Check edges and transparency against both light and dark surfaces. |
| Vector | Editable paths, text and a record of the fonts and licences | Reopen at the intended scale and inspect the viewBox, strokes, clipping and external references. |

Use a local editor that can recreate the requested output. Keep private originals outside the tracked source. If a necessary input cannot be shared, establish a reproducible substitute with the owner before approving the kit record.

## Verify and record the result

1. Confirm the use, provenance and permitted publication of the material. Keep drafts local. For a review request, inspect files without changing them.
2. Show the proposed export where it will be used. Inspect the actual crop, legibility and alternative text at narrow and wide sizes, in light and dark views where relevant. Check a static alternative for motion. Inspect private metadata and external references separately.
3. Obtain the owner's decision on the exact version. Until then leave the tracked kit and public files untouched.
4. For an approved version, add the source, public export and record. State the purpose, rights, tool version, export settings and destination. Use one approval line and one line per file in this format, replacing the example fields with actual values.

```text
Approved on YYYY-MM-DD
- Source [Editable file](name.ext) `source-sha256`
- Export [Preview](../../../assets/name.png) WIDTHxHEIGHT `export-sha256`
```

Compute the lowercase SHA-256 of each file with `shasum -a 256` on macOS or `sha256sum` on Linux. For an LFS source use the original bytes. Compare the digest and byte count with the staged pointer before opening the source and reproducing the export. List the record in the [kit](../../../design-kit/README.md).

Run the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files). For a quick check before staging, `python3 scripts/check_art.py` reads the working tree. Use the staged check for large LFS sources so the checker sees their pointers.

The checker reads PNG and GIF headers and the rounded SVG viewBox. It checks paths, dates, file sizes and digests, including the object ID in an LFS pointer. It cannot verify the owner's consent, downloadability, visual quality or full image integrity. Report those observations separately.

When replacing a file, renew the approval and hashes. For a removal, delete the retired record and exports only after checking other uses. Confirm the rendered result and report any separate hosting change.
