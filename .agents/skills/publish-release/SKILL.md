---
name: publish-release
description: Prepare, merge and publish a version of Agent Journal together with its project page, then check the page online. Use when the owner asks for a release, a new version or a tag, or when the page shows an old version. Skip ordinary pull requests, dependency updates and the update of someone's own journal.
metadata:
  internal: "true"
---

# Publish a release with its page

A visitor installs what the project page says, so the tag, the release and the page change together. The owner decides each version. A yes to one release does not cover the next one.

1. Read the [version steps](../../../CONTRIBUTING.md#versions) and the [page rule](../../../docs/rules/content/keep-project-page-current.md). Choose the number from the “Unreleased” lines of the changelog. Stop and ask if there are none, or if a draft decision says that one of the changes must wait.
2. In a [worktree](../../../docs/rules/git/keep-worktrees-inside.md), set the version in the files that those steps name. Then take each changelog line to [Find the part to review](../../../docs/rules/content/keep-project-page-current.md#find-the-part-to-review) and correct the text of the page. The script updates only the version, the date and the commands. It cannot notice a new feature, a limit that is gone or a new network request.
3. Build the page and check it. If more than the marked facts changed, also run the [browser tests](../../../DEVELOPMENT.md#test-the-project-page). Say in the pull request what changed on the page, or that only the marked facts did.
4. Merge after the owner's yes, when every check has passed on the commit that you merge. Read the `Page` job too, because `main` does not require it.
5. Create the release on the merged commit at once. The merge has already sent the page online, and its command names the new tag. A published release cannot be changed, so read its notes again first.
6. When the Pages workflow ends, [compare the online page](../publish-page/references/check-online.md#check-it-after-a-release) with the repository. An old version after 20 minutes needs the log of the workflow.

## Easy to miss

- [Release 1.11.1](https://github.com/MatteoVincenti/agent-journal/releases/tag/v1.11.1) and its [changelog entry](../../../CHANGELOG.md) show the form of the notes.
- “Recent changes” in the footer is written by hand. Its number stays at the old release until you change it.
- A change that a draft decision covers waits for the owner, even if its code is merged.

Do not separate the page from the release to save time. If the page cannot be corrected now, the release waits.

Report the version, the link of the release, the result of the online check and what you did not check. Remove the worktree and the branch. The update of the owner's own journal is a separate task with its own yes.
