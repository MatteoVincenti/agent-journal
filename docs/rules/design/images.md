---
type: rule
status: stable
read_when: Reviewing repository images or changing the design kit
applies_to: [design-kit/**, scripts/check_art.py]
---

# Keep approved sources and exports together

Use `.design/` for private drafts. Git tracks only the empty marker. Work from the current brief and files the owner has provided or approved. A proposal to organise files grants no approval for a particular design.

Once the owner approves the exact version, give it one home under `design-kit/<purpose>/<name>/`. Choose `shared` for reuse, `repository` for the repository page or `readme` for the README alone. Use lowercase letters, digits and hyphens for names. Each folder holds a `README.md` record and the editable sources. Keep public exports under `art/` and link directly to them from the record. A reused export belongs to one record.

Keep each regular file within 1 MiB. Store larger editable originals with Git LFS and scope the attributes to their paths. Commit public exports as ordinary Git blobs so a reader can open them. Verify source rights and remove private metadata. Use invented content for any journal example.

Follow the [approval procedure](../../guides/design/prepare-image.md) when adding, replacing or removing a file. Publishing an image to a hosting service is a separate action.
