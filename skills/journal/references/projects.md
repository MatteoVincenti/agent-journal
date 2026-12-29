# A project is renamed or deleted

`$J` is the path at the start of [SKILL.md](../SKILL.md). Run the commands from the project's folder.

- Renamed, transferred, private or archived: nothing is deleted. `python3 "$J" projects --refresh` follows a rename by repository id, when the project's page lists the id under `repo_ids` (`gh api repos/OWNER/NAME --jq .id`) and its names under `repos`. Without an id, add the new name under `aliases` in the project's page.
- Deleted: a missing folder, a 404 or a failed request is never proof. Act only when the owner says the project is deleted and its notes must go.
  1. Run `python3 "$J" purge --project NAME`. It changes nothing and lists what would go.
  2. Show the owner the list. For each note shared with other projects, ask whether to delete it (`--drop`) or keep it without any trace of the project (`--keep`, after you edit out the lines it reports as blocked). Never edit `journal.py`, `SCHEMA.md` or a note of another project to clear such a line: when the name is also a common word, stop and ask the owner.
  3. Retire a rule left without sources: `### ID (Retired YYYY-MM-DD)`, with no trace of the project.
  4. Run the dry run again with the owner's choices, e.g. `python3 "$J" purge --project NAME --drop JRN-3,JRN-9 --keep JRN-12`, because an edit or a choice changes the code. Show the new list.
  5. Only after the owner says yes to it, run the same command with `--confirm CODE`. The code proves that the notes did not change since the dry run, not that the owner agreed.
  6. Tell the owner what the tool cannot reach: copies of the vault (version control, backups, synchronised services), Obsidian File recovery, agent session histories.
