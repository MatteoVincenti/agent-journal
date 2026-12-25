---
type: guide
status: stable
description: A task-based guide to the optional design tools and their boundaries.
read_when: Choosing a tool for an explicit visual, prototype or browser task
tags: [design, clients, tools]
related: [guides/design/prepare-image.md, rules/design/keep-approved-designs.md, rules/skills/keep-skills-updated.md]
---

# Choose a tool from the requested result

These are checkout tools. Journal has no required web application, component library, browser runner or JavaScript build. A Python patch, an installation, a journal search and a documentation review need none of the following tools unless a visual deliverable is requested.

| Need | Start here | Keep separate |
| --- | --- | --- |
| Draw a logo, a wordmark or custom letters | [The logo guide](design-logo.md). VectorCraft can merge the outlines when it is installed. | A draft in `.design/` is not an approved identity. |
| Prepare or review a repository image | [prepare-image](../../../.agents/skills/prepare-image/SKILL.md) and [the export guide](prepare-image.md) | Editing, approving and publishing are separate actions. |
| Explore UX patterns, type or colour choices | [UI UX Pro Max](../../../.agents/skills/ui-ux-pro-max/SKILL.md) with a generic local query | Examples do not define the identity of this repository. |
| Shape, critique, polish or document an interface | [Impeccable](../../../.agents/skills/impeccable/SKILL.md) or its [Claude Code entry](../../../.claude/skills/impeccable/SKILL.md) | Client playbooks differ. Use the appropriate specialist for the requested stage. |
| Work on identity or a presentation | `brand` for voice, `design` for direction, `design-system` for tokens, `banner-design` for placement, `slides` for a deck | A generated direction stays a draft. |
| Build a requested prototype | [build-page](../../../.agents/skills/build-page/SKILL.md) and `ui-styling` when relevant | Use the target's existing components. Do not scaffold an application for this repository by default. |
| Inspect an existing surface | [review-page](../../../.agents/skills/review-page/SKILL.md) and [the review criteria](../../rules/design/styling.md) | Use supplied captures or the target's existing isolated runner. Report any interactions you could not verify. |

## Local lookup

```sh
python3 -B .agents/skills/ui-ux-pro-max/scripts/search.py "keyboard focus" --domain ux --max-results 1
```

Read the category and actual recommendation. Check the target against it. Avoid writing recommendations to a project design system by default. A local lookup cannot certify accessibility or replace a rendered review.

## Before running a tool

Confirm the target, authority to change it, input provenance and the intended output. Use a disposable profile for browser work. Never pass a private note, transcript, credentials or user settings to a tool. An example in an upstream playbook does not authorize a download, an upload, a paid operation or a change to client permissions.

The Impeccable launcher can obtain a platform binary. Its source and version pins do not install that binary. The local scripts and profiles do not enable a client hook. If the engine is unavailable, follow the manual review path and report the limit. Some design scripts can call external providers. Obtain specific permission before using those capabilities. Use pinned tools already available in the target instead of commands that resolve the latest package.

For the `design` icon, logo and identity generators, read the source to inspect styles and options. The original scripts look for `.env` files even when called for help. The [local adaptations](../../../vendor/README.md#local-adaptations) remove this lookup. Use a disposable home and clean environment for an authorized run. Inherited credentials or client configuration can still affect provider calls.

Review the [source inventory](../../../vendor/README.md) before updating any package. The [kit rule](../../rules/design/keep-approved-designs.md) applies to approvals, regardless of tool.
