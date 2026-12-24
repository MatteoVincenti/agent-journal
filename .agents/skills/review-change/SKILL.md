---
name: review-change
description: Review an Agent Journal patch before a pull request or on request. Check correctness, architecture, complexity, tests and packaging against the purpose of the diff. Use for repository code review. Skip visual approval and review of private journal notes.
metadata:
  internal: "true"
---

# Review a change

1. Establish the base, the exact revision or staged diff and the intended behaviour. Include new files. When the request is read-only, preserve that boundary.
2. Use the [review procedure](../../../.claude/agents/code-reviewer.md). For an independent review give `code-reviewer` the purpose and a complete readable diff, without the author's verdict. If independent review is unavailable, identify the review as your own.
3. Verify each suspected defect against its caller or a test. Compare the reviewed revision with the final diff. Recheck changes made after review.

Return reproducible findings in order of impact, plus the checks that remain open. A review does not authorize an edit, publication or merge.
