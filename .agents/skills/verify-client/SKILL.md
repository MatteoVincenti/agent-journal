---
name: verify-client
description: Check that Claude Code, Codex or Copilot CLI finds and uses the installed journal, skill, agents and hooks, with a disposable home and invented data. Use after a change to the installer, SETUP.md, a client profile or a hook, before a release, and when a client seems to ignore the journal. Skip repairs of someone's own setup and tests of search results.
metadata:
  internal: "true"
---

# Verify a client integration

A file on disk, its discovery by the client, its delivery to a task and what the agent does with it are four different results. Check each one and never infer the next.

Start from the [update story](../../../docs/stories/update-an-existing-journal.md) and the [isolated setup](../../../DEVELOPMENT.md#check-the-installer-or-a-live-client).

1. Record the commit or tag, the client and its version, the installation method and the optional hooks.
2. Prepare a disposable home, client settings, working folder and vault, apart from the owner's. Do not pass on credentials or endpoints. Ask before you start a client that spends the owner's quota.
3. Follow [one binding at a time](references/what-to-observe.md), from the installer to the agent. Repeat the setup once more and expect the same files.
4. For a prompt hook ask a question that must match, a greeting, a repetition and another topic. Keep a stop at the time limit apart from silence.
5. For a skill or a reviewer, start a new session with an ordinary request and see which one the client chooses. Then name it and compare the answer with its evaluation cases.
6. Fill in [the report](assets/report.md). Remove only what you created.

## Easy to miss

- A command that you run by hand proves nothing about what the client delivers.
- A client can keep the settings and the skills that it read at the start. Use a new session.
- A passing check [belongs to one copy](../../../docs/caveats/what-the-checks-prove.md).
- An optional hook that is absent, or an event that the client does not have, is not a failure.
- Leave out real paths, prompts, transcripts and keys.

Report what you observed in each client and what stays unknown. Do not repair a personal configuration, change trust or claim a waiting batch as part of this check.
