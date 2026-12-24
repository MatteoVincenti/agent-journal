# Working on Agent Journal

These instructions apply to changes in this repository. For day-to-day use, follow the [user guide](README.md) and your installed journal skill.

## Choose the task

Start with the row that matches the change. Use the [documentation map](#documentation-map) for the relevant rules and guides. Read their prerequisites first.

| Task | Read first | What to check |
| --- | --- | --- |
| Change installation, updates or client profiles | [Update story](docs/stories/update-an-existing-journal.md), [update procedure](skills/journal/SETUP.md#update-it) and [client setup](skills/journal/SETUP.md#step-5-connect-the-agents) | Run the [update tests](DEVELOPMENT.md#test-an-update). Check the vault path, the pending brief and repeated setup. |
| Change search or prompt hooks | [Hook behaviour](README.md#hooks) and [operations](skills/journal/SCHEMA.md#operations) | Test a relevant question and a different task in the same tool. Check silence, repeated IDs and timeouts separately. |
| Change brief capture or quote checks | [Record a brief](skills/journal/SKILL.md#record-a-brief) and [hook setup](skills/journal/SETUP.md#hooks-the-loop-without-relying-on-memory) | Check refused input, missing evidence and duplicate receipts. |
| Change imports, vocabulary or rules | [Schema](skills/journal/SCHEMA.md#rules-that-do-not-change) and the affected [keeper](skills/journal/references/keeper.md) or [curator](skills/journal/references/curator.md) procedure | Check one decision per brief. Changed rules stay in Draft until the owner approves them. |
| Change note formats | [Schema](skills/journal/SCHEMA.md) | Check that existing notes still pass `check` or document the migration. |
| Change project removal | [Project removal](skills/journal/SKILL.md#a-project-is-renamed-or-deleted) | Test the dry run, confirmation after a change and recovery after interruption in an invented vault. |
| Edit documentation | The section being changed and the code or procedure it describes | Follow local links. Test changed commands in isolation. Several tests execute shell blocks from [SETUP.md](skills/journal/SETUP.md). |
| Prepare a release | [Version policy](CONTRIBUTING.md#versions) | Run `test_every_file_names_the_same_release` and check the installation command against the intended tag. |

## Documentation map

Run `python3 scripts/docs.py --write` to refresh this table. Keep [user stories](docs/stories/) with their tasks above.

<!-- BEGIN:docs-map -->

| Document | Type | Read when | Read first |
| --- | --- | --- | --- |
| [guides/test-search.md](docs/guides/test-search.md) | guide | Changing how a question selects or ranks journal suggestions | — |
| [obsidian-or-notion.md](docs/obsidian-or-notion.md) | reference | Choosing where to read, share or publish journal material | — |
| [rules/documentation.md](docs/rules/documentation.md) | rule | Adding, moving or editing a document or changing the map | — |

<!-- END:docs-map -->

## Keep development separate from installation

- Work on the source under [skills/journal](skills/journal/). The installed skill and the script in a user's vault are separate copies. Keep the product usable without this checkout.
- Keep `journal.py` self-contained and use the Python standard library. Use invented notes, paths and client settings for tests and examples.
- Keep development procedures in repository documents. Another `SKILL.md` can appear in the public installer.

Use the [development guide](DEVELOPMENT.md) for local checks and the [contribution guide](CONTRIBUTING.md#change-the-code) before opening a pull request.
