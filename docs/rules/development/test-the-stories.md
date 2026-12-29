---
type: rule
status: stable
read_when: Changing a user flow or deciding what a test can prove
description: Map a visible result and its failure cases to executable tests.
tags: [testing, stories]
requires: [rules/design/start-from-a-user-story.md]
related: [stories/update-an-existing-journal.md]
applies_to: [tests/test_journal.py]
---

# Test the result a user can observe

Use [the existing update story](../../stories/update-an-existing-journal.md) as the pattern. Describe the starting state, action and expected result, including what must survive. Keep setup commands in the install guide. Link the story from the task in [AGENTS.md](../../../AGENTS.md#choose-the-task).

For each automated check, give a concrete outcome and a real test method as described in [the guide on stories](../../../.agents/skills/write-document/references/user-story.md#connect-a-story-to-its-checks). Exercise success, refusal and repeated use where they differ. Reproduce destructive paths in disposable vaults. Assert both the output and the resulting files.

## Prove the assertion

1. Begin with a fixture independent of test order. Set the home, vault, project and settings explicitly. Never require network access, a real account or a transcript from a user.
2. Exercise the public command or the actual setup block. Check status, output, error destination and persisted state. A helper test can explain a decision but cannot replace the user flow.
3. Make the test fail for the intended reason on a controlled counterexample. Change one input and verify the neighbouring case still works. For a read-only claim compare all files, timestamps and new paths, including locks and usage counters.
4. On failure, isolate environment, input and product behaviour. Never skip a test or weaken the assertion merely to obtain a pass. For a timeout report the budget and the observed duration separately from a missing result.

Run the named tests and confirm the count. Keep manual observations separate. A test that copies a directory twice cannot establish what an installer lists, what a live client has loaded or whether an owner approved the result. Record the environment, revision, observed outcome and any checks still open.
