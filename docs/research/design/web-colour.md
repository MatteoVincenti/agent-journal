---
type: research
status: stable
description: Evidence and contrast values for an accent colour and for a light and a dark theme.
read_when: Choosing an accent colour or the surfaces of a light and a dark theme
tags: [accessibility, colour, design, website]
verified: 2026-12-24
stale_after: 2027-06-24
---

# Choose colours that can be read

The project page uses the palette in [DESIGN.md](../../../DESIGN.md), which has a light theme only. This page collects what to know before changing it or choosing another. The sources were read on 23 and 24 December 2026.

## The accent

A light, vivid colour works as the background of a button and fails as text on white. A deep one does the opposite. Decide where the accent has to be read, then measure. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) asks for 4.5:1 for text and 3:1 for large text, icons and the edge of a control.

| Finding | Source | Use |
| --- | --- | --- |
| Green, blue and the colours between them are linked to positive emotions and calm | [Review of 132 articles, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12325498/) | A sound range to start from |
| People in 30 nations link colours to similar emotions | [4,598 participants, 2020](https://eprints.whiterose.ac.uk/id/eprint/169496/) | The link is similar, not equal: language and distance between countries also change it |
| The same site looked most trustworthy in blue and least in black, with a small effect | [More than 200 participants, 2011](https://research.utwente.nl/en/publications/eaecc6c1-649a-4c9c-aaae-c148dfe4e245), abstract only | Expect little trust from colour alone |

A link between a colour and an emotion does not prove an effect on behaviour. Use one accent for actions, links and focus. Give it no second meaning, such as success. Check it beside the error colour with simulated colour blindness.

## The dark theme

Prefer a dark grey to black. A shadow cannot be seen on black, so a lighter surface has to show what stands above the page. [Google](https://design.google/library/material-design-dark-theme) builds its dark theme in this way. [Apple](https://developer.apple.com/design/human-interface-guidelines/dark-mode) also uses lighter raised surfaces. No controlled study was found that compares black with dark grey.

| Example role | Value | Contrast on the page |
| --- | --- | --- |
| Page | `#181a21` | |
| Card | `#21242c` | |
| Text | `#eceef1` | 14.9:1 |
| Secondary text | `#abafbb` | 7.9:1 |

Most people [read better in a light theme](https://www.nngroup.com/articles/dark-mode/), and a dark one is a preference. Follow the device. Give an image a dark version if the light one glares, because a filter also dulls its colours.

## Before a new colour is approved

Judge a colour on the page beside the content it lives with. Measure every pair of text and surface in both themes, including text over a gradient at its worst point.
