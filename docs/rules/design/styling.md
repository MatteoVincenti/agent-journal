---
type: rule
status: stable
description: Observable checks for visual artifacts and optional interface prototypes.
read_when: Reviewing readability, responsive layout, focus, motion or visual meaning
tags: [accessibility, design, review]
related: [guides/design/choose-design-tools.md]
---

# Review how the artifact works at its destination

Choose the checks that apply to the requested artifact. Record the revision, dimensions, environment and evidence. A public README, a social preview, a slide and an interactive prototype have different failure modes.

| Concern | Check | Evidence to keep for the review |
| --- | --- | --- |
| Content and order | Read headings and actions in document order. Give non-decorative images text alternatives. Keep essential instructions and links available without decorative scripts or images. | The text-only fallback and one target-size rendering. |
| Layout | Check narrow and wide sizes, long names, translated copy and enlarged text. Keep code readable without creating horizontal page scroll. | A failing and a corrected case at the same width. |
| Colour | Inspect foregrounds, focus indicators, disabled controls and selection in each supported theme. Pair colour with a label or shape. | The actual colour pairs and, where needed, a measured contrast result. |
| Keyboard | Reach every control, activate it, escape overlays and return focus. Make focus visible and keep it outside clipped regions. | Order of actions and observed focus before and after the change. |
| State | Try empty, loading, cancelled, failed and successful states. Retry a failure and reopen the view. Check what survives, including sensitive data. | Steps, result and a synthetic counterexample. |
| Motion | Respect reduced motion and provide a still state. Information and actions must remain reachable with animation disabled. | Both paths observed independently. |

Use the [tool guide](../../guides/design/choose-design-tools.md) to choose a review method. For a live component, isolate the state before testing its integration. Use the target's existing component preview if one exists. A screenshot cannot prove keyboard operation, motion or recovery. Report missing evidence instead of inferring a pass.

To write the markup and styles of a page, follow the [page rule](write-web-pages.md). For accessibility decisions, identify the relevant criterion in [WCAG 2.2](https://www.w3.org/TR/WCAG22/). A checklist alone cannot establish conformance.
