---
type: story
status: stable
read_when: Changing how an existing journal or its client profiles are updated
---

# Update an existing journal without losing a pending brief

As a journal owner, I want to update the skill and the script my clients run while a brief is waiting, so that the keeper can import it in the next regular batch.

## What the owner sees

1. Before the update, the agent identifies the existing vault, selected clients, active script version and thresholds.
2. The owner installs the chosen tag. The new skill may still contain path placeholders. The clients continue to use the previous vault script until it is updated.
3. The agent follows [Update it](../../skills/journal/SETUP.md#update-it), shows differences and gets approval before replacing existing files. It skips the first installation demo because that demo claims waiting briefs.
4. The agent reports both versions, the active thresholds and the result of `check`. The brief is still waiting. Repeating the update leaves it there.

## Automated checks

Run the [focused command](../../DEVELOPMENT.md#test-an-update) against an invented vault. Each row names a method in [JournalTest](../../tests/test_journal.py).

| Expected result | Test |
| --- | --- |
| Initial setup creates the client profiles and leaves an existing hook file for manual merging. | `test_the_guide_works_from_an_empty_folder_to_the_deletion_of_the_demo` |
| Reading thresholds leaves the vault unchanged even when one brief makes the import due. | `test_the_guide_checks_thresholds_without_claiming_a_due_inbox` |
| Two simulated reinstalls restore the script path in the skill and both procedures. The client instruction sections and hook counts stay stable. The inbox is byte-for-byte unchanged. | `test_reinstalling_the_skill_restores_the_vault_path_without_claiming_briefs` |
| An update from a clone stages replacements for locally edited skill files, leaving those files and the inbox untouched. | `test_update_from_a_clone_preserves_custom_files_and_pending_briefs` |

## Manual checks

Use an [isolated installation](../../DEVELOPMENT.md#check-the-installer-or-a-live-client) with one invented brief, a custom domain, a synonym, non-default thresholds and an unrelated client setting. Record their values and the inbox contents before starting.

- Follow the [user update instructions](../../README.md#update-an-existing-journal) from a previous tag to the target tag. Compare the downloaded skill version with the active vault version before replacing the script. A download alone leaves the update incomplete.
- For a schema change, compare the vault's `SCHEMA.md` with the [prepared copy](../../skills/journal/SETUP.md#step-4-fill-in-the-paths) in `$VAULT/setup/SCHEMA.md`. The downloaded template still contains `{{VAULT}}`. Preserve the existing domain rows.
- Review the proposed changes, including any local script edits. After approval, verify that both versions match the target and that the vault check ends with `all checks passed.`
- Compare the inbox, domain, synonym and unrelated setting with their original values. Read the [thresholds in each client](../../skills/journal/SETUP.md#check-the-active-thresholds) without running `claim`.
- Repeat with the same tag. Check for [leftover files](../../skills/journal/SETUP.md#check-for-leftover-files), one keeper and one curator per selected client, and one journal command per enabled hook event. Compare the inbox again.
