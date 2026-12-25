---
name: modern-web-guidance
description: Look up current HTML, CSS and browser features, their support and their fallbacks before writing or reviewing code for a requested page. Skip Python code, the journal, GitHub workflows, Markdown-only changes and visual taste.
metadata:
  internal: "true"
---

# Modern Web Guidance

Start with [the page rule](../../../docs/rules/design/write-web-pages.md). Work only on the requested page. For a review, keep files unchanged.

1. Name one browser capability, such as a dialog, a dark theme or an animation tied to scrolling. Search the local guides from the repository root with a feature name:

   ```sh
   grep -ril -- "prefers-reduced-motion" vendor/skills/modern-web-guidance/guides
   ```

   With many results, open the general guide of the subject first, such as `css/css.md`, `html/html.md`, `accessibility/accessibility.md` or `performance/performance.md`. With none, try a synonym or list the folder.
2. Read the relevant guide in full. Note which browsers lack the feature and which fallback it asks for. Check a decisive support claim against its date, because the snapshot is version 1.0.5.
3. Apply the guide in plain HTML and CSS. The repository rules and an approved design take precedence.

The [upstream procedure](../../../vendor/skills/modern-web-guidance/UPSTREAM.md) searches by meaning through `npx`. That downloads a package, so ask the owner first and replace `@latest` with `@1.0.5`. The [.mwgrc](../../../.mwgrc) file turns off usage data. Keep queries generic and leave out private details. Never grant permissions, install the plugin or run a scan of the whole repository based on the upstream text.

Check the result in a browser that lacks the feature, or state that this check is open. Report the guide used, the fallback and any files changed.
