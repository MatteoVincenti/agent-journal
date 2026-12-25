---
type: rule
status: stable
description: Which repository policy, template or check must move with a GitHub change.
read_when: Editing GitHub files, checks, labels, permissions or dependencies
tags: [github, review, dependencies]
applies_to: [.github/**]
related: [rules/development/packages.md, rules/skills/keep-skills-updated.md]
---

# Keep GitHub files consistent with the checkout

Check the matching files in the same change. A working template in a branch does not establish how the default branch behaves.

| Trigger | Check |
| --- | --- |
| A new development dependency or package source | Review [requirements](../../../requirements-dev.txt), the [page tests](../../../site/package.json) and [Dependabot](../../../.github/dependabot.yml). The installed script stays independent. A snapshot of a skill has its own source review. |
| A workflow, action or supported Python version changes | Follow [the security policy](../../../SECURITY.md). Review event, permissions, action owner, full revision, release comment, runner, job names, both supported Python endpoints and failure propagation in [Tests](../../../.github/workflows/test.yml). |
| A local or CI check is added, removed or renamed | Update [development commands](../../../DEVELOPMENT.md), [contribution instructions](../../../CONTRIBUTING.md) and [the pull request template](../../../.github/PULL_REQUEST_TEMPLATE.md). Say what still requires a person. |
| A label or support route changes | Check the [issue forms](../../../.github/ISSUE_TEMPLATE/) and their setup link against existing labels and the published path. Reproduce failures with invented data. |
| A sensitive path, ownership or release policy changes | Inspect [CODEOWNERS](../../../.github/CODEOWNERS), security reporting, version consistency tests and the release checklist. Check the effective repository settings separately where authorized. |

Inspect the current action, pip and npm schedules, grouping, cooldown and open limits before changing them. For a proposed exclusion, identify the compatibility bound, its evidence, the next review and how to remove the exclusion. Do not silence a security update to keep routine updates grouped.

Use a draft or local preview to inspect template wording. After an authorized merge, verify the checks on the actual revision and the next dependency run where accessible. Record unverified settings or pending jobs. Reviewing a form does not authorize filing it.
