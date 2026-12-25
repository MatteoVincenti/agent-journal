---
name: build-page
description: Plan or build an explicitly requested visual prototype or page for Agent Journal. Use for a new view or a change to an interaction. Skip installation, Python commands, Markdown-only changes and review-only requests.
metadata:
  internal: "true"
---

# Build a requested surface

1. Identify the requested outcome, audience, destination and permitted changes. For planning only, describe the flow and stop. Read the [story rule](../../../docs/rules/design/start-from-a-user-story.md) before a new interaction.
2. Check the [design kit](../../../design-kit/README.md) for a relevant approved source. No source means no established visual direction. Use [the design tools guide](../../../docs/guides/design/choose-design-tools.md). Keep a new concept in `.design/` and use invented data.
3. For an approved implementation, follow the target's architecture and existing commands. Check [content](../../../docs/rules/content/editorial-direction.md) and [interaction](../../../docs/rules/design/styling.md). Preserve a readable fallback. For HTML, CSS or browser code follow the [page rule](../../../docs/rules/design/write-web-pages.md) and search [modern-web-guidance](../modern-web-guidance/SKILL.md) first. For the project page read the [publishing guide](../../../docs/guides/publish-project-page.md). Do not infer a site stack from an available skill.
4. Verify the smallest usable version at the target sizes. Test the failure and recovery paths in the story, using the [browser test rule](../../../docs/rules/development/test-web-pages.md) for a page. If the target is missing, preserve the draft and report what could not be verified. Route an independent check through [review-page](../review-page/SKILL.md).

Return the revision, states shown, evidence, missing checks and any decisions still needed. A request to prototype does not publish an artifact.
