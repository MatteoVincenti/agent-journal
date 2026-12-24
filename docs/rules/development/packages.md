---
type: rule
status: stable
read_when: Adding or updating a dependency, linter or CI action
---

# Keep dependencies at the point of use

The installed script must run with the Python standard library on every supported version. Test it with site packages disabled. A contributor tool belongs in the checkout. Start with an existing command or the standard library and identify what it fails to check.

For a new development package, record its purpose, supported interpreters, license and any data it sends or downloads. Pin the version in [requirements-dev.txt](../../../requirements-dev.txt). Use a virtual environment and run the [same checks as CI](../../../DEVELOPMENT.md#check-the-staged-files) before and after the change. Inspect new findings before applying automated fixes.

Keep third-party actions pinned to a full commit and record the release in a comment beside it. Review changes to permissions and execution of pull request code. Keep [Dependabot](../../../.github/dependabot.yml) aligned with the package sources.
