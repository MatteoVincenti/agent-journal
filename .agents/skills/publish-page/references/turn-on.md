# Put a page online for the first time

The page has been online since 25 December 2026, when its first deployment passed the [checks](check-online.md). Read this for another repository, or to turn the page on again.

## Get four decisions first

The owner decides each one separately. For the project page, on 25 December 2026:

| Decision | State |
| --- | --- |
| The [story](../../../../docs/stories/understand-and-install-from-the-page.md): who opens the page and what that person can do there | Draft, waits for the owner |
| The [design](../../../../docs/rules/design/keep-approved-designs.md), described in [DESIGN.md](../../../../DESIGN.md) | [Approved](../../../../site/README.md#approval), and renewed on 27 December 2026 |
| The [test package](../../../../docs/rules/development/test-web-pages.md#keep-the-tools-in-one-folder), which adds Node.js to one folder | Approved |
| The publication | Approved. The critique had ended at 31 out of 40, and the owner chose to publish the page as it was |

## Turn it on

This is needed once for each repository. The steps change the public repository. Ask the owner before each one.

1. In **Settings > Pages**, choose **GitHub Actions** as the source.
2. In **Settings > Environments > github-pages**, allow deployments only from `main`. Create the environment if it is missing.
3. Merge the approved pull request. The workflow starts by itself.
4. Add the address to the repository description and to the README after the [checks](check-online.md) pass.
