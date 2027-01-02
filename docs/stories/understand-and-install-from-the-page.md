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
2. Turn the shared journal on and off to see when Codex, Copilot CLI and OpenCode can find a lesson from Claude Code.
3. Follow one lesson through four steps. An agent proposes it, the keeper files it, the curator drafts a rule and the owner approves it. Each step shows the real file or the real answer of an invented journal. The visitor can answer the agent, compare the brief with the note and open the notes behind the draft.
4. Approve the example rule. A later session, which received nothing before, now receives the rule. The rule can go back to draft.
5. Answer the other questions that agents ask the owner, one at a time, and see each answer in a list. Pick any of the four agent cards to see what the shared skill does and what needs hooks or the optional OpenCode plugin.
6. See how Codex saves an unfinished checkout test. Open “Continue WRK-12” in the OpenCode example to see what Codex changed and which test to run next. Each session needs its own approval to publish or delete anything.
7. See the files that make up the journal, then choose a question and see what reaches a session from a `CLAUDE.md` written by hand and from the journal.
8. Open the five things to ask of the journal, one at a time, each with its command or the message of the agent.
9. Choose one agent or “All four” in the opening or the installation section. Run the command and paste the prompt with the chosen answers. “All four” lists three agents in the installer command because OpenCode reads the shared skill directly. For OpenCode alone, clone the release with Git and use the guide in that copy. Decide whether to enable the plugin.
10. Read the five limits and the answers to thirteen common questions. Check what happens when a source changes, how to review owner decisions separately, how to see more than 20 suggested checks and how to trace a reported failure to a brief. From the comparison, follow the link to see which OpenCode versions were tested and which tool results can support a quote.
11. Find the release with its date, and where to start with a bug, a small fix, a large change or a vulnerability.

The page has no testimonials, no usage figures and no benefit that the project has not measured.

## Automated checks

