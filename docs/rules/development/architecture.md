---
type: rule
status: stable
description: Dependency direction, decision boundaries and recovery in a single-file distribution.
tags: [architecture, python, distribution]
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

## Decide where a change belongs

Start at a real caller. A second event format needs an adapter only where the clients differ. Translate it to existing values at the boundary. Adding a third client should leave the decision tests unchanged. If a conditional on a client name appears inside ranking, trace which missing input forced it there.

Keep the choice to write separate from the write. Identify the authoritative input, which process owns it, how conflicts are detected and what another process sees after interruption. Return a failure the caller can act on. Never rebuild a missing piece of a note from a derived index.

Choose a fallback by capability. Exercise an unavailable optional feature, a malformed response and a working feature separately. Check which states permit a slower path within the original time limit. A missing dependency must never turn a refused operation into a permitted write.

## Keep development files in the checkout

Put contributors' commands under [scripts](../../../scripts/), fixtures and assertions in [tests](../../../tests/), and client procedures in [the development skills](../../../.agents/skills/). Use temporary paths and invented data. Development tools may inspect the distributed code. Imports in the opposite direction break a vault installation.

[Repository tests](../../../tests/test_repository.py) exercise a standalone copy, check imports and follow direct calls from the two prompt decisions to catch file and client access. Review dynamic calls, callbacks and changes to other commands separately.
