---
name: review-change
description: Review a change of Agent Journal code, setup, hooks or tests against its purpose and the development rules, with a reviewer that did not write it, and prove each defect before reporting it. Use before a pull request, for a diff or a branch, and for a question such as "is this safe?" or "will this slow down the search?". Skip images, the look of a page, texts alone and private journal notes.
metadata:
  internal: "true"
---

# Review a change

| Case | Do |
| --- | --- |
| Your own change is ready for its pull request | All the steps. Correct what holds |
| Someone asks for a review | Steps 1 to 4. Report and change nothing |
| One question about one point | Answer it from the code and its rule |

1. **Fix the subject.** Record the base, the exact revision or staged diff and the intended behaviour. Write the complete diff to a file, new files included. It must hold this change and nothing else.
2. **Ask a fresh reviewer.** Fill in [the request](assets/request.md) and give it to `code-reviewer`, without your verdict. It follows [its procedure](../../../.claude/agents/code-reviewer.md) and [the areas](references/what-to-check.md). If no reviewer can start, do it yourself and say that the review is not independent.
3. **[Judge each finding](references/judge-a-finding.md).** Prove it on a caller, a test or an invented vault, or drop it. Compare with the [defects that came back](references/recurring-defects.md).
4. **Write [the report](assets/report.md)**, with the findings in order of impact.
5. **Correct** with the smallest change, and add the test that fails without it. Run the tests of what you touched, [lint](../../../DEVELOPMENT.md#lint-python) and the [staged checks](../../../DEVELOPMENT.md#check-the-staged-files). Review again what a correction changed.

## Easy to miss

- A test can pass with the defect in place. Remove the correction once and see it fail.
- The reviewer sees one revision. Say so if the diff changed afterwards.
- A deadline and an empty answer look the same in a hook.
- `skills/journal` runs without this checkout. An import of a development file breaks every installed journal.

A review does not authorize a merge or a publication. Name what you did not check.
