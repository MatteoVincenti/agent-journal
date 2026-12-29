# Write a user story

The [rule on stories](../../../../docs/rules/design/start-from-a-user-story.md) says when a change needs one. Start from [the template](../assets/story.md) and put the file in `docs/stories/`, named after the goal. Link it from its task in [AGENTS.md](../../../../AGENTS.md#choose-the-task). The map leaves stories out to keep the initial reading short.

1. Name the actor, the goal and the reason. Use one file per goal. State the initial data, the permissions and what must survive.
2. Write outcomes that someone can observe. A command has an exit status, output and effects. A client interaction needs the event, the visible response and an observation that disproves it. Include missing prerequisites, refusal, cancellation and repeated use if they change the outcome.
3. Put the decisions in order, with who owns each approval and what recovery looks like. Use a short diagram when the branches are hard to see in prose. Describe the path in words for readers who cannot render it.
4. Connect the outcomes to their checks.

A flow on the command line can finish here. A visual change needs a separate description of its views, states, input methods and constraints. Use the same names for the states in the story, the evidence and the design record. Keep possible future surfaces out of the list of current features.

## Connect a story to its checks

Follow the [update story](../../../../docs/stories/update-an-existing-journal.md). In the table under `Automated checks`, give each expected result the exact name of a method on `JournalTest` in [the test suite](../../../../tests/test_journal.py), or the exact title of a [browser test](../../../../docs/rules/development/test-web-pages.md#write-a-test). A skipped test does not count, and the check refuses a name that does not exist.

Put observations that need a client or the owner under `Manual checks`. Say what to observe and how to tell whether it passed. The [rule on tests](../../../../docs/rules/development/test-the-stories.md) says how to prove that a test can fail.

A story stays a `draft` until the owner approves it.
