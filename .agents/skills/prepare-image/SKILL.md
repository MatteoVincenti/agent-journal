---
name: prepare-image
description: Check, draw, export or record an image of this repository, such as a README illustration, a page drawing, an icon, a photo or a social preview, and keep its approved source in the design kit. Use for a new draft, a review of an export, a replacement or a removal. Skip the construction of a logo, diagrams generated from journal data and text-only changes.
metadata:
  internal: "true"
---

# Prepare a repository image

Read the [kit rule](../../../docs/rules/design/keep-approved-designs.md) and the [image checks](../../../docs/rules/design/images.md) first.

| Case | Do |
| --- | --- |
| A review of a file | Step 1, then step 3 without changes. Report and stop |
| A draft | Steps 1 to 4 |
| The owner approved this exact version | Steps 5 and 6 |
| An image goes away | Look for its other uses, then remove the record and the exports together |

1. Identify the destination, the size where people will see it and what the owner has already decided.
2. Draw in `.design/`, which Git ignores. Use an editor that keeps an editable source. The [drawing programs](references/drawing-programs.md) have commands for screens, components, vector art and photos.
3. Look at the actual export where it will be used, in narrow and wide sizes and in light and dark views. [What to preserve and verify](references/check-and-record.md#choose-an-editable-source) depends on the kind of image.
4. Show the owner that export and name what they still have to decide. Until they say yes, leave the kit and the public files as they are.
5. Add the source, the export and the [record](assets/record.md), as [the procedure](references/check-and-record.md#verify-and-record-the-result) says. Update every use.
6. Run the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files), or `python3 scripts/check_art.py` before staging. Correct and repeat until they pass.

## Easy to miss

- An approval covers one exact file. A new crop or export needs another one.
- A photo can hold the place where it was taken. Read the metadata of the export.
- The checker compares sizes and digests. It cannot tell whether the owner agreed.
- A commit does not change a picture that a hosting service keeps in its settings.

Report the paths, the views you inspected, the checks that passed and what is still unverified.
