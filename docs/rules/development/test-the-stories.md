---
type: rule
status: stable
read_when: Changing a user flow or deciding what a test can prove
requires: [rules/documentation.md]
---

# Test the result a user can observe

Use [the existing update story](../../stories/update-an-existing-journal.md) as the pattern. Describe the starting state, action and expected result, including what must survive. Keep setup commands in the install guide. Link the story from the task in [AGENTS.md](../../../AGENTS.md#choose-the-task).

For each automated check, give a concrete outcome and a real test method as described in [the documentation rule](../documentation.md#connect-a-story-to-its-checks). Exercise success, refusal and repeated use where they differ. Reproduce destructive paths in disposable vaults. Assert both the output and the resulting files.

Run the named tests and confirm the count. Keep manual observations separate. A test that copies a directory twice cannot establish what an installer lists, what a live client has loaded or whether an owner approved the result. Record the environment, revision, observed outcome and any checks still open.
