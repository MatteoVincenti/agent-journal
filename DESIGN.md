---
name: Agent journal
description: A technical drawing of a small plant that turns what coding agents learn into rules a person approves.
colors:
  ground: "#fcfcfc"
  ink: "#17181c"
  text: "#3b3e46"
  quiet: "#5c606a"
  edge: "#d9dbe0"
  dash: "#858993"
  night: "#1d1f24"
  ink-hover: "#3a3d46"
  approval-yellow: "#ffc814"
  approval-yellow-hover: "#ffd64a"
  approval-amber: "#f4b400"
  approval-ochre: "#dc9f00"
  face-top: "#ffffff"
  face-left: "#eff0f3"
  face-right: "#d6d9df"
  face-dark: "#2b2d33"
  line-outline: "#454952"
  line-detail: "#a5a9b1"
  line-dashed: "#8c9099"
typography:
  display:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "clamp(min(2.5rem, 15vw), min(3.4vw + 1.2rem, 5svh + 1.4rem), 4.75rem)"
    fontWeight: 400
    lineHeight: 1.1
    letterSpacing: "-0.024em"
  headline:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "clamp(min(1.875rem, 14.5vw), 3vw, 2.75rem)"
    fontWeight: 400
    lineHeight: 1.16
    letterSpacing: "-0.018em"
  title-step:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "clamp(min(1.625rem, 13vw), 2.4vw, 2.125rem)"
    fontWeight: 400
    lineHeight: 1.16
    letterSpacing: "-0.018em"
  title-pair:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "-0.004em"
  title-column:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "1.3125rem"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "-0.006em"
  title:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 500
    lineHeight: 1.3
    letterSpacing: "-0.004em"
  lead:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "clamp(1.25rem, min(1.75vw, 2.35svh), 1.5rem)"
    fontWeight: 400
    lineHeight: 1.55
  body-step:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "1.1875rem"
    fontWeight: 400
    lineHeight: 1.55
  body:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.55
  small:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Host Grotesk, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.3
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.65
rounded:
  none: "0px"
  mark: "50%"
spacing:
  s1: "8px"
  s2: "16px"
  s3: "24px"
  s4: "40px"
  s5: "64px"
  s7: "104px"
components:
  button-solid:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.face-top}"
    rounded: "{rounded.none}"
    padding: "13px 16px 13px 20px"
  button-solid-hover:
    backgroundColor: "{colors.ink-hover}"
  button-copy:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.face-top}"
    rounded: "{rounded.none}"
    padding: "9px 12px 9px 14px"
  button-approve:
    backgroundColor: "{colors.approval-yellow}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "14px 24px"
  button-approve-hover:
    backgroundColor: "{colors.approval-yellow-hover}"
  button-install:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    padding: "7px 14px"
  button-install-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.face-top}"
  tag:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.text}"
    typography: "{typography.label}"
    padding: "4px 9px"
  tag-hover:
    backgroundColor: "{colors.face-left}"
    textColor: "{colors.ink}"
  tag-lit:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.face-top}"
  tag-approval:
    backgroundColor: "{colors.approval-yellow}"
    textColor: "{colors.ink}"
  column-lit:
    backgroundColor: "{colors.night}"
    textColor: "{colors.face-top}"
  choice-mark:
    backgroundColor: "{colors.face-top}"
    rounded: "{rounded.mark}"
    size: "12px"
  choice-mark-on:
    backgroundColor: "{colors.approval-yellow}"
  answer-told:
    backgroundColor: "{colors.approval-yellow}"
    textColor: "{colors.ink}"
    padding: "4px 8px"
---

# Design System: Agent journal

This file describes the project page as it was built. File names such as `style.css`, `page.js` and `parts.py` refer to [its folder](site/README.md), which also holds the record of its approval. The project's [page rule](docs/rules/design/write-web-pages.md), [visual checks](docs/rules/design/styling.md) and [image rule](docs/rules/design/images.md) still apply.

## Overview

**Creative North Star: "The Small Plant"**

