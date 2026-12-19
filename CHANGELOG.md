# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `journal.py context` prints a short briefing for the current project: the strongest rules (Approved first, then by the number of notes that prove them) and the newest verified notes, under a character limit.
- `journal.py hook session-start` runs `context` for a client hook. It is silent on any problem, and `JOURNAL_HOOK=off` turns it off. The setup guide has an optional step that connects it to Claude Code, so that the journal is read at the start of each session without the agent having to remember it.
- The skill `journal-retro` closes a session: it proposes at most three briefs, waits for the owner's yes, and records them. Zero briefs is a valid answer.

## [1.1.0] - 2026-12-19

### Added

- Agent files for GitHub Copilot CLI, and a section of the setup guide for any other client.
- `add --author` takes the name of any product in one capitalised word, such as Copilot or Cursor. Before, it took only Claude, Codex and Owner.

### Changed

- No file names a model. The two agents asked for a fixed Claude model; now Claude Code and Codex use the model of the session, and Copilot its default. An import can cost more when the session runs on an expensive model: the skill says what to choose when the client allows it.
- The procedures of the two agents are in the skill, in `references/`, and no longer in the folder of Claude Code. The agent files of each client only point to them. The setup guide says how to update from 1.0.

## [1.0.1] - 2026-12-18

### Fixed

- A new note that contradicts a rule now starts the curator at once. Before, the keeper reported the contradiction and nothing followed: the curator ran only for a domain with at least 20 notes to consolidate, so a wrong rule could stay in use.
- Between two decisions of the owner on the same subject the later one holds. The owner is asked only when their dates and text do not settle it, and the question comes in the next reply.

### Changed

- The README explains how the journal works with an animation, and the project has a logo.

## [1.0.0] - 2026-12-18

### Added

- The skill `journal` for Claude Code and Codex, and the two agents that import notes and propose rules.
- The tool `journal.py`: search, reading, briefs, import, numbering, links, checks, renames and deletion of a project.
- The setup guide, with the steps to update and to remove everything.
- A comparison of [Obsidian and Notion](docs/obsidian-or-notion.md) for the notes of an agent.

[Unreleased]: https://github.com/MatteoVincenti/agent-journal/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/MatteoVincenti/agent-journal/releases/tag/v1.0.0
