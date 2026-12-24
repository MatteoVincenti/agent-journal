---
type: rule
status: stable
read_when: Adding a feature, moving code or changing imports
applies_to: [skills/journal/journal.py, scripts/**]
---

# Keep the vault script independent

A user copies [journal.py](../../../skills/journal/journal.py) into a vault. That file must still run after the checkout, installer and development environment have been removed. Keep the public templates and procedures beside it in [the distribution](../../../skills/journal/).

## Follow a request inward

| Responsibility | Prompt example | Boundary |
| --- | --- | --- |
| Client and command line | `hook` decodes an event. `main` selects a command. | Validate external input and translate the result into the client's format here. |
| Coordination | `prompt_search` chooses a project and obtains the search data. | Manage time limits, file access and side effects around the decision. |
| Decision | `prompt_eligible` rejects unsuitable notes. `prompt_matches` ranks the candidates. | Accept explicit values. Return a result without opening a vault, starting a process or printing client output. |

Group related functions by task inside the script. Add a helper when two callers share a decision or a boundary needs independent tests. Use only the responsibilities a task needs. For example, changing how to recognise an operation belongs with the matching functions. A new transcript format should leave them untouched.

The Markdown files hold journal state. Keep generated indexes disposable. A change to stored data needs tests with existing notes, a second run and an interrupted write where relevant.

## Keep development files in the checkout

Put contributors' commands under [scripts](../../../scripts/), fixtures and assertions in [tests](../../../tests/), and client procedures in [the development skills](../../../.agents/skills/). Use temporary paths and invented data. Development tools may inspect the distributed code. Imports in the opposite direction break a vault installation.

[Repository tests](../../../tests/test_repository.py) exercise a standalone copy, check imports and follow direct calls from the two prompt decisions to catch file and client access. Review dynamic calls, callbacks and changes to other commands separately.
