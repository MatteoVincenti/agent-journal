---
type: rule
status: stable
read_when: Creating or changing contributor skills, reviewers or hooks
applies_to: [.agents/skills/**, .claude/agents/**, .codex/agents/**, .githooks/**]
---

# Give each procedure one home

Keep lasting knowledge in a mapped document. Use a skill for a repeated task with several decisions, a separate agent for independent judgement and a script for a deterministic check. A hook should invoke a tested command. Review the [workflow rule](../workflows/propose-and-write-workflows.md) before adding automation.

## Skills

Check the current [Codex](https://developers.openai.com/codex/skills) and [Claude Code](https://code.claude.com/docs/en/skills) instructions before changing discovery. Put the procedure in `.agents/skills/<verb-object>/SKILL.md` and link `.claude/skills/<verb-object>` to it. Match the directory name in the header. State when to use the skill and what to skip in a single description of up to 1,024 characters. Set `internal: "true"` under `metadata`. Keep the body under 500 words. Link rules at the step where they apply. Finish with a check, how to recover and what to report.

Put representative requests, expected outcomes and verifiable assertions in `evals/evals.json` beside each skill. Include a request that should leave files untouched and one with an easy-to-miss constraint. Test in isolation. [Repository tests](../../../tests/test_repository.py) verify the structure. Evaluate actual routing and behaviour separately. Repeat [installer discovery](../../../DEVELOPMENT.md#check-the-installer-or-a-live-client) after any change to skill locations or headers.

## Agents and hooks

Keep reviewer instructions in `.claude/agents/<role>.md`. Point the matching `.codex/agents/<role>.toml` at that procedure. Check the current [Claude Code](https://code.claude.com/docs/en/sub-agents) and [Codex](https://developers.openai.com/codex/subagents) formats and effective permissions. Give a reviewer the purpose and the complete material to inspect without suggesting a verdict. Require evidence, a counterexample check and a statement of what remains unknown.

Keep development hooks local to a checkout. Preserve existing client settings and Git LFS hooks. Test a valid change, an invalid one, partial staging and cleanup after failure. Record what the hook can actually observe. A command that opens a document cannot establish that someone understood it.
