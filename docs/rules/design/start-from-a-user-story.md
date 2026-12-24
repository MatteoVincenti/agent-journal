---
type: rule
status: stable
description: How a new user flow becomes a story, optional design and verifiable change.
read_when: Planning a new operation or changing a user decision
tags: [stories, design, testing]
requires: [rules/documentation/document-metadata.md]
related: [stories/update-an-existing-journal.md, rules/design/keep-approved-designs.md]
applies_to: [docs/stories/**]
---

# Start from the decision the user must make

Use a story when a person gains a new operation or an existing operation changes its steps. A small correction to copy, implementation or a reproducible defect normally belongs with the current story or regression test.

## Define the flow

1. Name the actor, goal and reason. Use one file per goal in [stories](../../stories/). State the initial data, permissions and what must survive.
2. Write observable outcomes. A command has an exit status, output and effects. A client interaction needs the event, visible response and an observation that disproves it. Include missing prerequisites, refusal, cancellation and repeated use if they change the outcome.
3. Put decisions in order, including who owns each approval and what recovery looks like. Use a short diagram when the branches are hard to see in prose. Describe the path in words for readers who cannot render it.
4. Connect outcomes to tests following the [story table format](../documentation/document-metadata.md#connect-a-story-to-its-checks). Keep manual checks for results requiring a person or a live client. Route the story from [AGENTS.md](../../../AGENTS.md#choose-the-task).

A CLI flow can finish here. A visual change needs a separate description of its views, states, input methods and constraints. Use the same names for the states in the story, evidence and design record. Keep possible future surfaces out of the list of current product features.

## Review a change

Compare the existing flow with the proposed one. A new approval point, changed default or different visibility of private material affects the user. Confirm that the request covers it before proceeding. A draft grants no authority to publish, update a real vault or replace an approved design.

For an existing example, follow the [update with a waiting brief](../../stories/update-an-existing-journal.md). An update can succeed without claiming that brief. A test that demonstrates import would prove the wrong outcome.
