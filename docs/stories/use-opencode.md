---
type: story
status: draft
description: Use the private journal in OpenCode and choose whether its plugin supplies context to the model.
read_when: Changing or testing the OpenCode plugin
tags: [clients, hooks, opencode]
related: [stories/update-an-existing-journal.md]
---

# Get journal suggestions in OpenCode

As a journal owner, I want OpenCode to find relevant advice before it answers a question, so I can reuse what another agent learned in the same project.

## What the owner sees

1. The owner can ask OpenCode 1 or 2 to load the shared skill on its own. Before enabling the optional plugin, the agent shows the owner which file it would install and which journal it would use. A refusal leaves the client settings and existing briefs intact.
2. With the plugin enabled, a matching question adds advice IDs, titles and conditions to the model's context. A greeting, a different task on the same tool and an immediate repeat add no new suggestion. A new project cannot see the previous project's private advice.
3. After the owner approves a brief, the journal compares its quotations with earlier tool results still visible in the model's context. OpenCode 2 must also have observed the tool succeed during the turn. A missing comparison calls for checking the original evidence. The owner keeps the receipt and does not submit the brief again.
4. If the context is long and shows no successful `add`, the model can receive one reminder to propose findings. The owner decides what to save. A missing vault script leaves OpenCode usable.

## Automated checks

These [journal tests](../../tests/test_journal.py) cover the shared decisions. The [OpenCode event tests](../../tests/test_opencode.py) check how the vault script handles project scope, repeat suggestions, work notices, missing tool output and invalid events.

| Expected result | Test |
| --- | --- |
| The first useful question can suggest an ID and repeats stay silent in that session. | `test_prompt_starts_with_first_useful_question_and_remembers_matches_across_topics` |
| The comparison uses tool output and excludes prompt text. | `test_grounding_handles_client_events_and_never_uses_prompt_text` |
| The reminder is due once in a long session without a saved brief. | `test_the_stop_hook_asks_once_after_a_long_session_only` |

## Manual checks

- Run the [OpenCode plugin test](../../DEVELOPMENT.md#test-the-opencode-plugin) with an invented vault on both CLI versions. Check that the skill reaches the model before installing the plugin. Compare the same question with the plugin enabled and disabled. Inspect the request sent to the model before any tool call. A result from a later manual search cannot prove delivery.
- Check a successful brief with one quotation from an earlier tool output and another present only in the question. Only the first should match. Check the reminder before the next model request in a long session and confirm that it does not force an extra turn.
- A simulated provider can capture requests and prescribe tool calls. Evaluate whether a model chooses to read and apply advice in a separate session with that model.
