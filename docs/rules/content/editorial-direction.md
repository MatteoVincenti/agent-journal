---
type: rule
status: stable
description: Acceptance criteria for technical copy, examples, help and evidence claims.
read_when: Writing user-facing guidance, messages or release notes
tags: [writing, documentation, evidence]
applies_to: [README.md, DEVELOPMENT.md, CONTRIBUTING.md, skills/journal/SETUP.md]
---

# Let the reader make the next decision

Name the reader and the outcome. A first installation, an update with waiting briefs and a contributor test have different starting states. Give each a visible route. Keep the public instructions usable after the checkout is gone.

## Review a section as a unit

| Question | Pass condition |
| --- | --- |
| What can I do here? | The heading and first sentence identify the task and who performs it. |
| What do I need? | Prerequisites, working directory and file ownership come before the first command that needs them. Define unfamiliar terms where they matter. |
| What will change? | Distinguish files created by an installer, prepared copies, edits that need approval and disposable outputs. Name the affected scope. |
| What proves success? | Give a check and an observable result. State what a silent command, a warning or a partial result means. |
| What if it fails? | Explain what survives, how to recover and when another attempt risks duplicate work. |
| Does the evidence support the claim? | Tie each changing fact to code, a dated source or a reproducible check. Separate a reported result from an independent verification. |

For example, after downloading a skill, tell the reader which copy changed, which script the client will run and which step still connects them. A successful integrity check alone cannot certify this handoff.

## Examples and review

Use invented names and data. Distinguish a placeholder the reader replaces from a literal identifier. Never copy a real prompt, local override, receipt or personal path into a public example. Avoid commands that silently overwrite a file. Show the decision before the write.

Use plain English and specific verbs. Keep command names, field names, exact error messages and deliberate templates intact. Describe the current procedure in the guide. Keep historical versions and the reason for a migration in the changelog or the migration section.

Review headings, captions, links, messages, alternative text and commands with the surrounding block. For a consequential change, give the [copy reviewer](../../../.claude/agents/copy-reviewer.md) the revision and audience. Ask for the failing passage, evidence, consequence and smallest correction. Record unresolved product claims separately from wording preferences.
