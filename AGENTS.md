# Working on Agent Journal

These instructions apply to changes in this repository. For day-to-day use, follow the [user guide](README.md) and your installed journal skill.

## Choose the task

Start with the row that matches the change. Use the [documentation map](#documentation-map) for the relevant rules and guides. Read their prerequisites first.

| Task | Read first | What to check |
| --- | --- | --- |
| Change Python code or its dependencies | [Architecture](docs/rules/development/architecture.md), [code design](docs/rules/development/code-design.md) and [packages](docs/rules/development/packages.md) when applicable | Reproduce the case, check the neighbouring case and run [lint](DEVELOPMENT.md#lint-python). |
| Change installation, updates or client profiles | [Update story](docs/stories/update-an-existing-journal.md), [update procedure](skills/journal/SETUP.md#update-it) and [client setup](skills/journal/SETUP.md#step-5-connect-the-agents) | Run the [update tests](DEVELOPMENT.md#test-an-update). Check the vault path, the pending brief and repeated setup. |
| Change search or prompt hooks | [Hook behaviour](README.md#hooks) and [operations](skills/journal/SCHEMA.md#operations) | Test a relevant question and a different task in the same tool. Check silence, repeated IDs and timeouts separately. |
| Change brief capture or quote checks | [Record a brief](skills/journal/SKILL.md#record-a-brief) and [hook setup](skills/journal/SETUP.md#hooks-the-loop-without-relying-on-memory) | Check refused input, missing evidence and duplicate receipts. |
| Change imports, vocabulary or rules | [Schema](skills/journal/SCHEMA.md#rules-that-do-not-change) and the affected [keeper](skills/journal/references/keeper.md) or [curator](skills/journal/references/curator.md) procedure | Check one decision per brief. Changed rules stay in Draft until the owner approves them. |
| Change note formats | [Schema](skills/journal/SCHEMA.md) | Check that existing notes still pass `check` or document the migration. |
| Change project removal | [Project removal](skills/journal/SKILL.md#a-project-is-renamed-or-deleted) | Test the dry run, confirmation after a change and recovery after interruption in an invented vault. |
| Edit documentation | The section being changed and the code or procedure it describes. Use [write-document](.agents/skills/write-document/SKILL.md) under `docs/`. | Follow local links. Test changed commands in isolation. Several tests execute shell blocks from [SETUP.md](skills/journal/SETUP.md). |
| Review or prepare an image | [prepare-image](.agents/skills/prepare-image/SKILL.md) and the [design kit](design-kit/README.md) | Keep drafts local. Check the exact approved files, their record and rendered use. |
| Review a code change | [review-change](.agents/skills/review-change/SKILL.md) | Review the full diff and state which revision and cases you verified. |
| Change a development skill, agent or hook | [Development procedures](docs/rules/skills/write-skills-agents-and-hooks.md) | Check both client paths and [test installer discovery](DEVELOPMENT.md#check-the-installer-or-a-live-client). |
| Prepare a release | [Version policy](CONTRIBUTING.md#versions) | Run `test_every_file_names_the_same_release` and check the installation command against the intended tag. |

## Documentation map

Run `python3 scripts/docs.py --write` to refresh this table. Keep [user stories](docs/stories/) with their tasks above.

<!-- BEGIN:docs-map -->

| Document | Type | Read when | Read first |
| --- | --- | --- | --- |
| [guides/design/prepare-image.md](docs/guides/design/prepare-image.md) | guide | Preparing a new draft or recording an approved export | [rules/design/images.md](docs/rules/design/images.md) |
| [guides/test-search.md](docs/guides/test-search.md) | guide | Changing how a question selects or ranks journal suggestions | — |
| [obsidian-or-notion.md](docs/obsidian-or-notion.md) | reference | Choosing where to read, share or publish journal material | — |
| [rules/design/images.md](docs/rules/design/images.md) | rule | Reviewing repository images or changing the design kit | — |
| [rules/development/architecture.md](docs/rules/development/architecture.md) | rule | Adding a feature, moving code or changing imports | — |
| [rules/development/code-design.md](docs/rules/development/code-design.md) | rule | Writing Python or reviewing a patch | [rules/development/architecture.md](docs/rules/development/architecture.md) |
| [rules/development/computational-complexity.md](docs/rules/development/computational-complexity.md) | rule | Changing searches, loops, caches or work on a prompt | — |
| [rules/development/packages.md](docs/rules/development/packages.md) | rule | Adding or updating a dependency, linter or CI action | — |
| [rules/development/test-the-stories.md](docs/rules/development/test-the-stories.md) | rule | Changing a user flow or deciding what a test can prove | [rules/documentation.md](docs/rules/documentation.md) |
| [rules/documentation.md](docs/rules/documentation.md) | rule | Adding, moving or editing a document or changing the map | — |
| [rules/skills/write-skills-agents-and-hooks.md](docs/rules/skills/write-skills-agents-and-hooks.md) | rule | Creating or changing contributor skills, reviewers or hooks | — |
| [rules/workflows/propose-and-write-workflows.md](docs/rules/workflows/propose-and-write-workflows.md) | rule | Automating a repeated task or proposing a new hook | — |

<!-- END:docs-map -->

## Keep development separate from installation

- Work on the source under [skills/journal](skills/journal/). The installed skill and the script in a user's vault are separate copies. Keep the product usable without this checkout.
- Keep `journal.py` self-contained and use the Python standard library. Use invented notes, paths and client settings for tests and examples.
- Keep contributor skills internal under `.agents/skills/`. The installer must offer only `journal` by default. Keep the reviewer and Git hooks in the checkout.

Use the [development guide](DEVELOPMENT.md) for local checks and the [contribution guide](CONTRIBUTING.md#change-the-code) before opening a pull request.
