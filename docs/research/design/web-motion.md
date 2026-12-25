---
type: research
status: stable
description: Times and curves from Material 3 Expressive, what the browser animates cheaply and when a library is justified.
read_when: Choosing the time, the curve or a library for an animation
tags: [design, motion, performance, website]
related: [rules/development/packages.md]
verified: 2026-12-25
stale_after: 2027-06-25
---

# Time the movement of a page

Choose a movement by what moves and how large it is. [Material 3 Expressive](https://m3.material.io/styles/motion/overview/how-it-works) offers a tested set of springs with a curve and a time for the web. Movement of position, size and rotation is *spatial* and may pass its final value a little. Changes of colour and opacity are *effects* and never do.

| What changes | Position, size, rotation | Colour, opacity |
| --- | --- | --- |
| A small part, such as a button | `cubic-bezier(0.42, 1.67, 0.21, 0.90)`, 350 ms | `cubic-bezier(0.31, 0.94, 0.34, 1.00)`, 150 ms |
| A part of the screen, such as a card or a menu | `cubic-bezier(0.38, 1.21, 0.22, 1.00)`, 500 ms | `cubic-bezier(0.34, 0.80, 0.34, 1.00)`, 200 ms |
| The whole screen | `cubic-bezier(0.39, 1.29, 0.35, 0.98)`, 650 ms | `cubic-bezier(0.34, 0.88, 0.34, 1.00)`, 300 ms |

The curves were read on the [specification page](https://m3.material.io/styles/motion/overview/specs) on 23 December 2026. The springs behind them were compared with the [Android source](https://github.com/androidx/androidx/blob/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/ExpressiveMotionTokens.kt) on 25 December 2026. The bounce is a style and not a requirement. A quieter design can use the effects curves for everything.

- Give the same action the same movement everywhere.
- Let an element leave faster than it enters.
- The curves suit a movement that nobody interrupts. One that follows a finger needs a spring computed by a script.

## What stays smooth

The browser can run `transform`, `translate`, `scale`, `rotate` and `opacity` [apart from the scripts of the page](https://web.dev/articles/animations-and-performance). A change of `width`, `top` or `box-shadow` draws or arranges the page again at every step.

Do not animate a large `backdrop-filter` over something that moves. Look at large blurs and gradients on a real screen before accepting them, because a recording can hide a flicker.

## Before a library

| Effect | Already in the browser |
| --- | --- |
| Entry and change of state | `transition` with `@starting-style` |
| Movement tied to scrolling | [`animation-timeline`](https://developer.mozilla.org/en-US/docs/Web/CSS/animation-timeline). Chrome 115, Safari 26 and Firefox 159 have it. Older browsers need a page that works without it |
| Movement between two states or pages | View transitions |
| One section at a time | `scroll-snap-type` |

A single static page has not yet shown a need for more. If a story does, apply the [package rule](../../rules/development/packages.md) and start from these facts, read on npm on 25 December 2026:

| Package | Version | Licence | Consider it for |
| --- | --- | --- | --- |
| [motion](https://www.npmjs.com/package/motion) | 15.0.3 | MIT | Gestures and lists that reorder themselves |
| [gsap](https://www.npmjs.com/package/gsap) | 3.15.1 | [Its own, free of charge](https://gsap.com/community/standard-license/) | A long sequence tied to scrolling |
| [three](https://www.npmjs.com/package/three) | 0.188.0 | MIT | A 3D object that the visitor turns. A picture or a video is lighter |

Avoid a library that replaces scrolling. It takes over a movement that the reader and the system already control.
