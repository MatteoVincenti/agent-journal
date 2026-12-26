---
type: story
status: stable
description: Preserve a waiting brief and local settings through two installations.
tags: [installation, testing, clients]
related: [guides/verify-client-setup.md]
read_when: Changing how an existing journal or its client profiles are updated
---

# Update an existing journal without losing a pending brief

As a journal owner, I want my chosen import and consolidation thresholds and any waiting brief to survive a skill and script update. I should be able to set the limits once for all clients using this vault.

## What the owner sees

1. The owner can change a single limit or all three with [the threshold command](../../README.md#configure-thresholds). Before the update, the agent identifies the vault, selected clients, active script version and any environment overrides. A user who changed defaults in an older script gets a one-time transfer to vault settings.
2. The owner installs the chosen tag. The new skill may still contain path placeholders. The clients continue to use the previous vault script until it is updated.
3. The agent follows [Update it](../../skills/journal/SETUP.md#update-it), shows differences and gets approval before replacing existing files. If the owner has already said yes to this version, that yes covers the script and the skill files without local edits, as in [Hear about a new release](propose-an-update.md). It skips the first installation demo because that demo claims waiting briefs.
4. The agent reports both versions, the active thresholds and the result of `check`. The brief is still waiting. Repeating the update leaves it there.

```mermaid
flowchart TD
    A[Record versions and waiting brief] --> B[Install the selected journal skill]
    B --> C{Vault changes approved?}
    C -->|No| D[Leave the active vault unchanged and report the pending changes]
    C -->|Yes| E[Apply reviewed changes and restore the vault paths]
    E --> F{Versions, settings and inbox verified?}
    F -->|No| G[Report the mismatch and inspect the affected copy]
    F -->|Yes| H[Repeat with the same tag and compare the inbox]
```

## Automated checks

Run the [focused command](../../DEVELOPMENT.md#test-an-update) against an invented vault. Each row names a method in [JournalTest](../../tests/test_journal.py).

| Expected result | Test |
| --- | --- |
| Initial setup creates the client profiles and leaves an existing hook file for manual merging. | `test_the_guide_works_from_an_empty_folder_to_the_deletion_of_the_demo` |
| A separate Claude skill directory, wrong link or broken link gets a warning on both runs. The shared link continues to work. | `test_setup_reports_a_divergent_claude_skill_without_writing_through_it` |
| A redirected shared directory stops automatic copies. A new Claude link resolves to the shared directory even at a different directory depth. | `test_setup_checks_the_shared_destination_before_writing_and_verifies_new_aliases` |
| Reading thresholds leaves the vault unchanged even when one brief makes the import due. | `test_the_guide_checks_thresholds_without_claiming_a_due_inbox` |
| Partial edits, environment overrides and reset keep saved and effective values distinct. | `test_thresholds_persist_partial_edits_and_isolate_process_overrides` |
| Either import limit can make a batch due. Domain limits work independently. | `test_thresholds_control_import_age_count_and_consolidation` |
| Invalid data stops a write before the inbox changes. | `test_thresholds_reject_invalid_settings_before_any_inbox_write` |
| An older script's settings transfer once to the chosen vault even when the process points elsewhere. | `test_thresholds_guide_pins_the_vault_and_migrates_legacy_defaults` |
| Two simulated reinstalls preserve vault thresholds and restore the script path in the skill and both procedures. The client instruction sections and hook counts stay stable. The inbox is byte-for-byte unchanged. | `test_reinstalling_the_skill_restores_the_vault_path_without_claiming_briefs` |
| An update from a clone stages replacements for locally edited skill files, leaving those files and the inbox untouched. | `test_update_from_a_clone_preserves_custom_files_and_pending_briefs` |

## Manual checks

Use the [diagnostic checklist](../../skills/journal/SETUP.md#diagnose-an-incomplete-update) to distinguish a supported variation from an interrupted update. Record any client stage that remains unobserved.

Use an [isolated installation](../../DEVELOPMENT.md#check-the-installer-or-a-live-client) with one invented brief, a custom domain, a synonym, non-default thresholds and an unrelated client setting. Record their values and the inbox contents before starting.

- Follow the [user update instructions](../../README.md#update-an-existing-journal) from a previous tag to the target tag. Select `journal` by name and check [installer discovery](../guides/verify-client-setup.md) separately. Compare the downloaded skill version with the active vault version before replacing the script. A download alone leaves the update incomplete.
- Decline a proposed vault replacement in an isolated run. Check the active script and inbox against the originals. Report the downloaded skill separately and identify any path placeholders still awaiting setup. Resume from the comparison before trying the approved path.
- For a schema change, compare the vault's `SCHEMA.md` with the [prepared copy](../../skills/journal/SETUP.md#step-4-fill-in-the-paths) in `$VAULT/setup/SCHEMA.md`. The downloaded template still contains `{{VAULT}}`. Preserve the existing domain rows.
- Review the proposed changes, including any local script edits. After approval, verify that both versions match the target and that the vault check ends with `all checks passed.`
- Compare the inbox, domain, synonym and unrelated setting with their original values. Read the [thresholds in each client](../../skills/journal/SETUP.md#check-the-active-thresholds) without running `claim`.
- Repeat with the same tag. Check for [leftover files](../../skills/journal/SETUP.md#check-for-leftover-files), one keeper and one curator per selected client, and one journal command per enabled hook event. Compare the inbox again.
