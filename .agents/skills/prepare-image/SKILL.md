---
name: prepare-image
description: Check or prepare an image for this repository, including a README illustration or a social preview. Use when reviewing an export, placing an approved source in the design kit or replacing an image. Skip diagrams generated from journal data and text-only changes.
metadata:
  internal: "true"
---

# Prepare a repository image

1. Read the [kit rule](../../../docs/rules/design/keep-approved-designs.md), [image checks](../../../docs/rules/design/images.md) and [working procedure](../../../docs/guides/design/prepare-image.md). Identify the destination and whether the request is a review, a draft or an approved change.
2. For a review, inspect the supplied files in place and stop after reporting the findings. For a draft, keep work in `.design/`. Show the actual export in context and record what the owner has yet to decide.
3. For an approved change, check the exact files against the approval, update the kit record and check all uses. Run the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files) on the files intended for the commit. If staging is outside the task, run `python3 scripts/docs.py --check` and the working tree check in the guide where applicable. Correct any errors within scope and repeat the checks.

Report the paths, views inspected, checks that passed and anything still unverified. A Git change does not update a hosting service's settings.
