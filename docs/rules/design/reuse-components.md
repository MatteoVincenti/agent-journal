---
type: rule
status: draft
description: One set of parts for a page, with the same names, states and values in the code and in the design file.
read_when: Adding, changing or removing a part of a page, or drawing a screen for one
tags: [components, design, website]
requires: [rules/design/keep-approved-designs.md]
related: [guides/design/draw-page-assets.md, rules/design/write-web-pages.md]
---

# Reuse the parts of a page

A button, a command with its copy control or a row of the folder appears in several places. If each place has its own version, a correction reaches only one of them. Keep each part once in the code and once in the design file, and use it everywhere.

The design file is still a draft on the maintainer's computer and is not in this repository. Until the owner approves it, only the parts of this rule about the code can be checked here.

## Choose a part

Take the first line that solves the case:

1. Use a part that exists, as it is.
2. Add a state or a variant to it.
3. Combine existing parts.
4. Add a new part. It needs a place on a page that uses it now.

Before a new part, search the class names in [the style sheet](../../../site/public/style.css) and the components of the design file. Do not keep a part for a use that may come later.

## Keep the two sides equal

- A part has the same name, the same properties and the same states on both sides. The states of the code are the variants of the design file: at rest, under the pointer, chosen, done, refused.
- Colours, distances and text sizes are custom properties of the style sheet. A script reads them from the built page and writes the variables of the design file. Do not type a value a second time.
- A drawing of the page enters the design file from the page itself, so that both show the same lines.
- The code decides what a part does. The design file records how it looks in each state, with the path of its code.

## Change or remove a part

Change every place that uses the part in the same pull request, and build the design file again. Look at each state in the browser and in the exported picture. A part that no page uses leaves the code and the design file together.

The [approval rule](keep-approved-designs.md) applies to the design file as to any other design: a draft stays in `.design/`, and only the owner approves an exact picture. A contributor without the drawing program changes the code, says that the design file is still to build and leaves the rest to the maintainer.

## Check

The change is complete when the [page tests](../../../DEVELOPMENT.md#test-the-project-page) pass at every width, each state has a variant in the design file and the program's own check for contrast finds nothing. A value that is in the style sheet and missing from the design file, or the opposite, is a defect.
