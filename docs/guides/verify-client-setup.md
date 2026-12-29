---
type: guide
status: stable
description: A procedure for checking installation, discovery, delivery and client behaviour independently.
read_when: Checking a changed installer, client adapter or hook
tags: [installation, clients, verification]
related: [stories/update-an-existing-journal.md, caveats/what-the-checks-prove.md]
applies_to: [skills/journal/SETUP.md, skills/journal/instructions.md]
---

# Verify a client integration with invented data

Start from the [update story](../stories/update-an-existing-journal.md) and [isolated setup instructions](../../DEVELOPMENT.md#check-the-installer-or-a-live-client). Record the source commit or tag and select the client, version, directory, installation method and optional hooks. Keep a disposable home, configuration, working directory and vault separate from the owner's folders. Avoid inherited credentials and endpoints.

## Follow one binding at a time

For an update, use the [installation checklist](../../skills/journal/SETUP.md#diagnose-an-incomplete-update). Exercise a wrong destination with a separate empty directory in the temporary home. Verify that the setup block prints `CHECK Claude skill link`, leaves the directory empty and produces the same warning on retry.

| Question | Observe | Control |
| --- | --- | --- |
| What did the installer offer? | Skill names in default discovery and files installed with `--skill journal`. | A contributor skill must not become a second public choice. |
| Which files exist? | Shared skill, two filled procedures, active vault script, profiles and chosen hook commands. | A clone copies only `SKILL.md` and `references/`. The [repository test](../../tests/test_repository.py) lists the files that a release installs. |
| What did the client discover? | The client's own inventory, with an expected control item in each registry. | If the format changed or the control is missing, record an unknown result. |
| Which instructions are present? | Resolve intended aliases and compare content with the expected version, allowing the documented substitutions. | Give two invented resources the same name but different output formats. Discovery by name can pass both. |
| What reached the task? | Distinguish configuration, explicit trust, observed invocation, output and client receipt for this directory. | Use a neutral marker in a fresh test session. A directly invoked command cannot establish delivery. |
| What did the agent do? | Inspect the resulting artifact or action against the stated outcome. | A successful task alone cannot attribute the result to one instruction. |

When verifying a prompt hook, use a positive question, a greeting, a repetition and a different topic. Record deadline failures separately. Follow [the supported event list](../../skills/journal/SETUP.md#hooks-the-loop-without-relying-on-memory) for the chosen integration. An optional or unsupported hook should not create a failure by its absence.

Use the [threshold check](../../skills/journal/SETUP.md#check-the-active-thresholds) only on trusted test code. It describes the process that runs it. Check the effective destination separately. Repeating it in a shell cannot establish what an already running hook inherited.

## Report and recover

Record the build, selected client, check, result, scope and missing evidence separately. Omit actual home paths, prompts, transcript text, access keys and private data. If observation is unavailable, state that explicitly. Remove only the test resources you created. Do not repair a personal configuration, change trust or claim a waiting batch as part of this verification.
