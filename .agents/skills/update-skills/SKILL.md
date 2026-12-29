---
name: update-skills
description: Compare the third-party skills in vendor/ with their sources, review what a newer version changes, update one source or retire it. Use before a visual task, when a skill looks old, when a source is archived and when the owner asks for a newer version of Impeccable, UI UX Pro Max, Modern Web Guidance or Playwright. Skip the journal skill, npm and Python packages and GitHub Actions.
metadata:
  internal: "true"
---

# Update the third-party skills

A skill gives instructions to agents and can run scripts with their permissions. Never update one without the owner's yes. The [source inventory](../../../vendor/README.md) says what each source contains and which local changes it needs.

1. **Compare.** This needs `gh` and changes nothing:

   ```sh
   python3 .agents/skills/update-skills/scripts/compare_versions.py
   ```

   `BEHIND` names a newer version. `UNCHECKED` means that you know nothing about that source, so say it. The [script](scripts/compare_versions.py) ends with status 1 in that case.
2. **Review.** Read the release notes and [the change](references/update-one-source.md#read-the-change): new commands, network calls, providers, keys and instructions that contradict this repository.
3. **Ask.** Name the installed and the new version, what it solves, what it risks and what goes with it. If a source is archived or has had no push for a year, propose a replacement or its removal.
4. **[Apply it](references/update-one-source.md#apply-it)** to one source, with its licence, the local adaptations and the new digest.
5. **Check.** Run the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files) and [installer discovery](../../../DEVELOPMENT.md#check-the-installer-or-a-live-client). Try a request that matches, a nearby one that does not and a restricted one. Inspect one local capability on its own. Correct and repeat until they pass.

## Easy to miss

- A digest identifies the local files. It does not prove where they came from.
- The installer must offer only `journal`. Keep the `internal` mark and the name `UPSTREAM.md`.
- Two procedures can share a launcher. Update every module of the same source together.
- If a check fails, keep the previous snapshot. Never run an installer over a personal setup to fix a test here.

Report the versions, what you reviewed, the client that you tried and any source that stays unchecked.
