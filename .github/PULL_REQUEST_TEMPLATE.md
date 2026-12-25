## What changes and why

<!-- Name the problem first. Link its issue with "Fixes #123" if there is one. -->

## How it was checked

<!-- The commands you ran and what they printed. For a bug: the test that failed before the change. -->

## Checklist

- [ ] Each commit subject follows `type(scope): subject`
- [ ] `sh .githooks/pre-commit` passes on the staged files
- [ ] `python3 -m unittest discover -s tests` passes
- [ ] A change of behaviour has a test, and a line under "Unreleased" in `CHANGELOG.md`
- [ ] The guide, the skill and the help text still describe what the tool does
- [ ] If the project page or something it says changed, the page is built again and its [browser tests](https://github.com/MatteoVincenti/agent-journal/blob/main/DEVELOPMENT.md#test-the-project-page) pass
- [ ] No private notes, credentials or personal paths in the code, the tests or this text
- [ ] If existing notes must change, the description says so and explains the migration
