# Update one source at a time

## What goes together

| Source | What to update together |
| --- | --- |
| `nextlevelbuilder/ui-ux-pro-max-skill` | `brand`, `design`, `design-system` and `ui-ux-pro-max`, from one release. Reapply the [adaptations](../../../../vendor/README.md#local-adaptations) |
| `pbakaus/impeccable` | Both client procedures, the five specialist roles of each client, the shared launcher and the version in both entry points |
| `GoogleChrome/modern-web-guidance` | The guides and the version in the entry point |
| `microsoft/playwright` | Both skills and `@playwright/test`, in one pull request and from the same release. The package is in [site/package.json](../../../../site/package.json) |

[sources.json](../../../../vendor/skills/sources.json) is the lock file of the optional skills. It has the role of a `skills-lock.json`. Do not add that file beside it: in a test on 25 December 2026, `npx skills update` replaced an edited entry point with the public one as soon as the recorded hash no longer matched.

## Read the change

1. Read the local entry point and client bindings. For a third-party skill, find the source, commit or release and local digest in [sources.json](../../../../vendor/skills/sources.json). Confirm that the release and its licence cover the files being considered. A digest only identifies the local content.
2. Compare the current snapshot with its upstream revision before comparing revisions. This separates local packaging from upstream changes. Read changes to executable files, references, roles, data, network endpoints, installation scripts and external providers. Check whether a tool has become unmaintained or moved.
3. State what problem the update solves, the expected benefit and the new capabilities or costs. Preserve a working pin if the source cannot be verified. Never substitute another package merely because its name matches. Avoid bulk updates that replace contributor procedures.

## Apply it

Keep the original procedure in `UPSTREAM.md` outside installer discovery. Copy only reviewed, tracked inputs. Preserve modes and attribution, update the [licence inventory](../../../../vendor/README.md), and check sibling modules that share the same source. Keep per-client instructions separate where they differ. Compare common files byte for byte before sharing them.

Review changes to the internal wrapper and its evaluations separately. Keep the `internal` marker and avoid carrying over permission grants. The user of a CLI tool should not inherit an edit hook, a browser session or an environment change. Check for automatic credential lookups before running even a help command. Reapply the [documented adaptations](../../../../vendor/README.md#local-adaptations), remove test output and repair links to renamed files before recording a new digest.

Recompute a snapshot's digest only after reviewing the diff. The algorithm is in [the repository test](../../../../tests/test_repository.py). In sorted relative path order, feed each UTF-8 path, a zero byte and the binary SHA-256 digest of its file to a SHA-256 accumulator. Check the inventory, command permissions and aliases from a fresh checkout. For a removal, search for incoming references, names in client profiles, hooks and commands. Retain shared dependencies and licence notices until the final consumer is gone.
