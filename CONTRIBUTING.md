# Contributing

Issues and pull requests are welcome. The project has one maintainer, so an answer can take time.

## Report or propose

Open an issue with one of the [forms](https://github.com/MatteoVincenti/agent-journal/issues/new/choose): bug report, feature request or question. Report a vulnerability in private, as [SECURITY.md](SECURITY.md) says.

Open an issue before you write a large change or one that alters the shape of the notes. For a small fix, a pull request is enough.

## Change the code

1. Fork the repository and create a branch from `main`. Only the maintainer can write to `main`; every contribution arrives through a pull request.
2. Make the change and add a test. For a bug, check that the test fails before the fix.
3. Run the tests with the oldest and the newest Python that you have:

   ```bash
   python3 -m unittest discover -s tests
   ```

4. Add a line under "Unreleased" in [CHANGELOG.md](CHANGELOG.md) if a user will notice the change.
5. Open the pull request against `main` and fill in its template.

The checks run on Linux and macOS with Python 3.9 and 3.15. A workflow of an outside contributor starts after the maintainer approves it. Pull requests are merged with a rebase, so every commit stays in the history: keep each one complete and its message clear.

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

1. opens a pull request that sets `VERSION` in `skills/journal/journal.py`, moves the "Unreleased" lines of `CHANGELOG.md` under the new version, and updates the version in `README.md` and `SETUP.md`. A test fails if the four differ;
2. merges it after the checks pass, then creates the release `vX.Y.Z` on that commit of `main`.

A published release is immutable: its tag cannot be moved. A mistake is corrected with a new patch version.
