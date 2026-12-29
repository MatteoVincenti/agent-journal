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

## Write it before the change

Write one [story](../../stories/) for each goal, with the [guide and the template](../../../.agents/skills/write-document/references/user-story.md) of the write-document skill. It names the actor, the goal and the reason, the outcomes that someone can observe, the decisions with who owns each one, and the [checks of each outcome](../../../.agents/skills/write-document/references/user-story.md#connect-a-story-to-its-checks). Link it from its task in [AGENTS.md](../../../AGENTS.md#choose-the-task).

## Review a change

Compare the existing flow with the proposed one. A new approval point, changed default or different visibility of private material affects the user. Confirm that the request covers it before proceeding. A draft grants no authority to publish, update a real vault or replace an approved design.

For an existing example, follow the [update with a waiting brief](../../stories/update-an-existing-journal.md). An update can succeed without claiming that brief. A test that demonstrates import would prove the wrong outcome.
