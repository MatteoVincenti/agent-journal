---
type: caveat
status: stable
description: Limits of the index snapshot, generated map, installer and client checks.
read_when: A local check passes but the commit, installation or client behaves differently
tags: [verification, git, installation]
---

# A passing check belongs to one copy

> [!WARNING]
> The working directory, Git index, published tag, installed skill and active vault script can all differ. Record which one you checked before acting on the result.

| Observation | Remaining question | How to investigate |
| --- | --- | --- |
| Local links and map pass | Are the new page and the map staged together? | Compare `git diff` and `git diff --cached`. Run the [index check](../../DEVELOPMENT.md#check-the-staged-files). |
| The index check passes | Were all behaviours exercised? | It checks a temporary copy of the index with LFS downloads disabled. Run the relevant tests and the full suite on the intended revision. |
| A story names a real test | Does it catch this failure? | Execute the named test and inspect its assertion against the observed result. The checker reads the syntax tree. |
| The installer lists one skill | Did a selected client load the right copy? | Compare the content and the effective procedure in an isolated installation, separately from discovery. |
| The journal passes `check` | Were local edits or unresolved paths left for review? | The [clone update test](../../tests/test_journal.py) preserves existing edits and prepares the resolved paths separately. Inspect the three installed pointers. |

These boundaries keep ordinary validation offline and avoid reading personal settings. Report the exact revision and remaining uncertainty. Fix a forgotten file or a stale map at its source. Do not stage unrelated work to make the snapshots match.
