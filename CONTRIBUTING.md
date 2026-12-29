# Contributing

Issues and pull requests are welcome. The project has one maintainer, so an answer can take time.

## Report or propose

Open an issue with one of the [forms](https://github.com/MatteoVincenti/agent-journal/issues/new/choose): bug report, feature request or question. Report a vulnerability in private, as [SECURITY.md](SECURITY.md) says.

Open an issue before you write a large change or one that alters the shape of the notes. For a small fix, a pull request is enough.

## Change the code

1. Create a branch from `main` in your fork or, if you have write access, in this repository. Use a [separate worktree](docs/rules/git/keep-worktrees-inside.md) for concurrent work. Only the maintainer can write to `main`. Every contribution arrives through a pull request.
2. For a new or changed user flow, describe the outcome and how to verify it. See [the update story](docs/stories/update-an-existing-journal.md) for an example. For a bug, start with a test that fails before the fix.
3. Make the change. Add tests for changed behaviour and update the guides that describe it. [Set up Ruff](DEVELOPMENT.md#lint-python), [check the staged files](DEVELOPMENT.md#check-the-staged-files) and run the [full suite](DEVELOPMENT.md#run-the-full-suite) with the oldest and newest supported Python versions you have. If the change touches the [project page](site/README.md) or what it says, [build and test the page](DEVELOPMENT.md#test-the-project-page). [AGENTS.md](AGENTS.md) maps tasks to the relevant files.
4. Add a line under "Unreleased" in [CHANGELOG.md](CHANGELOG.md) if a user will notice the change.
5. Open the pull request against `main`. In the [template](.github/PULL_REQUEST_TEMPLATE.md), report what you ran, the results and any checks you could not run. For changes to automation, review the [GitHub configuration](docs/rules/github/keep-github-files-current.md) as a whole.

The [checks](.github/workflows/test.yml) run on Linux and macOS with Python 3.9 and 3.15. A separate job opens the project page in Chrome. A workflow of an outside contributor starts after the maintainer approves it. Pull requests are merged with a rebase, so every commit stays in the history. Keep each one complete and its message clear.

## Commits

Commits follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), and a check refuses other messages:

```text
type(scope): subject
```

- The type is `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore` or `revert`.
- The scope is optional, for example `purge`, `find` or `setup`.
- The subject is in English, in the imperative, and at most 91 characters long.
- A change that breaks existing journals or commands has `!` before the colon.

You can keep your address private with GitHub's [noreply email](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address).

## What fits

- The tool uses the Python standard library only. It has no server, no database file and no telemetry.
- Notes stay plain Markdown that a person can read and edit without the tool.
- A command never overwrites or deletes something in silence.
- Examples and tests use an invented journal. Never copy notes from a real one.
- The guides are written in plain English, for agents and for people.

## Versions

Releases follow [Semantic Versioning](https://semver.org/) and have a tag such as `v1.2.3`. People install a tag, not `main`.

| Part | When it changes |
| --- | --- |
| Major | A command or an option is removed or changes meaning, or existing notes need a migration |
| Minor | A new command, option or check that leaves existing journals valid |
| Patch | A fix, or a clearer text |

To publish a version, the maintainer:

1. opens a pull request that sets `VERSION` in `skills/journal/journal.py`, moves the "Unreleased" lines of `CHANGELOG.md` under the new version, and updates the version in `README.md` and `SETUP.md`. A test fails if the four differ. The same pull request [updates the project page](docs/rules/content/keep-project-page-current.md), and another test fails if it does not;
2. merges it after the checks pass, then creates the release `vX.Y.Z` on that commit of `main`. The merge also publishes the project page, whose command names the new tag, so the release follows at once;
3. [compares the online page](.agents/skills/publish-page/references/check-online.md#check-it-after-a-release) with the repository.

Agents follow the same steps with the [publish-release](.agents/skills/publish-release/SKILL.md) skill of this checkout.

A published release is immutable: its tag cannot be moved. A mistake is corrected with a new patch version.
