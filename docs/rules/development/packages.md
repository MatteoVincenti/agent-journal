---
type: rule
status: stable
description: How to assess a dependency and isolate development tools from journal users.
tags: [dependencies, python, maintenance]
applies_to: [requirements-dev.txt, ruff.toml, .github/dependabot.yml]
read_when: Adding or updating a dependency, linter or CI action
---

# Keep dependencies at the point of use

The installed script must run with the Python standard library on every supported version. Test it with site packages disabled. A contributor tool belongs in the checkout. Start with an existing command or the standard library and identify what it fails to check.

## Evaluate a candidate

Search the current scripts, requirements and client tools for a maintained capability first. Compare candidates on the same failing case. Identify the canonical distribution, licence, release history, supported platforms, transitive packages, native build steps and any data sent or downloaded. Check how a maintainer could remove or replace it. A package that only hides one short standard-library call adds maintenance without removing a decision.

## Keep installation scoped

- Pin a Python development package in [requirements-dev.txt](../../../requirements-dev.txt). Use a virtual environment and run the [same checks as CI](../../../DEVELOPMENT.md#check-the-staged-files) before and after the change. Inspect new findings before applying automated fixes.
- For a [contributor skill](../../../.agents/skills/update-skills/SKILL.md), check the source, accompanying scripts and licences separately. A packaged example with its own dependency file is not a request to install it.
- Test the JavaScript installer in an isolated home. Record the Node and CLI versions, selected skill, source revision and results on the second run. Keep these tools out of the vault. An optional tool requiring Node does not justify a repository-wide frontend toolchain. An approved page keeps its test packages [in its own folder](test-web-pages.md#keep-the-tools-in-one-folder).

Keep third-party actions pinned to a full commit and record the release in a comment beside it. Review changes to permissions and execution of pull request code. Keep [Dependabot](../../../.github/dependabot.yml) aligned with the package sources.
