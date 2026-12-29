# Choose the type of a document

The type tells the reader what to do with the text: obey it, follow its steps, rely on a fact or weigh what was found.

## Before you write a new one

| What you know | Where it goes |
| --- | --- |
| A document covers the subject | In that document, in the section that a reader would open |
| The code, a script or a check already says it | Nowhere. A comment can give a reason that the code cannot show |
| It teaches one kind of work that has a skill | In the [references of that skill](../../../../docs/rules/skills/write-skills-agents-and-hooks.md#choose-the-home-of-a-text) |
| Someone who only installed the journal needs it | In [skills/journal](../../../../skills/journal/), which works without this checkout |
| It is true only for this task | In the commit, the pull request or the report |

## What each type holds

| Type | It must have | Real document |
| --- | --- | --- |
| `rule` | A recurring constraint, its reason, the exceptions and a check that can fail | [Code design](../../../../docs/rules/development/code-design.md) |
| `guide` | Steps for one task, inputs, success, failure and recovery | [Design tools](../../../../docs/guides/design/choose-design-tools.md) |
| `story` | An actor, a goal, a flow that can be observed and checks for its outcomes | [Update a journal](../../../../docs/stories/update-an-existing-journal.md) |
| `reference` | A fact that can change, its primary source, its scope and its review date | [GitHub Pages](../../../../docs/references/github-pages.md) |
| `research` | A question, the alternatives, the method, the result, its limits and what would change it | [Search and sharing](../../../../docs/research/content/search-and-sharing.md) |
| `decision` | The choice, its evidence, the rejected alternatives and the reason to revisit it | [Propose updates](../../../../docs/decisions/propose-updates.md) |
| `caveat` | A limit that you reproduced and the project accepts. It opens with a warning and says how to recognise it | [What the checks prove](../../../../docs/caveats/what-the-checks-prove.md) |

## Doubtful cases

| Between | Ask |
| --- | --- |
| `rule` and `guide` | Is the work wrong if someone does it another way? Yes: `rule`. No: `guide` |
| `rule` and `caveat` | Is there something to do every time? Yes: `rule`. Only when it happens: `caveat` |
| `rule` and `decision` | Does the reader need what to do, or why it was chosen? A rule can link the decision |
| `reference` and `rule` | Can it change without anybody here deciding it, such as a limit of a host? Yes: `reference` |
| `research` and `decision` | Has the owner chosen? No: `research`, which stays a draft until the choice |

If a text does two of these jobs, split it only when two groups of readers need different halves at different moments.
