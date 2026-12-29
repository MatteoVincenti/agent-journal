---
name: write-document
description: Write, change, check again, move or remove an Agent Journal document under docs/ and keep the generated AGENTS.md map current. Use for a project rule, guide, reference, decision, research or user story, also when the request only says "write this down" or "this page is wrong". Skip private journal entries, standalone README edits and the guides of a skill.
metadata:
  internal: "true"
---

# Write a repository document

Read the [metadata rule](../../../docs/rules/documentation/document-metadata.md) first. Run the commands from the repository root.

| Case | Do |
| --- | --- |
| Something new must stay | All the steps |
| A document is wrong or past its date | [Check it again](references/check-again.md), then steps 4 and 5 |
| A document moves, joins another or leaves | [Relations and map](references/relations-and-map.md), then step 5 |
| Someone asks what the documents say | Answer and change nothing |

## Steps

1. **Look for its home.** Read [the map](../../../AGENTS.md#documentation-map) and run `python3 scripts/docs.py --for PATH` on each affected path. If a document covers the subject, change that one and say why. If the text teaches one kind of work that has a skill, it belongs [in that skill](../../../docs/rules/skills/write-skills-agents-and-hooks.md#choose-the-home-of-a-text).
2. **Choose the type** and copy its template. [Types](references/types.md) solves the doubtful cases.

   | The text | Template |
   | --- | --- |
   | Says what to do every time | [rule](assets/rule.md) |
   | Explains how to do a task | [guide](assets/guide.md) |
   | States a fact that can change | [reference](assets/reference.md) |
   | Collects evidence before a choice | [research](assets/research.md) |
   | Records a choice and its reasons | [decision](assets/decision.md) |
   | Records a limit that the project accepts | [caveat](assets/caveat.md) |
   | Describes a goal of a person and its flow | [story](assets/story.md), with [its guide](references/user-story.md) |

3. **Find the facts.** Open the command, the file or the primary source that proves each one. Run every command that the text shows, with invented data.
4. **Write.** Start with the action or the fact. Link what another document holds. Leave out what the code or a check already says.
5. **Check.** Run `python3 scripts/docs.py --write`, read the change in the map, then run `python3 scripts/docs.py --check`. Correct and repeat until it passes. Run the tests that the text names.

## Easy to miss

- `read_when` decides whether anyone opens the document. Name the moment in the words of the task.
- A new rule binds everyone. If the owner did not ask for it, show the text and wait for a yes.
- The map loads in every session. A guide for a single task costs less inside its skill.
- The check cannot tell whether a sentence is true.

## Report

Say which task now leads to the document, what you checked and how, and any fact that still waits for verification.