The journal is drawn as a small plant on a technical plate. Sheets leave the agents on a belt, a cabinet files them, a desk drafts a rule from them, and the line stops under a press until a person approves. The rule then goes to a tray and returns to the agents along a dashed route. The reader can recognise the same piece at each stage because it keeps its heading and its lines of text while it is bound, stacked and covered.

The page has a near-white ground, graphite line drawings and thin rules that frame every section. Titles are large and regular in weight. Yellow is the only accent. It marks approval, the item that is chosen and the distinctive part of the journal's own pieces. The theme is light only. The logo stands in the header and in the footer.

Every drawing is complete and uses the same projection. Without the script or without motion, each drawing still shows a finished picture and the text remains readable.

**Key Characteristics:**

- Isometric line drawings generated as inline SVG, with pale faces and two base line weights
- One frame of 1px rules that runs from the header to the title block at the foot
- One yellow for approval, for the current choice and for the journal's pieces, always under black
- Square corners and flat surfaces in the interface, with one round mark for a choice
- Terminals, messages and lists that the visitor can answer, beside the drawing of the same moment
- The four agents’ marks on terminals, cards and installation controls
- Movement that explains the work while the camera stays still

## Colors

The palette is graphite on near-white, with one warm yellow.

### Primary

- **Approval Yellow** (#ffc814): ink on it has a contrast of 11.4:1. It fills the Approve button, a pressed “Yes”, the list row that got a yes, the journal's answer once a rule applies, the bottom edge of the selected agent card, the action to resume a task, a switch that is on, the answers added to the prompt, the lit labels of the last two stages, the mark of the shown row or column, and the platform and label of the current install layer. In the plant it fills the covers of approved rules, the glass of an agent that has received one, the button of the control post, and the lamp and ink of the press.
- **Approval Yellow, Hover** (#ffd64a): the Approve button and the action to resume a task under the pointer.
- **Approval Amber** (#f4b400) and **Approval Ochre** (#dc9f00): the left and right faces of a yellow solid. They appear only inside drawings.

### Neutral

- **Ground** (#fcfcfc): the page, the header, the label boxes and any surface that has to cover the frame.
- **Ink** (#17181c): headings, black buttons, lit labels, leaders, the focus outline and the line above a file panel. It has a contrast of 17.3:1 on the ground.
- **Text** (#3b3e46): running text, 10.4:1 on the ground.
- **Quiet** (#5c606a): asides, step numbers, captions and the unmarked lines of a file, 6.1:1 on the ground.
- **Edge** (#d9dbe0): the frame, section rules and row rules. It is decorative and never the only sign of a control.
- **Dash** (#858993): the resting underline of a link and the border of a label that is a link, 3.4:1 on the ground.
- **Night** (#1d1f24): the ground of the lit column, its pointer and the 2px line above its text.
- **Face Top, Left and Right** (#ffffff, #eff0f3, #d6d9df): the three visible sides of every solid. White is also the ground of a command box. The left tone is also the ground of a control under the pointer.
- **Face Dark** (#2b2d33): glass, slots and openings in the drawings, and the band of a chosen file.

### Named Rules

**The Approval Rule.** In the interface, yellow marks an approval or what is chosen, and a word, a tick or a filled mark says the same. In a drawing, a yellow cover with a tick belongs to an approved rule, and a draft keeps a white cover. Other yellow parts identify a piece: the corner of a brief, the spine of a note, the band of a rule file, the plate of a drawer or of the journal folder, a key, a padlock, or the one sheet that the drawing is about. Machine bodies, belts and text stay graphite.

**The Black On Yellow Rule.** Yellow is always a surface under black text or black lines. As text on the ground it has a contrast of 1.5:1, so it is never used that way.

**The Resting Machine Rule.** In the five columns, a machine at rest is closed or waiting and keeps its yellow parts. The night ground, the filled mark and the movement show which column is lit.

## Typography

**Display and Body Font:** Host Grotesk (with system-ui and sans-serif)
**Mono Font:** JetBrains Mono (with ui-monospace and monospace)

Both fonts are WOFF2 files served by the page, with `font-display: swap`. Host Grotesk carries titles, text, controls and the lettering inside drawings. JetBrains Mono is for commands, paths and the contents of journal files. Its contextual alternates are off, so characters in a command do not join.

### Hierarchy

- **Display** (400, 2.5rem to 4.75rem, 1.1, -0.024em): the page title. Its size follows the width and the height of the window. It takes two lines at 1440 by 900px, one in a low window and three on a 390px phone.
- **Headline** (400, 1.875rem to 2.75rem, 1.16, -0.018em): section titles.
- **Step Title** (400, 1.625rem to 2.125rem, 1.16, -0.018em): the four steps, with their number in the quiet colour.
- **Pair Title** (500, 1.5rem, 1.3, -0.004em): the two halves of the comparison with `CLAUDE.md`.
- **Column Title** (500, 1.3125rem, 1.3, -0.006em): the five columns. It is 1.1875rem between 61em and 78em.
- **Title** (500, 1.25rem, 1.3, -0.004em): install steps and folds. Limits and contribution rows use the same size with a line height of 1.55.
- **Lead** (400, 1.25rem to 1.5rem, 1.55): the opening paragraph, at most 33em wide. It is 1.125rem with a line height of 1.5 on a phone.
- **Step Text** (400, 1.1875rem, 1.55): the paragraphs of the steps, the folder and the pair, at most 32em to 34em wide. The text of a column is 1.125rem.
- **Body** (400, 1.0625rem, 1.55): other running text, asides, notes and descriptions in rows.
- **Label** (400, 1rem, 1.3): labels of the drawings. They are 0.8125rem below 61em. The labels of the install layers go from 1rem to 0.875rem.
- **Small** (400, 0.9375rem): the header.
- **Mono** (400, 0.875rem, 1.65): commands. File panels and folder paths are 0.9375rem with a line height of 1.6, and the output in a column has a line height of 1.75. The key line of a file is 700.

### Named Rules

**The Regular Title Rule.** Large titles use weight 400 and gain their rank from size. Weight 500 is for titles of 1.5rem or less.

**The Real Text Rule.** Monospaced text is reserved for something a reader could type or open: a command, a path, a file or output.

## Layout

Two vertical rules hold the page and one horizontal rule opens each section. The page margin is the largest of 20px, 5vw and half of what remains after 1312px, so the frame is at most 1312px wide up to a window of 2560 by 1440px. Text starts one inner margin inside the frame: 16px to 40px, following 2.6vw. The horizontal rules cross the whole window.

The spacing scale is 8, 16, 24, 40, 64 and 104px. Sections use 104px above and below. Below 61em, `s4`, `s5` and `s7` become 28, 40 and 72px, the page margin becomes 12px and the inner margin 16px. The header is 64px high, and 56px below 61em.

**Large screens.** From 2560 by 1440px the root text size follows the smaller of the width and the height of the window, up to 2.5 times the size that the reader set. The frame, the spacing, the controls and the drawings are in rem there, so a 4K screen shows the composition of 1440p at one and a half times the size. A wide and low window, such as 5120 by 1440px, keeps the usual size. On a 4K screen without system scaling, the zoom of the browser enlarges the text only from 150%, when the window measures less than 2560px.

**Opening.** The page scrolls normally from the first line. From 61em the title and the lead stand on the left and the installation in two steps on the right, each centred on the other. The title takes three lines, and the width of its column sets its size. The plant follows after a space of 9% of the height of the window, between 48 and 96px, and is at most 60rem wide. At 1280 by 720px its first label is in the first view, which tells the visitor that the page goes on.

**One lesson.** After the opening, a switch and a drawing of four agents on one belt show what the journal changes.

**Steps.** "How it works" is a visible heading before the four numbered steps. From 61em each step has its text and its window on the left and its own station on the right. The station starts at the height of the title and scrolls with the page. Below 61em text, drawing and window follow each other, and in step 4 the message with the button stands between the drawing and the later session.

**Two sheets.** "What waits for your yes" and "The agents you already use" stand side by side from 61em, with a rule between them.

**Pick up where you left off.** Two session windows show the same task in Codex and OpenCode. They stand side by side from 61em and stack on smaller screens. The yellow “Continue WRK-12” row opens a native disclosure with the next step. Its whole width responds to a tap.

**Breakpoints of the window**

- **61em wide:** the opening, the steps, the folder, the install steps and the limits use their wide layouts. Up to 78em, column titles and install labels are smaller.
- **At most 43.75em wide:** the plant on two floors replaces the wide one, and the buttons, tabs and footer links are at least 44px high.
- **Any width with a finger (`pointer: coarse`):** every control outside a sentence has a target of at least 44 by 44px. The labels of the opening drawing keep their size and take the finger in a larger area.
- **At most 23em wide:** the labels of the install layers become a list, and small lettering leaves the drawings.

**Container queries.** A part that depends on its own width follows its container:

- **Header, 60rem of content:** the links go into a menu. At 25rem the Install link loses the release number, and at 9.75rem the Install link stays only in the menu.
- **Five columns, 54.875rem:** from this width they stand side by side. Below it they are rows.
- **Plant, 30rem, and phone plant, 18rem:** at or below this width the labels become a list under the drawing.

These units follow the default text size, so enlarged text also moves the page to the simpler layout.

### Named Rules

**The Whole Drawing Rule.** The plant is scaled to fit its space. On a phone it stands on two floors with every station at the same scale. A drawing is never cropped to save space.

**The Unbroken Frame Rule.** An opaque surface that reaches the frame would cover its lines. Contribution rows and the pinned folder drawing stop 1px inside it. The text of a column draws the two lines again with inset shadows.

## Elevation & Depth

Interface surfaces are flat and have no drop shadows. Depth belongs to the drawings, where it comes from the three face tones. A part that has been lifted is joined to its place by dashed guides.

`box-shadow` draws the selected card’s stripe, the line above the active agent choice, the 1.5px ink border inside the Approve button, the 1px ink line around the label of the current install layer, and the frame lines beside the text of the five columns.

## Shapes

**Corners.** Buttons, labels, tabs, panels and bands have square corners. The one round element of the interface is the 12px mark of a folder row or a column, because only one can be chosen. Other radii exist only in the drawings, where platforms have corners of 10 to 14 units and machine bodies of 3 to 8.

**Projection.** Every solid uses one isometric projection. `x` runs right and down, `y` runs left and down, `z` runs up, and one unit is one SVG pixel:

```text
u = (x - y) * cos(30 degrees)
v = (x + y) / 2 - z
```

**Faces.** A face takes the tone of the direction it faces most: top, left or right. Lettering lies on a face and follows its lower edge.

**Lines.** The outline is 1.05px (#454952) and the detail is 0.8px (#a5a9b1). Below 61em they become 0.95px and 0.6px. Strokes keep their width when a drawing is scaled, and their ends and joins are round. Heavier marks are exceptions with a purpose: 2.6px for the tick of an approved rule, 1.8px for the prompt on a terminal, 1.3px for the arrowheads of the way back, and 1.5px for a piece that is selected.

**Dashes.** A dashed line in a drawing is 1.1px (#8c9099) with 4px marks and 4px gaps. It has these uses:

- the way back from the rules to the agents;
- a piece or a link that is absent, is still to arrive or would be removed;
- a guide between a lifted part and its place;
- the reading beam of the gate that rechecks a rule.

The label "Then every agent can find it" has a dashed border and no number, because it names the result of the four steps.

**Logo.** The header shows `logo.svg`, 28px high, from a width of 30em and `symbol.svg` below it, where the word would be too small to read. It stops growing at 40px when the reader enlarges the text. The footer shows the whole logo, up to 17rem wide. The missing page has the same header, the card of the shared link shows the logo at 300px, and the browser tab uses `symbol-16.svg`. The [logo](design-kit/shared/logo/README.md) uses the same ink (#17181c) and typeface (Host Grotesk) as the page. A tick on the yellow cover identifies the stack of approved rules. At 16px the cover stays yellow and the tick is omitted.

**Icons.** Interface icons are inline SVG on a 16px grid, with a 1.5px stroke and square ends. A fold has a chevron of the same weight.

### Named Rules

**The One Projection Rule.** Every solid is made with the shared functions of `iso.py`. A drawing in another projection does not belong on the page.

**The Dashed Means Absent Rule.** In a drawing, solid lines are for what is there. The permitted uses of dashes are listed above.

## Components

### Buttons

Buttons are square and state their action in words. The hover styles of solid buttons, rows and marks apply only with `@media (hover: hover)`, so they do not stay on after a tap.

- **Solid:** white on ink, weight 500, padding 13px 16px 13px 20px, with an icon on the right. Under the pointer, a lighter graphite (#3a3d46) rises from the bottom in 0.35s. The footer uses it for the link to the installation.
- **Copy:** the solid button inside a command box, at 1rem with padding 9px 12px 9px 14px. After a copy, the label changes to "Copied" for 2.6s.
- **Approve:** ink on yellow, weight 600, 1.1875rem, padding 14px 24px, with an inner ink border of 1.5px. It says "Yes, approve TST-12", the visitor's answer to the agent's question above it. Once used, it says "Approved" with a tick, takes `aria-disabled` and shows "Reset the demo" beside it.
- **Install link:** a 1px ink border in the header. It fills with ink under the pointer and while the install section is on screen.
- **Plain:** ink text with a 1px underline for a secondary action or link.
- **Pause:** the plain button "Pause the motion" at the end of the page. It stops everything that moves by itself and becomes "Play the motion". The browser remembers the choice for the next visit. WCAG 2.2 asks for such a control when a movement starts by itself and lasts more than five seconds (2.2.2). The owner did not want it in the header.
- **Focus:** every control has a 2px ink outline with a 3px offset. In a column or a folder row it surrounds the whole part. A skip link appears at the top left, and another before the plant.

### Navigation

The header stays at the top on the ground colour, with a rule under it. A 1px ink line grows from the left of a link under the pointer and stays under the current section. When the header has at most 60rem for its content, a native `details` element holds the same links and Install in rows. The menu closes after a choice, after a press outside it, when the focus leaves it or with Escape, which returns focus to "Menu".

### Labels with leaders

Each station has a label in a square box with a 1px border, joined to the drawing by a 1px ink leader. The leader leaves from the side that faces the station. Label positions are percentages of the drawing, so they follow its size.

The labels have the numbers and the titles of the four steps. The fifth, without a number, is the result. All of them are links, and in the wide plant the machine is part of the same target. The label of the current stage is lit: white on ink for the first three stages, ink on yellow for approval and return. A pale area on the floor (#eceef1) also marks the first four stations.

### File and answer panels

One window frames a session, a file and the output of a command: a 1px ink border on white and a bar at least 40px high with a pale ground and a 1px rule under it. The bar of a session has three small grey squares, the folder with its icon in monospaced ink and, at the right, the mark and the name of the agent. On a phone the squares leave.

- **Session (step 1):** what was typed starts with `$`, what the agent says with an ink square and what the visitor says with `›`. The brief stands behind a 1px line, and the line that carries the lesson is bold ink. "Yes, save it" and "No" answer the agent. The result appears under them, and the drawing repeats its work only after a yes.
- **Tabs (step 2):** the brief and the note are two panes of the same size under two tabs. The chosen tab has a 2px ink line at its top. The arrow keys move between them.
- **Later session (step 4):** two answers, from the journal and from the agent, change after the approval. The journal's answer then gets a yellow ground.

### Marks of the agents

`marks.py` holds one flat drawing for each agent. Claude Code, Codex and Copilot use ink on white, white on terminal glass and ink on yellow. OpenCode uses the official two-tone variants on neutral surfaces. A check mark replaces the logo on yellow glass. On a machine it lies on the face with the shared projection. Beside a name it is 1.25em high, in a message 28px inside a 44px square. The name is always written next to it or on the same card. The [page folder](site/README.md#third-party-material) says who owns the marks.

### Messages and conversation

A message has the square with the mark, "Your agent" with the name of the client, the question and its buttons. "Yes" turns yellow with a tick and "No" turns ink.

In step 3 the notes behind a rule are a conversation: a 1px line joins the squares, and each note has a bar with its agent, project and date. A note opens to show its evidence, and the first is open from the start. The draft closes the conversation with an ink border and a dashed "Draft" label, which becomes yellow and says "Approved" when the visitor approves the rule in step 4.

The other questions of the agents are a stack of messages. Only the front one can be read and reached. After an answer the next one comes forward and takes the focus. A double click or a held key answers one message. At the end a dashed box offers to ask again.

### Lists of answers

A row has its name at the left and its state at the right, at least 48px high, between 1px rules. The state is plain text until the visitor answers: a yes gives it a yellow ground and a no an ink one, both with words. A dashed border marks what is missing or not tried.

### Agent cards

Each agent has a fixed place. The entire card is a button. An ink border and a yellow stripe mark the active choice. Its list replaces the previous one in the same space. At 28rem the four cards fit side by side with their hook or plugin counts. Below 28rem they form two rows, then a single column below 16rem. Without scripts each agent has a heading and a visible list.

### Switches and answers for the prompt

A switch is a 52 by 28px box with an ink border and a square knob. It is yellow when it is on, and the word "On" or "Off" follows it. In "One lesson, every agent" the board in the drawing works as the same switch.

In the second install step two counters and a switch for the daily check change the prompt. A second switch for suggestions appears when the chosen clients include Claude Code or Codex. The answers are added below the first line of the prompt on a yellow ground, in both copies on the page. A counter stops at its limits and its button turns grey.

### A question to try

Beside the comparison with `CLAUDE.md`, a window holds three questions with a round mark. The right side shows what reaches the session from the file and from the journal, also when that is nothing.

### The five columns

Five things to ask stand side by side with a rule between them, each with a machine and a round mark. One column is lit: night ground, white title, yellow mark, working machine. A small night triangle at its foot points at its text, which appears in a band under all five. The band is as high as the longest of the five texts. A click or Enter lights a column, and keyboard focus alone does not. The pointer gives a column a pale ground and starts its machine.

When the columns are rows, a chevron replaces the round mark and the text opens inside the lit one, which can also be closed. The first row is open from the start, because a row that opens during a scroll would move the section that a link leads to. The title that is pressed stays in view. Without the script every text is shown under its drawing, in two columns where there is room.

### Install layers

The journal, the skill and the agents are three platforms, one above the other. They separate when the drawing comes into view, and dashed guides keep them aligned. In the wide layout the drawing stays beside the steps: the platform of the current step rises 20 units and turns yellow, and so does its label, with a 1px ink line. Below 61em the drawing comes before the steps and no layer is marked. The layers show what rests on what, and the numbered steps show the order of the work.

### Command block

A 1px ink border on white holds the command in monospaced text, with the Copy button at the right. Where the box is narrow the button goes under the text and takes the whole width. A long command wraps between options, an option stays with its value, and the lines after the first are indented by two characters, or one on a phone.

The radio buttons offer “All four”, Claude Code, Codex, Copilot CLI and OpenCode. The arrow keys move between them. The active label has a white background and a 2px ink line at the top. Both selectors follow the same choice. A narrow box groups the four names in two columns, then stacks them below 15rem. The first command keeps room for the longest installer command. The link to the setup prompt is at least 44px high.

OpenCode alone uses a Git clone and prompts that refer to its setup guide. The other choices use the installer. Claude Code alone needs `--symlink` to make the skill available in the shared folder. If the browser refuses to copy, the text is selected, the button names the keys to press or says "Selected" on a touch screen, and a line inside the box explains what happened.

In the opening one box holds both steps. In each, the number, the words and the button share a line, and the command goes under them. The second button copies the setup prompt with the answers that the visitor has added. The link "Read it and add your answers" goes to the prompt in the install section, so nothing unfolds in the opening. The requirements and the notice on permissions stand under the box.

### Folds

After the install steps, three native `details` rows hold the help for problems, the update and the removal. A link to something inside a closed fold opens it first.

"Frequently asked questions" uses the same rows after the limits, with the title at the left from 61em. Each title is a heading. The first row is open from the start, and opening one leaves the others as they are. A printed page shows every answer.

Inside a step, a smaller fold with underlined text holds a detail that not everyone needs.

### Folder rows

Each row has a round mark, a path in monospaced ink and a short description. Beside the list, six files stand on a round track with the open journal and the box of its script in the middle. A row reacts to the pointer, to keyboard focus and to a tap: its mark turns yellow, the track brings a matching file to the front and lifts it, and every file of that kind gets a dark band. The last row turns the script box dark instead. While nothing is chosen, the mark follows the file at the front.

Below 61em the drawing comes before the rows. In a window at least 40em high it stays pinned under the header while the rows pass below it.

### Limits

Each limit pairs a sentence with a small drawing. A real piece has solid lines and what is missing has dashes.

### Contribution rows

Each row is one link with a small drawing, a title, a description and an arrow. An ink band enters from the side of the pointer in 0.45s, the text inverts as the band passes, and the arrow moves 6px. Keyboard focus shows the same band.

### Title block

The footer is ruled like the title block of a technical drawing. Its first cell is a solid link to the installation. The others hold the logo with the credit and a link to the author, the release, the license and the latest changes.

### Motion

The page uses two curves. `cubic-bezier(.16, 1, .3, 1)` is for the interface and for parts that open. `cubic-bezier(.65, 0, .35, 1)` is for machines. Colour changes take 0.2s to 0.3s, button and label changes 0.35s, bands and lifted files 0.45s, and the install layers 1s. The column machines take from 0.7s to 2.6s, depending on the work.

The plant is drawn from separate clocks for each movement, so the same time always gives the same picture. The opening and the four steps each have their own state:

| Movement | Duration |
| --- | --- |
| Three briefs go to the keeper | 2.75s |
| Waiting briefs leave the inbox | 1.05s |
| The keeper opens three drawers | 1.9s |
| Three notes go to the curator | 2.8s |
| The curator writes and the draft stops under the press | 2.1s |
| The approved rule is stamped, filed and returned | 3.3s |
| A filed rule joins a stack | 0.9s, or 0.6s when a scene has to be cleared |

- **Opening:** the title rises in 0.9s. The story runs until the stacks in the tray are full, which takes four rules, and then stops with new briefs and notes on the belts.
- **Steps:** before its turn, a step shows a still picture of its action. Steps 1 and 2 do their work three times and step 3 once. The words of a file appear in reading order within 0.4s.
- **Approval:** the lamp is lit, the plate of the press moves by 3 units and a yellow ring leaves the button four times, 2.4s each. Then both rest. After the yes, the press lands in 0.16s, and the answers of the journal and of the agent change at that moment. The rule reaches the tray at 1.3s and the agents at 2.9s.
- **Shared journal:** the drawing plays the change from off to on once, when half of it is in view. The journal comes in from its siding in 0.6s, takes the lesson, and three copies reach the other agents within 1.65s.
- **Terminals:** a command appears word by word, 0.11s each, then its output line by line. This happens once, when the window comes into view.
- **Columns:** the first column lights when the section comes into view. The lit machine repeats its work twice, 6s apart, then rests.
- **Folder:** a turn of the track takes 0.9s, with 2.2s between turns. The track rests after six turns, and waits while a row is chosen or the pointer is on it.
- **Small drawings:** a piece tries its movement once in view, in 2.2s to 2.4s, and again under the pointer. It ends where it started.
- **Off screen:** the plant and the track stop when they leave the screen or the browser tab is hidden. The script draws nothing while the plant is at rest.

**Without motion.** With `prefers-reduced-motion: reduce`, transitions, animations and smooth scrolling are off. Each step shows one still picture of its action. Approving or undoing changes the picture and the answer at once. The track goes straight to the chosen file.

**The Still Camera Rule.** The view of the plant never zooms, pans or turns. Only parts of the plant move.

**The Loaded Belt Rule.** The rollers turn only while the belt carries something, and by the distance it travels.

**The Solid Drawing Rule.** Parts of a drawing are visible or hidden and never fade. They enter and leave through an opening, along a belt or from behind another part.

**The Rest Rule.** A sequence starts and ends at rest. A repeated one pauses between rounds and stops after a few of them.

### Access

- The page has one `main`, one `h1`, named navigation and skip links. The drawings are hidden from assistive technology because the text beside them says the same.
- With the keyboard the page moves at once to what has the focus and to the target of a link. Smooth scrolling is for the pointer.
- The pause button stands at the end of the page. With the reduced-motion setting nothing moves, so the button leaves.
- Without the script, the text, the links, the folds and the drawings remain. The tabs of the agents, the switches and the buttons that answer, copy, approve or pause leave. Every message, both files and all four lists of the agents are shown.
- Status messages announce a copied or refused command and the journal's answer. When an earlier copy ends, the message of a later one stays. The columns expose `aria-expanded`, the folder rows and the agent cards `aria-pressed` and the switches `aria-checked`. Each "Yes" and "No" is described by its question.
- The current stage changes the ground of its label, and an approved rule also carries a tick, so colour is never the only sign of approval.
- With forced colours, buttons keep a border, the current label, tab, column and row gain a 3px outline in the system highlight colour, the moving band is removed and the drawings keep their own colours on white.
- No request goes to another site to load the page, and its content security policy refuses one.
- With text at 200% the page fits windows from 320px to 1440px wide. With the text spacing of WCAG 2.2 the labels of the drawing take a second line.

## Do's and Don'ts

### Do:

- **Do** use yellow (#ffc814) for an approval, for the one item that is chosen or for the small part that identifies a piece of the journal, under ink (#17181c). In the interface, pair it with a word, a tick or a filled mark.
- **Do** build a new machine from the functions in `iso.py` and `parts.py`, with the three face tones and the two base line weights.
- **Do** keep the heading and the lines of text on a sheet, a note and a rule, so that they stay recognisable as the same piece.
- **Do** open a new section with a 1px rule (#d9dbe0), 104px of space (72px below 61em) and a title of weight 400.
- **Do** stop an opaque surface 1px inside the frame, or draw the two frame lines again.
- **Do** give every label a leader and place it with the shared position function, then check it at each breakpoint.
- **Do** define a still picture for every new movement and check it with reduced motion.
- **Do** stop a repeated movement after a few rounds and when it is out of view, and make it obey the pause button.
- **Do** make everything that the pointer shows available with the keyboard, on focus or with Enter.
- **Do** keep text, links and drawings complete without the script.
- **Do** show real commands and real output formats with invented data, and say that the data is invented.
- **Do** check a change at every width from 240px to 1400px and on screens up to 8K, with a mouse and with a finger, on a short window and with text at 200%.

### Don't:

- **Don't** use yellow on a machine body, a belt or a section ground, on more than one item of a list that allows one choice, or as text on a light ground.
- **Don't** put a tick or a full yellow cover on a rule that nobody has approved.
- **Don't** add a second accent colour or a colour gradient.
- **Don't** round the corners of interface elements, except the mark of a single choice, or give them drop shadows.
- **Don't** draw a dashed line around a piece that is present and in its place.
- **Don't** mix another projection, a photograph or a shaded 3D render with the line drawings.
- **Don't** crop the plant or fade its parts.
- **Don't** move the camera or turn a belt that is empty.
- **Don't** light more than one label or one column at a time.
- **Don't** place monospaced text where nothing can be typed or opened.
- **Don't** load a font, a script or an image from another site.
- **Don't** give the mark of an agent a second colour, stretch it or use it without the name.
- **Don't** redraw, recolour or stretch the logo. On yellow or another colour, use its one-colour version.
- **Don't** add a usage figure or a planned feature to the page.
