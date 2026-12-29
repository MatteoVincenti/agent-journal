---
name: build-page
description: Plan, prototype or build a page, a screen or an interaction for Agent Journal, from a brief to a version that works at every width, with the keyboard and without scripts. Use for a new view, a new part of the project page or a change to how one behaves. Skip corrections of text on the published page, Python commands, setup and requests that only ask for an opinion.
metadata:
  internal: "true"
---

# Build a page

| Request | Do |
| --- | --- |
| A plan | Step 1, then describe the flow and stop. Create no files |
| A prototype or a proposal | Steps 1 to 4, in `.design/` only |
| A change that the owner approved | All the steps |

1. **Write [the brief](assets/brief.md).** A new interaction needs a [story](../../../docs/rules/design/start-from-a-user-story.md) first. Look for an approved source in the [design kit](../../../design-kit/README.md) and in [DESIGN.md](../../../DESIGN.md). If there is none, no direction is approved.
2. **Choose the tools** with [the guide](../../../docs/guides/design/choose-design-tools.md). Reuse a [part that exists](../../../docs/rules/design/reuse-components.md) before you draw one. Studies on [colour](../../../docs/research/design/web-colour.md) and [motion](../../../docs/research/design/web-motion.md) hold the evidence.
3. **Build the smallest version that works.** Follow the [page rule](../../../docs/rules/design/write-web-pages.md), and search [modern-web-guidance](../modern-web-guidance/SKILL.md) before you write HTML, CSS or browser code. Write the words with the [editorial rules](../../../docs/rules/content/editorial-direction.md). Use invented data.
4. **Use it as the visitor.** Go through each state of the brief, at 240 pixels and wider, with the keyboard, in both themes and with reduced motion. Then ask for [review-page](../review-page/SKILL.md). Correct and repeat until no finding stops the task. Show the owner the running version or captures.
5. **Bring an approved version into place.** For the project page add the [browser tests](../../../docs/rules/development/test-web-pages.md) of the story and follow [publish-page](../publish-page/SKILL.md). Approved images go through [prepare-image](../prepare-image/SKILL.md).

## Easy to miss

- A prototype publishes nothing and changes no approved design.
- An installed design skill does not choose a framework. Keep the structure of the page that you change.
- An essential instruction must work without scripts and without images.
- Approval covers the version that the owner saw.

Report the revision, the states you tried, what you did not check and the decisions that wait for the owner.
