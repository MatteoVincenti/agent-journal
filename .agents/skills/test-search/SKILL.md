---
name: test-search
description: Test how a question finds or ranks journal advice, in find and in the prompt hook, on an invented vault. Use after a change to matching, scores, examples or time limits, and when a suggestion is missing, unrelated, repeated or late. Skip a search in someone's own journal and the wording of a single note.
metadata:
  internal: "true"
---

# Test search

Precision comes first: a missing suggestion is better than an unrelated one. Read the [prompt behaviour](../../../README.md#hooks) and the [matching rules](../../../skills/journal/SCHEMA.md#operations). Use an invented vault, never someone's journal or their real questions.

| Case | Do |
| --- | --- |
| The code of a search changed | All the steps |
| A suggestion is missing or unrelated | Step 1, then [investigate it](references/investigate.md) |
| The examples or the keeper's instructions changed | [Measure the examples](references/measure-examples.md) |
| A search is slow or stops at its limit | [How work grows](../../../docs/rules/development/computational-complexity.md), then steps 4 and 5 |

1. **Decide before you look.** Write which advice applies to each invented question. Pair it with a question on the same tool that asks for something else. Add a greeting and a question that names no tool.
2. **Compare two versions of the code** with the same notes and vocabulary, each with its own copy of the vault.
3. **List what changed.** Count the cases gained, the cases lost and every unrelated suggestion, even beside the right one.
4. **Keep timeouts apart from silence.** Measure the whole command with a cold cache, then with a warm one.
5. **Run [the focused tests](references/focused-tests.md)**, then the [full suite](../../../DEVELOPMENT.md#run-the-full-suite). Correct and repeat until they pass.

## Easy to miss

- Two versions in one vault replace each other's cached files, so both look slow.
- A repeated ID stays silent in the same session. Use a new session for each independent case.
- Questions that you used to tune a score cannot prove it. Keep another set and use it once.
- An item limited to one project counts as a miss from another folder.

Report both versions, the cases gained and lost, unrelated suggestions, timeouts, and the languages and clients that you did not try.
