---
type: rule
status: stable
description: How to isolate parallel changes and retire only the worktree created for the task.
read_when: Starting parallel work, transferring changes or cleaning up a worktree
tags: [git, worktrees, cleanup]
---

# Keep parallel work inside the checkout

A branch in a clean checkout suffices for one change. When another task owns that folder, use a separate worktree under `.claude/worktrees/<name>`. This repository [ignores that directory](../../../.gitignore). Read-only reviewers can inspect the same revision. Do not change global client settings or relocate another person's worktree.

## Choose the base

From the main checkout, inspect `git status --short --branch` and `git worktree list`. Confirm the requested base and its remote revision. Leave existing modifications, stashes, hooks and branches intact. Use a new branch name and a directory that does not exist.

```sh
git worktree add -b docs/update-guide .claude/worktrees/update-guide origin/main
cd .claude/worktrees/update-guide
git status --short --branch
```

For an unpublished base, use its agreed commit instead. In the new folder follow [DEVELOPMENT.md](../../../DEVELOPMENT.md#lint-python). A separate checkout has its own ignored files. Avoid copying a home directory, client state, vault or virtual environment. Check where Git looks for hooks before relying on them.

## Hand off or remove

Record the branch, base, head, checks and open questions. Verify the remote head after a push. A branch pushed for review stays available until its disposition is known.

Before removal check `git status --short --ignored` inside the worktree. Look for drafts under `.design/` and other ignored material that Git may remove without warning. Clean only artifacts from this task. If anything belongs to another task, preserve the worktree.

From the main folder, after the work is saved and removal is appropriate, use `git worktree remove .claude/worktrees/update-guide`. Verify `git worktree list`. Remove a branch only after confirming its changes were integrated or the owner explicitly requested disposal. A rebase can change commit IDs. Compare the accepted changes before deleting anything. Never force cleanup of a worktree to solve a checkout conflict.

See [Git worktree operations](https://git-scm.com/docs/git-worktree) for recovery from a moved or missing checkout.
