---
type: rule
status: stable
description: What a skill holds and what stays in docs, client-specific exceptions, safe automation and routing checks.
tags: [skills, clients, review]
read_when: Creating or changing contributor skills, reviewers or hooks
applies_to: [.agents/skills/**, .claude/skills/**, .claude/agents/**, .codex/agents/**, .githooks/**, vendor/**]
related: [rules/workflows/propose-and-write-workflows.md]
---

# Give each procedure one home

Use a skill for a repeated task with several decisions. It holds everything that only this task needs: the steps, the guides, the examples and the templates. Keep in `docs` what several tasks share. Use a separate agent for independent judgement and a script for a deterministic check. A hook should invoke a tested command. Review the [workflow rule](../workflows/propose-and-write-workflows.md) before adding automation.

An agent loads the map of `docs` and the description of every skill in each session, and the rest only when a task needs it. A guide for one task therefore costs less inside its skill than on the map.

## Choose the home of a text

| The text | Home |
| --- | --- |
| Teaches one kind of work, such as how to record an approved image | `references/` of that skill |
| Binds several skills, a reviewer, a check or anyone who edits a path | A document in `docs` |
| Explains a choice, a measured fact or a user story | A document in `docs` |
| Serves someone who only installed the journal | [skills/journal](../../../skills/journal/), which works without this checkout |

A reference links to `docs` where the work goes deeper and does not repeat it. When a document moves into a skill, look for what only the document says, correct every link and delete the document in the same commit.

## Skills

```text
.agents/skills/<verb-object>/
  SKILL.md             the steps, and when to open each file below
  references/          guides that only this work needs
  examples/            finished cases of this repository
  assets/              templates to copy
  scripts/             commands that must give the same result every time
  evals/evals.json     requests to try, with what a good result contains
  evals/triggers.json  requests that must start the skill, and some that must not
  agents/openai.yaml   the name and the first request that Codex shows
```

Add a folder only when it has something to hold. `python3 scripts/docs.py --check` stops on a reference, an example, a template or a script that no page of its skill links. Leave out metadata in these files, because their `SKILL.md` says when to open them. An example names a real commit or record of this repository and links to the file instead of copying it.

Check the current [Codex](https://developers.openai.com/codex/skills) and [Claude Code](https://code.claude.com/docs/en/skills) instructions before changing discovery. Put the procedure in `.agents/skills/<verb-object>/SKILL.md` and link `.claude/skills/<verb-object>` to it. Match the directory name in the header. State when to use the skill and what to skip in a single description of up to 1,024 characters. Set `internal: "true"` under `metadata`. Keep the body under 500 words. Link each reference, example and template at the step that needs it, with the condition that opens it. Finish with a check that can fail, how to recover and what to report.

The [source inventory](../../../vendor/README.md) records exceptions. Impeccable has distinct client procedures and role files. Share the launcher and keep the two internal entry points separately linked to the appropriate source. Check the [update procedure](../../../.agents/skills/update-skills/SKILL.md) before changing the snapshot. Do not copy upstream permission grants into the entry point.

Put representative requests, expected outcomes and verifiable assertions in `evals/evals.json` beside each skill. Include a request that should leave files untouched and one with an easy-to-miss constraint. Put at least three requests that must start the skill and three that must not in `evals/triggers.json`. Invent them: never copy a request from a real session. Test in isolation. [Repository tests](../../../tests/test_repository.py) verify the structure. Evaluate actual routing and behaviour separately. Repeat [installer discovery](../../../DEVELOPMENT.md#check-the-installer-or-a-live-client) after any change to skill locations or headers.

## Agents and hooks

Keep reviewer instructions in `.claude/agents/<role>.md`. Point the matching `.codex/agents/<role>.toml` at that procedure. Check the current [Claude Code](https://code.claude.com/docs/en/sub-agents) and [Codex](https://developers.openai.com/codex/subagents) formats and effective permissions. Give a reviewer the purpose and the complete material to inspect without suggesting a verdict. Require evidence, a counterexample check and a statement of what remains unknown.

Keep development hooks local to a checkout. Preserve existing client settings and Git LFS hooks. Test a valid change, an invalid one, partial staging and cleanup after failure. Record what the hook can actually observe. A command that opens a document cannot establish that someone understood it.

## External tools

Before proposing an MCP server, identify the operation a local command cannot perform and the smallest set of tools needed. Document who operates the server, where it runs, how credentials are supplied, which inputs leave the machine and how to disconnect. Use a disposable client and synthetic inputs for checks. Test denied access, timeouts and the manual fallback. Do not inherit a server or a trust decision from a different checkout.

## Verify the route

Use the [client checks](../../../.agents/skills/verify-client/SKILL.md) for each affected client. Start fresh with an ordinary task and check which skill, if any, the client chooses. Then invoke the intended skill explicitly and compare its output with the assertions. Report discovery, automatic selection and task completion separately. For a reviewer, repeat with one deliberately missing piece of evidence. A reviewer should identify the gap before reaching a conclusion.
