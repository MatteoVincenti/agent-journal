# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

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

[Unreleased]: https://github.com/MatteoVincenti/agent-journal/compare/v1.0.1...HEAD
[1.0.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/MatteoVincenti/agent-journal/releases/tag/v1.0.0