Run the [browser tests](../../DEVELOPMENT.md#test-the-project-page).

| Expected result | Test |
| --- | --- |
| The logo, heading, paragraph, copy button and at least half the command are visible without scrolling. | `the first screen says what it is and shows the install command` |
| The page scrolls normally from its first line. | `the whole page moves when the visitor scrolls` |
| A low window shows both steps whole and the start of the drawing. | `the drawing starts in the first view of a low window, under the whole box with the two steps` |
| The opening leads to the whole setup prompt and to the answers that go into it. | `the opening leads to the whole prompt and to the answers that go into it` |
| The notice on permissions is beside the command that it concerns. | `the notice on permissions stands beside the first command` |
| Choosing Claude Code, Codex, Copilot CLI or “All four” updates both selectors and every copy of the installer command. | `each choice of the agents changes every copy of the command` |
| Choosing OpenCode alone gives the Git command for this release and setup and update prompts that point to the clone. | `choosing OpenCode copies the tagged Git command and the prompts for the clone` |
| Switching back to Codex restores its commands and prompts in both sections. | `switching from OpenCode to Codex restores the installer and its prompts` |
| The installation selector stays at the same height when switching agents. | `the installer stays under the pointer when the agent changes` |
| The setup link has a 44-pixel target. A tap near the corner selects the card or opens the example. | `the setup link and the whole client card respond to a tap` |
| After a refused copy, resizing the window keeps the OpenCode prompt selected. | `the selected OpenCode prompt survives a resize after copying is blocked` |
| The arrow keys choose the agent. | `the arrows of the keyboard choose the agent` |
| A link of the header ends at the start of its section, also when a column opens on the way. | `each link of the header stops at its section` |
| Each label of the drawing leads to the step that it names. | `each label of the drawing leads to its step` |
| The label of the current stage stays readable under the pointer. | `the lit label of the drawing keeps its colours under the pointer` |
| Each step shows a picture of its own action, also when nothing moves. | `each step shows its own picture before its turn and without motion` |
| A later session receives the rule only while the rule is approved. | `the rule reaches a later session only after the visitor approves it` |
| The switch shows what the other agents receive with and without the journal. | `the switch shows what the other agents receive with and without the journal` |
| The opening, shared journal and installation drawings include OpenCode. | `choosing OpenCode also shows four agents in the drawings` |
| An answer to the agent appears in the session and in the list of what waits for a yes. | `an answer to the agent is written in the session and in the list` |
| No brief leaves the agent before the visitor says yes. | `no brief leaves the agent before the yes` |
| The brief and the note are two tabs that work with the arrow keys. | `the brief and the note are two tabs that the arrows move between` |
| The approved rule is marked as approved everywhere on the page. | `the approval of the rule changes its badge everywhere` |
| The messages are answered one at a time, and only the first can be reached. | `the messages are answered one at a time and only the first can be reached` |
| A double click answers one message. | `a double click on an answer answers one message` |
| Each agent card shows what that agent gets. | `each agent card shows what that agent gets` |
| The OpenCode card shows that the shared skill can search and record and the optional plugin can suggest notes. | `the OpenCode card distinguishes the shared skill from the optional plugin` |
| Enter opens the example reply about the unfinished checkout test. Space closes it. | `OpenCode picks up the next step recorded by Codex` |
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
| The examples and answers explain source changes and possible conflicts. The page and `llms.txt` explain which owner decisions the report counts separately, how to list them and how to page through or export the checks. | `a visitor can check the sources of a conclusion and review conflicting notes` |
| The page and `llms.txt` show how to check the original briefs behind reported successes and failures. The report changes no notes or approvals. | `a visitor can trace a reported failure to the original brief` |
| The release, five limits, thirteen questions and four ways to contribute are readable and their links are right. | `the page names the release, the limits and the ways to contribute` |
| One button at the end of the page stops all motion, in every section. | `one button at the end of the page stops everything that moves and starts it again` |
| The page remembers the pause at the next visit. | `a paused page is still paused at the next visit` |
| With reduced motion every drawing is still and the approval works. | `nothing moves when the device asks for less motion` |
| Both installer commands warn about local edits before the visitor can copy either command. | `the overwrite warning precedes both installer commands and opens the update steps` |
| A change of agent clears the previous copy message. | `choosing OpenCode clears the confirmation for the previous command` |
| A change of answers clears the message for the old prompt. | `changing an answer clears the confirmation and announces the revised prompt` |
| A late clipboard response cannot select text for another agent. | `a late refusal cannot select the new command after a keyboard change` |
| Switching away and back does not revive an old confirmation. | `a late result cannot confirm a command after switching away and back` |
| A retry takes precedence over an earlier clipboard request. | `a late refusal cannot replace a successful retry on the same button` |
| Exactly one drawing appears on either side of the breakpoint, including with larger text. | `exactly one drawing appears as the opening changes size` |
| With no script the open menu leaves the next link and the destination visible. | `the phone menu leaves its destination in sight` |
| In forced colours a visitor can see which agent is selected and where the keyboard focus is. | `forced colours show both the choice of agent and keyboard focus` |
| Keyboard focus remains visible on a selected tab or answer in forced colours. | `forced colours distinguish a selected tab or answer from focus` |
| A visitor can identify the selected question without colour. | `the selected question changes shape as well as colour` |
| Browsers without the relational selector still show keyboard focus. | `controls keep their focus ring without :has()` |
| A failed script download leaves both examples and all four agent cards readable. | `a failed script request leaves the complete static page` |
| Choosing an agent still works when the browser lacks the relational selector. | `install controls start even without the :has selector` |
| Without JavaScript the installer command, setup prompt, OpenCode card and setup link remain available. Controls that require scripts disappear. | `the page is complete without JavaScript` |
| From 240 to 7680 pixels nothing leaves the window, no text covers another and no label is cut. | `the page fits every width without scrolling sideways` |
| On a 4K or 5K screen the page fills the same share of the window as at 2560 by 1440. | `the page grows on a screen larger than 2560 by 1440` |
| On a phone and on a tablet each control outside a sentence has a target of 44 pixels. | `a finger finds every control on a phone and on a tablet` |
| With more space between letters, words and lines the text stays readable. | `text with wider spacing stays readable` |
| A printed page shows every message, both files, all four agent lists and the answers to common questions. | `a printed page shows every message, both files, all four lists and every answer` |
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
