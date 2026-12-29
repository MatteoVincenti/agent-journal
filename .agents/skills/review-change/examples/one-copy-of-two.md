# A check that looked at one copy of two

The setup guide compares the installed skill with its release before the installer replaces the folder. It read `~/.agents/skills/journal`.

- **Case.** Claude Code has a copy of its own in `~/.claude/skills/journal` in place of the link, and the owner edited it.
- **Result.** The check answers `0 local edits`, and the update then replaces the owner's text.
- **How to find it.** Ask who else reads the same file. The [client setup](../../../../skills/journal/SETUP.md#step-5-connect-the-agents) already names both folders.
- **Correction.** `0b03fb6` reads both folders and tests a separate copy.

The code was right for the case that it named. The defect was the case that it did not name.
