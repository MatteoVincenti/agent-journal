---
type: guide
status: stable
read_when: Preparing a new draft or recording an approved export
requires: [rules/design/images.md]
---

# Check an image before it enters the kit

1. Confirm the use, provenance and permitted publication of the material. Keep drafts local. For a review request, inspect files without changing them.
2. Show the proposed export where it will be used. Inspect the actual crop, legibility and alternative text at narrow and wide sizes, in light and dark views where relevant. Check a static alternative for motion. Inspect private metadata and external references separately.
3. Obtain the owner's decision on the exact version. Until then leave the tracked kit and public files untouched.
4. For an approved version, add the source, public export and record. State the purpose, rights, tool version, export settings and destination. Use one approval line and one line per file in this format, replacing the example fields with actual values.

```text
Approved on YYYY-MM-DD
- Source [Editable file](name.ext) `source-sha256`
- Export [Preview](../../../art/name.png) WIDTHxHEIGHT `export-sha256`
```

Compute the lowercase SHA-256 of each file with `shasum -a 256` on macOS or `sha256sum` on Linux. For an LFS source use the original bytes. Compare the digest and byte count with the staged pointer before opening the source and reproducing the export. List the record in the [kit](../../../design-kit/README.md).

Run the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files). For a quick check before staging, `python3 scripts/check_art.py` reads the working tree. Use the staged check for large LFS sources so the checker sees their pointers.

The checker reads PNG and GIF headers and the rounded SVG viewBox. It checks paths, dates, file sizes and digests, including the object ID in an LFS pointer. It cannot verify the owner's consent, downloadability, visual quality or full image integrity. Report those observations separately.

When replacing a file, renew the approval and hashes. For a removal, delete the retired record and exports only after checking other uses. Confirm the rendered result and report any separate hosting change.
