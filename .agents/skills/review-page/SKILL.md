---
name: review-page
description: Review an existing page or supplied visual prototype for usability, accessibility and consistency with its story. Use after a redesign or for a requested visual review. Skip CLI-only and prose-only reviews.
metadata:
  internal: "true"
---

# Review a supplied surface

1. Identify the exact artifact, intended task, supported sizes and available material. Read the [visual checks](../../../docs/rules/design/styling.md) and, for HTML, the [page rule](../../../docs/rules/design/write-web-pages.md). Separate observations on screenshots from behaviours that require interaction.
2. Give the [page reviewer](../../../.claude/agents/page-reviewer.md) the revision, purpose, story, screenshots and relevant files without your verdict. If independent review is unavailable, follow the same procedure and label the result as a self-review.
3. Use the [tool guide](../../../docs/guides/design/choose-design-tools.md) for any permitted interactive checks, including [what a screenshot does not show](../../../docs/guides/design/choose-design-tools.md#what-a-screenshot-does-not-show). Verify keyboard order, focus return, retry, narrow layouts and reduced motion where applicable. No live target means these checks remain open.
4. Reproduce each finding. Discard refuted claims and merge duplicates. For an authorized correction, repeat the failing interaction on the new revision. For review alone, leave files untouched.

Return findings by impact with the smallest reproduction, evidence and remaining uncertainty. Preserve the owner's supplied artifacts. Remove only captures and profiles made for this review.
