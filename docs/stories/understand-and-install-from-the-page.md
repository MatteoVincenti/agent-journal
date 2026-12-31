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
2. Turn a shared journal on and off, and see what two other agents find in each case.
3. Follow one lesson through four steps. An agent proposes it, the keeper files it, the curator drafts a rule and the owner approves it. Each step shows the real file or the real answer of an invented journal. The visitor can answer the agent, compare the brief with the note and open the notes behind the draft.
4. Approve the example rule. A later session, which received nothing before, now receives the rule. The rule can go back to draft.
5. Answer the other questions that agents ask the owner, one at a time, and see each answer in a list. Pick one of the three agent cards to see what its hooks do. Compare them with the optional OpenCode plugin.
6. See the files that make up the journal, then choose a question and see what reaches a session from a `CLAUDE.md` written by hand and from the journal.
7. Open the five things to ask of the journal, one at a time, each with its command or the message of the agent.
8. For Claude Code, Codex or Copilot CLI, choose the agents, run one command and paste a prompt that includes the chosen answers. For OpenCode alone, follow the link from the opening to the Git instructions for this release. Decide whether to enable the plugin.
9. Read the five limits and the answers to ten common questions. From the comparison, follow the link to see which OpenCode versions were tested and which tool results can support a quote.
10. Find the release with its date, and where to start with a bug, a small fix, a large change or a vulnerability.

The page has no testimonials, no usage figures and no benefit that the project has not measured.

## Automated checks

Run the [browser tests](../../DEVELOPMENT.md#test-the-project-page).

| Expected result | Test |
| --- | --- |
| The logo, the heading, the paragraph and the command are visible without scrolling. | `the first screen says what it is and shows the install command` |
| The page scrolls normally from its first line. | `the whole page moves when the visitor scrolls` |
| A low window shows both steps whole and the start of the drawing. | `the drawing starts in the first view of a low window, under the whole box with the two steps` |
| The opening leads to the whole setup prompt and to the answers that go into it. | `the opening leads to the whole prompt and to the answers that go into it` |
| The notice on permissions is beside the command that it concerns. | `the notice on permissions stands beside the first command` |
| The visitor chooses one agent or all three, and every copy of the command follows. | `each choice of the agents changes every copy of the command` |
| The arrow keys choose the agent. | `the arrows of the keyboard choose the agent` |
| A link of the header ends at the start of its section, also when a column opens on the way. | `each link of the header stops at its section` |
| Each label of the drawing leads to the step that it names. | `each label of the drawing leads to its step` |
| The label of the current stage stays readable under the pointer. | `the lit label of the drawing keeps its colours under the pointer` |
| Each step shows a picture of its own action, also when nothing moves. | `each step shows its own picture before its turn and without motion` |
| A later session receives the rule only while the rule is approved. | `the rule reaches a later session only after the visitor approves it` |
| The switch shows what the other agents receive with and without the journal. | `the switch shows what the other agents receive with and without the journal` |
| An answer to the agent appears in the session and in the list of what waits for a yes. | `an answer to the agent is written in the session and in the list` |
| No brief leaves the agent before the visitor says yes. | `no brief leaves the agent before the yes` |
| The brief and the note are two tabs that work with the arrow keys. | `the brief and the note are two tabs that the arrows move between` |
| The approved rule is marked as approved everywhere on the page. | `the approval of the rule changes its badge everywhere` |
| The messages are answered one at a time, and only the first can be reached. | `the messages are answered one at a time and only the first can be reached` |
| A double click answers one message. | `a double click on an answer answers one message` |
| Each agent card shows what that agent gets. | `each agent card shows what that agent gets` |
| A question without advice receives nothing from the journal. | `a question without advice receives nothing` |
| The chosen answers go into the prompt and stay within their limits. | `the answers go into the prompt and stop at their limits` |
| Each common question opens its answer, also with the keyboard. | `each question opens its answer and leaves the others as they are` |
| A row of the folder shows its file in the drawing. | `a row of the folder shows its file at the same time` |
| The rows of the folder work with the keyboard. | `each row of the folder can be chosen with the keyboard` |
| Opening one ability closes the previous one. | `one ability opens at a time with its real command` |
| The text of a chosen ability comes into view. | `the text of the ability that the visitor presses comes into view` |
| Each copy button gives the exact command or prompt. | `the commands and the prompts can be copied` |
| A second copy, made right after the first, keeps its own message. | `a second copy keeps its own message` |
| If the browser refuses to copy, the text is selected, a message says so and the button keeps its width, on macOS and on Linux. | `a blocked copy selects the text and says so` |
| If the browser refuses to copy the prompt from the opening, the page shows it, selected. | `a blocked copy of the prompt from the opening shows the prompt, selected` |
| The link to the Python check opens the fold that holds it. | `the link to the Python check opens the part that holds it` |
| The OpenCode link in the opening leads to the Git instructions for this release. | `the opening links OpenCode users to a tagged installation` |
| The OpenCode answer names the tested clients, the limit on quote checks and the setup guide for this release. | `the OpenCode link opens the answer with the setup guide for this release` |
| The release, five limits, ten questions and four ways to contribute are readable and their links are right. | `the page names the release, the limits and the ways to contribute` |
| One button at the end of the page stops all motion, in every section. | `one button at the end of the page stops everything that moves and starts it again` |
| The page remembers the pause at the next visit. | `a paused page is still paused at the next visit` |
| With reduced motion every drawing is still and the approval works. | `nothing moves when the device asks for less motion` |
| Without JavaScript every text, command and link stays. The buttons that need it leave. | `the page is complete without JavaScript` |
| From 240 to 7680 pixels nothing leaves the window, no text covers another and no label is cut. | `the page fits every width without scrolling sideways` |
| On a 4K or 5K screen the page fills the same share of the window as at 2560 by 1440. | `the page grows on a screen larger than 2560 by 1440` |
| On a phone and on a tablet each control outside a sentence has a target of 44 pixels. | `a finger finds every control on a phone and on a tablet` |
| With more space between letters, words and lines the text stays readable. | `text with wider spacing stays readable` |
| A printed page shows every message, file, list and answer. | `a printed page shows every message, both files, all three lists and every answer` |
| An answered list stays inside a narrow page with large text. | `an answered list stays inside a narrow page with large text` |
| With text at 200% nothing leaves the window. | `text twice as large stays inside the page` |
| The keyboard reaches every visible control in reading order. | `the keyboard reaches every control in the order of the page` |
| The keyboard can jump over the opening drawing. | `the keyboard can jump over the drawing` |
| A link works also when Enter comes right after the focus. | `a link works while the page still scrolls to it` |
| The page asks only its own site for files, and none is missing. | `no request leaves the site or fails` |
| The head names an address, an image and data that exist. | `the address that people share leads to the page and its image` |
| The icon can be seen in a light and in a dark tab, and a phone has one for its home screen. | `the icon can be seen in a light and in a dark tab and has a size for the home screen` |
| A wrong address leads to the project's page and back to the first one. | `a missing address shows the page of the project` |

## Manual checks

- Give the page to a person who has never seen the journal. After a few minutes ask what it does, who approves a rule and what it cannot do. The page passes if the three answers match the [guide](../../README.md).
- Follow the installation as printed in a disposable account, up to the first question of the agent. No answer is needed to see that the command and the prompt work.
- Look at the page in Safari on an iPhone and in Firefox. The tests cover neither.
- Listen to the first screen, the approval and a copied command with a screen reader. The changes of state are announced once.
