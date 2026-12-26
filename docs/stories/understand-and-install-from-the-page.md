---
type: story
status: draft
description: Understand the journal, judge its limits and install it from the project page.
read_when: Changing what the project page says, shows or lets a visitor do
tags: [website, installation, testing]
---

# Understand and install the journal from one page

This is a draft. The owner approved the [design](../../site/README.md#approval) that follows it. The story itself still waits for their answer.

As a developer who already uses coding agents and knows how to install a skill, I arrive from GitHub, a search or a link. I want to know in a few minutes what the journal does, whether I can trust it and how to install it.

## What the visitor does

1. Read the first screen: the name, one paragraph and the installation in two steps, a command and a prompt. Beside them a notice says that a skill has the permissions of the agent and links to its files.
2. Follow one lesson through four steps. An agent writes it, the keeper files it, the curator drafts a rule and the owner approves it. Each step shows the real file or the real answer of an invented journal.
3. Press Approve on the example rule. A later session, which received nothing before, now receives the rule. The rule can go back to draft.
4. See the files that make up the journal, then compare it with a `CLAUDE.md` written by hand and read what the setup adds to that file.
5. Open the five things to ask of the journal, one at a time, each with its command and its output.
6. Read the five limits, then install: choose the agents, run one command, paste one prompt, answer the questions of the agent.
7. Find the release with its date, and where to start with a bug, a small fix, a large change or a vulnerability.

The page has no testimonials, no usage figures and no benefit that the project has not measured.

## Automated checks

Run the [browser tests](../../DEVELOPMENT.md#test-the-project-page).

| Expected result | Test |
| --- | --- |
| The logo, the heading, the paragraph and the command are visible without scrolling. | `the first screen says what it is and shows the install command` |
| The page scrolls normally from its first line. | `the whole page moves when the visitor scrolls` |
| A low window still shows the whole drawing of the opening. | `the whole plant is in the first view of a low window` |
| The visitor can read the setup prompt without leaving the opening. | `the opening shows the setup prompt in place` |
| The notice on permissions is beside the command that it concerns. | `the notice on permissions stands beside the first command` |
| The command follows the agents that the visitor uses. | `the command follows the agents that the visitor uses` |
| One checkbox turns off the reports of the installer in every command. | `one choice stops the reports of the installer in every command` |
| A link of the header ends at the start of its section, also when a column opens on the way. | `each link of the header stops at its section` |
| Each label of the drawing leads to the step that it names. | `each label of the drawing leads to its step` |
| The label of the current stage stays readable under the pointer. | `the lit label of the drawing keeps its colours under the pointer` |
| Each step shows a picture of its own action, also when nothing moves. | `each step shows its own picture before its turn and without motion` |
| A later session receives the rule only while the rule is approved. | `the rule reaches a later session only after the visitor approves it` |
| A row of the folder shows its file in the drawing. | `a row of the folder shows its file at the same time` |
| The rows of the folder work with the keyboard. | `each row of the folder can be chosen with the keyboard` |
| Opening one ability closes the previous one. | `one ability opens at a time with its real command` |
| The text of a chosen ability comes into view. | `the text of the ability that the visitor presses comes into view` |
| Each copy button gives the exact command or prompt. | `the commands and the prompts can be copied` |
| A second copy, made right after the first, keeps its own message. | `a second copy keeps its own message` |
| If the browser refuses to copy, the text is selected and a message says so. | `a blocked copy selects the text and says so` |
| If the browser refuses to copy the folded prompt, the prompt opens. | `a blocked copy of the prompt unfolds the prompt where it is` |
| The link to the Python check opens the fold that holds it. | `the link to the Python check opens the part that holds it` |
| The release, five limits and four ways to contribute are readable and their links are right. | `the page names the release, the limits and the ways to contribute` |
| One button stops all motion, also in the sections that come later. | `one button stops everything that moves and starts it again` |
| The page remembers the pause at the next visit. | `a paused page is still paused at the next visit` |
| With reduced motion every drawing is still and the approval works. | `nothing moves when the device asks for less motion` |
| Without JavaScript every text, command and link stays. The buttons that need it leave. | `the page is complete without JavaScript` |
| From 240 to 7680 pixels nothing leaves the window, no text covers another and no label is cut. | `the page fits every width without scrolling sideways` |
| On a 4K or 5K screen the page fills the same share of the window as at 2560 by 1440. | `the page grows on a screen larger than 2560 by 1440` |
| On a phone and on a tablet each control outside a sentence has a target of 44 pixels. | `a finger finds every control on a phone and on a tablet` |
| With more space between letters, words and lines the text stays readable. | `text with wider spacing stays readable` |
| With text at 200% nothing leaves the window. | `text twice as large stays inside the page` |
| The keyboard reaches every visible control in reading order. | `the keyboard reaches every control in the order of the page` |
| The keyboard can jump over the opening drawing. | `the keyboard can jump over the drawing` |
| A link works also when Enter comes right after the focus. | `a link works while the page still scrolls to it` |
| The page asks only its own site for files, and none is missing. | `no request leaves the site or fails` |
| The head names an address, an image and data that exist. | `the address that people share leads to the page and its image` |
| A wrong address leads to the project's page and back to the first one. | `a missing address shows the page of the project` |

## Manual checks

- Give the page to a person who has never seen the journal. After a few minutes ask what it does, who approves a rule and what it cannot do. The page passes if the three answers match the [guide](../../README.md).
- Follow the installation as printed in a disposable account, up to the first question of the agent. No answer is needed to see that the command and the prompt work.
- Look at the page in Safari on an iPhone and in Firefox. The tests cover neither.
- Listen to the first screen, the approval and a copied command with a screen reader. The changes of state are announced once.
