---
type: rule
status: stable
description: How to verify skill sources and client bindings without overwriting local procedures.
read_when: Adding, updating or retiring project skills and agent profiles
tags: [skills, maintenance, clients]
requires: [rules/skills/write-skills-agents-and-hooks.md]
related: [rules/development/packages.md]
applies_to: [vendor/**]
---

# Check the source before updating a skill

Separate the [public distribution](../../../skills/journal/), contributor entry points and [third-party material](../../../vendor/README.md). Their owners, update procedures and effects differ. The installer used by a Journal owner must continue to offer only `journal` by default.

## Compare the versions

[sources.json](../../../vendor/skills/sources.json) is the lock file of the optional skills. It has the role of a `skills-lock.json`. Do not add that file beside it: in a test on 25 December 2026, `npx skills update` replaced an edited entry point with the public one as soon as the recorded hash no longer matched.

Before a visual task, compare each pin with the latest stable release. The command needs `gh` and changes nothing:

```sh
python3 -c '
import json
pins = json.load(open("vendor/skills/sources.json")).values()
def pinned(p):
    return p["commit"] if p.get("ref") == "main" else p.get("ref") or "skill-v" + p["version"]
print(*sorted({p["source"] + " " + pinned(p) for p in pins}), sep="\n")
' | while read -r source pinned; do
  prefix=${pinned%%[0-9]*}
  if [ ${#pinned} -eq 40 ]; then
    latest=$(gh api "repos/$source/commits/HEAD" --jq .sha)
  else
    latest=$(gh api "repos/$source/releases" --jq "[.[] | select(.prerelease or .draft | not) | .tag_name | select(startswith(\"$prefix\"))][0]")
  fi
  echo "$source: pinned $pinned, latest $latest, $(gh api "repos/$source" --jq '"archived \(.archived), last push \(.pushed_at[:10])"')"
done
```

If a pin is behind, tell the owner what changes and what it risks. Update only after a yes, because a skill gives instructions to agents. If a source is archived or has had no push for a year, propose a replacement or its removal. If a request fails or `latest` is empty or `null`, report that source as unchecked.

| Source | What to update together |
| --- | --- |
| `nextlevelbuilder/ui-ux-pro-max-skill` | All seven skills, from one release. Reapply the [adaptations](../../../vendor/README.md#local-adaptations) |
| `arjun988/blender-skills` | All four skills. The source has no releases, so compare its latest commit. Reapply the [adaptations](../../../vendor/README.md#local-adaptations) |
| `pbakaus/impeccable` | Both client procedures, the shared launcher and the version in both entry points |
| `GoogleChrome/modern-web-guidance` | The guides and the version in the entry point |
| `microsoft/playwright` | Both skills and `@playwright/test`, in one pull request and from the same release. The package is in [site/package.json](../../../site/package.json) |

## Identify the intended change

1. Read the local entry point and client bindings. For a third-party skill, find the source, commit or release and local digest in [sources.json](../../../vendor/skills/sources.json). Confirm that the release and its licence cover the files being considered. A digest only identifies the local content.
2. Compare the current snapshot with its upstream revision before comparing revisions. This separates local packaging from upstream changes. Read changes to executable files, references, roles, data, network endpoints, installation scripts and external providers. Check whether a tool has become unmaintained or moved.
3. State what problem the update solves, the expected benefit and the new capabilities or costs. Preserve a working pin if the source cannot be verified. Never substitute another package merely because its name matches. Avoid bulk updates that replace contributor procedures.

## Update one source at a time

Keep the original procedure in `UPSTREAM.md` outside installer discovery. Copy only reviewed, tracked inputs. Preserve modes and attribution, update the [licence inventory](../../../vendor/README.md), and check sibling modules that share the same source. Keep per-client instructions separate where they differ. Compare common files byte for byte before sharing them.

Review changes to the internal wrapper and its evaluations separately. Keep the `internal` marker and avoid carrying over permission grants. The user of a CLI tool should not inherit an edit hook, a browser session or an environment change. Check for automatic credential lookups before running even a help command. Reapply the [documented adaptations](../../../vendor/README.md#local-adaptations), remove test output and repair links to renamed files before recording a new digest.

Recompute a snapshot's digest only after reviewing the diff. The algorithm is in [the repository test](../../../tests/test_repository.py). In sorted relative path order, feed each UTF-8 path, a zero byte and the binary SHA-256 digest of its file to a SHA-256 accumulator. Check the inventory, command permissions and aliases from a fresh checkout. For a removal, search for incoming references, names in client profiles, hooks and commands. Retain shared dependencies and licence notices until the final consumer is gone.

## Check the result

Run the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files) and [installer discovery](../../../DEVELOPMENT.md#check-the-installer-or-a-live-client). Test a matching request, a nearby unrelated request and a restricted one from the evaluation cases. Inspect one local capability in isolation where possible. Record which client and version actually ran. A file inventory, a working helper and a live agent test answer different questions.

If a check fails, keep the previous reviewed snapshot available. Correct the conflicting local change before updating another source. Never rerun an installer over a personal setup to fix a contributor test.
