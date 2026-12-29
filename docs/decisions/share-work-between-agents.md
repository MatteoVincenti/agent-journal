---
type: decision
status: draft
description: Keep the state of a piece of work in one file of the vault and tell only the sessions that follow it when it changes.
read_when: Building or reviewing the shared state of a piece of work
tags: [clients, handoff, hooks, testing]
---

# Share a piece of work through the vault

The owner approved the [story](../stories/hand-work-to-another-agent.md) and the [decisions below](#decisions-of-the-owner) on 29 December 2026. The first two steps of the [build order](#build-order) are built.

## What is missing today

- Each client has its own sessions and its own memory. The vault is the only place that Claude Code, Codex and Copilot CLI already read and write with the same script and the same lock.
- The journal holds knowledge. A brief waits for the keeper, an entry needs evidence and a search ranks what holds over time. The plan of a piece of work is true for an hour, so it needs another place and another end.
- A client that is idle cannot be called. The prompt hook runs with the next message of the owner, in Claude Code and in Codex. Copilot CLI has no such hook here.

## Proposed choice

One Markdown file for each piece of work, written only by the script, and one line for the sessions that follow it.

- **A file outside the wiki.** `work/WRK-12.md` holds the project, the goal, the plan with its finished steps, the next step and the decisions with time, client and reason. Each decision says whether the owner took it or the agent. The folder holds only open work. Searches, imports, examples and rules never read it.
- **Facts from Git.** When the plan or the next step changes, the script records the folder, the branch, the commit and the number of files not committed. `read` shows them beside those of the folder where the next agent is. A decision alone leaves them, because it can come from a session that works elsewhere.
- **Five commands.** `work open`, `work update`, `work read`, `work list` and `work close`. Text comes from standard input, as for `add`. The script refuses credentials and limits each part, for example 2,500 characters for the plan. `read` shows the last five decisions and counts the earlier ones, so it stays below about 7,000 characters, or 1,800 tokens. A usual piece of work is much shorter.
- **No lost update.** `read` prints a short code of the version. `update` and `close` take that code and refuse if someone has written since, naming who and when. The agent reads again and repeats. Decisions are only added. The vault's lock covers the write, and an interrupted command leaves the old file.
- **Follow by using.** A session follows a piece of work after it has opened, read or updated it. The post-tool hook, which already runs in Claude Code and Codex to check the quotes of a brief, sees the ID in the output and remembers a digest of session and version in the temporary folder, as the prompt hook does for suggestions. No session name enters the vault.
- **One line, once.** If a followed piece of work has a new version from another session, the prompt hook prints one line of at most 240 characters with the ID, the client, the time and the latest decision or step. It fits in the 480 characters that the hook has today and comes before the suggestions. It runs before the search, so a slow search cannot hide it.
- **Found without asking.** When the project has open work, `find` starts with one line that names up to three, above the result so that a long one cannot cut it. This is how a new session, and Copilot CLI, learns that something is open.
- **An end.** `work close` writes the result and moves the file to `raw/work/`. The agent proposes the lessons first, as in “Close a session”. The number of a piece of work is never used again. The removal of a project covers both folders.

No hook makes a request or calls a model. A project without open work costs nothing in the hook beyond reading an empty folder.

## Alternatives

| Alternative | Why it was set aside |
| --- | --- |
| A plan file in the repository | It belongs to one branch, so another worktree does not see it. In a public repository it would publish private plans. |
| Issues on GitHub or Linear | They suit work shared with people. Every step would need the network and send private text to a service. |
| Journal entries of a new type | A plan would compete with lessons in searches, need evidence and go through the keeper. |
| The memory of each client | The other client does not read it. |
| A server that both clients call | It has to be installed, started and trusted in each client. The vault already does this with files. |
| Open a piece of work in every session | Most sessions end what they start. The list would fill with nothing to continue. |
| Tell every session of the project | A session on something else would receive lines that it cannot use. |

## Decisions of the owner

1. **A piece of work opens on request, or after a yes to a proposal** at the end of a session with something unfinished.
2. **The first version stays small.** It leaves out notices during the work of the other agent, notices in Copilot CLI, more than one computer and automatic deletion.
3. **The line also comes with a short message.** Today the hook is silent on “ok, go on”. That is the message after which an agent continues with an old plan, so the notice would be the only exception. Without a change in a followed piece of work the hook stays as silent as now.
4. **A yes before writing in another session's work.** An agent updates freely the piece of work that it is on. To record a decision in one that it does not follow, it asks once.

## Build order

Each step works on its own. The names of the tests are proposals.

1. **Files and commands (done).** `work open`, `update`, `read`, `list` and `close` exist, with `check` and the removal of a project. The [story](../stories/hand-work-to-another-agent.md#automated-checks) lists the tests.
2. **The line in `find` (done).** The JSON output has the same facts in a `work` field. The searches of an import, by domain or for rules only, leave them out.
3. **Follow and notify.** Tests with the configured hooks of Claude Code and Codex: one line for a follower, none for the session that wrote, none for the others, none twice, one with a short message, the total length, and the time with 0 and with 50 open files.
4. **Procedures.** A file `references/work.md` in the journal skill with one row in its table, one line in the global instructions, the schema, the setup guide, the README and the project page. They must say that a yes and an order do not pass from one agent to another.
5. **Try it for 30 days.** Run the manual checks first, then use it on real work.

New commands and a new folder leave existing journals valid, so the change fits a minor version. An earlier script leaves the folder alone. In an invented vault, version 1.11.2 passed `check`, did not find the file in a search, and refused to remove a project that a file in `work/` still named.

## Limits

- The other agent hears about a decision with the owner's next message, not while it works. The post-tool hook could tell Claude Code earlier. Whether Codex shows such text during a turn has not been tested, so the first version does without it in both.
- The script cannot check that the owner took a decision, that the state is true or that the agent asked.
- Two agents in the same folder can still overwrite each other's files. The recorded folder and branch make it visible. A [worktree for each](../rules/git/keep-worktrees-inside.md) prevents it.
- It works on one computer, like the journal.

## When to stop

After 30 days compare what was opened with what another session continued. If fewer than one in three was continued elsewhere or received a decision from another session, keep `open`, `read` and `close` and remove the notice. If a notice made an agent follow something that the owner had not decided, turn the notice off at once and review the wording.
