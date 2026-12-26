---
type: rule
status: stable
description: Markup, theme values, layout, images and motion for a page written in plain HTML and CSS.
read_when: Writing or changing HTML, CSS or browser code for a page
tags: [accessibility, design, html, css, website]
requires: [rules/design/styling.md]
related: [research/content/search-and-sharing.md, research/design/web-colour.md, research/design/web-motion.md, rules/development/test-web-pages.md]
applies_to: [site/public/**, site/source/**]
---

# Write a page that works without a framework

The [visual checks](styling.md) say how to judge a finished surface. This rule says how to write one. It applies when a task asks for a page and needs no site framework. A static page needs neither a build tool nor a component library. The [project page](../../../site/README.md) computes its drawings with a Python script and commits the result.

Look for a browser feature first with [modern-web-guidance](../../../.agents/skills/modern-web-guidance/SKILL.md). Its guides name the browsers that lack a feature and the fallback. Use a feature that some browsers lack only if the page still works without it.

## Markup

- Give each page a `lang`, a `title`, one `main` and one `h1`. Skip no heading level.
- Choose an element for its meaning: a list for a series, `figure` for a captioned image, `nav` for navigation. Name each `nav` when there are two. Use `div` and `span` only for layout.
- Write a destination as `a` and an action as `button`. Never write `href="#"`.
- Add ARIA only for what HTML cannot say. Keep the visual order equal to the order in the code.
- Put a link to the main content first when a header comes before it.
- Take the title, description and tags for shared links from the [search research](../../research/content/search-and-sharing.md#tags).

## Theme values

Keep colours, spacing and type sizes as custom properties in one style sheet. Give each surface colour a matching text colour. With `color-scheme: light dark` on `:root`, `light-dark()` follows the device:

```css
:root {
  color-scheme: light dark;
  --page: light-dark(#ffffff, #181a21);
  --text: light-dark(#1a1c22, #eceef1);
}
```

The values are an example. The [colour research](../../research/design/web-colour.md) explains dark surfaces and accents. Add a theme button only if the story asks for one. Save its value in `localStorage`, catch the error of a browser that refuses storage and read the value before the first paint.

Before you write a new part of the page, follow the [component rule](reuse-components.md).

## Layout and text

- Start from the narrow screen and add breakpoints. Use a container query for a part that appears in places of different width.
- Size text in `rem`. Fluid text needs a `rem` part inside `clamp()`, because `vw` alone ignores the text size of the reader.
- Use `min-height` instead of a fixed height around text, and `svh` or `dvh` instead of `vh`.
- A part that stays on the screen needs room. On a short screen or with large text, return to the normal flow.
- Make every target at least 24 by 24 pixels, and main actions 44 by 44 on a touch screen.
- Let a long command scroll inside its own block. The page itself never scrolls sideways.

## Images

The [file rule](images.md) covers size, metadata and approval. GitHub Pages does not resize or convert images, so on a page also:

- Use sRGB. Export the long side at twice the widest size on the page. Offer smaller files with `srcset` and `sizes`.
- Set `width` and `height` so that nothing moves while the image loads. Load images below the first screen with `loading="lazy"`, and never the main one.
- Use a `picture` with a `prefers-color-scheme` source when one image does not work in both themes. If the page has a theme button, that query ignores the button.
- Write in `alt` what the image adds. Use `alt=""` for decoration.
- Keep real people as they are. Never generate or reshape a person.

## Motion

Take the time and curve from the [motion research](../../research/design/web-motion.md). Prefer CSS and move only `transform`, `translate`, `scale`, `rotate` and `opacity`. Name the property in the transition and never write `all`.

Put movement inside `@media (prefers-reduced-motion: no-preference)`. Without it, keep changes of colour and opacity. Under the pointer, change colour and leave the text still. Write `:hover` and `:focus-visible` together, so that the keyboard shows the same information. Nothing may appear only that way, because a phone has no pointer.

Movement that starts by itself, lasts more than five seconds and stands beside text needs a visible button that stops it. The system setting does not replace the button. End a repeated movement after a few rounds. In a selector, `:is()` ignores `::before` and `::after`, so name them on their own in the rule that stops everything.

Nothing above the visible part may open or close by itself. It moves the section that a link is scrolling to.

## Focus and contrast

- Show `:focus-visible` on every control. For a custom ring keep `outline: 2px solid transparent`, because forced colours remove shadows and show the outline.
- In both themes text reaches 4.5:1, large text 3:1 and the edge of a control 3:1.
- Never show a state with colour alone. Underline a link inside a paragraph.

## Keep visitors on the site

Load fonts, scripts, styles and images from the page's own files. A font service or an analytics script sends the address of the visitor to another company, and Journal promises no telemetry. Check the licence of a font before publishing it, and put its text beside the file if the licence asks for that.

A `Content-Security-Policy` in a `meta` element makes the browser refuse any other request. Allow an inline script by its hash. Structured data needs no hash.

## Check

Run the [browser tests](../development/test-web-pages.md). Then look at the page in both themes, with reduced motion, with forced colours, with the keyboard, at widths from 240 pixels to 8K, with a mouse and with a finger, and with text at 200%. Repeat each view after a correction.
