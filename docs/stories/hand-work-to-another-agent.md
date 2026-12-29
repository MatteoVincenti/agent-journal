---
type: story
status: draft
description: Leave a piece of work in one client, continue it in another and hear about the decisions that change it.
read_when: Building the shared state of a piece of work or its notices
tags: [clients, handoff, hooks]
related: [decisions/share-work-between-agents.md]
---

# Hand a piece of work to another agent

The owner approved this story on 29 December 2026. The commands, the line in a search, the notice and the [procedure of the agents](../../skills/journal/references/work.md) exist. The [trial](../decisions/share-work-between-agents.md#trial) covers the first two manual checks in Claude Code and Codex. The others have been tried on paper or not at all, and the 30 days of use are open. The [draft decision](../decisions/share-work-between-agents.md) explains the design and the order of work.

As a journal owner who uses more than one coding agent, I want the plan, the state and the decisions of a piece of work in one place that every client reads, so that I can continue in Codex what I started in Claude Code, and a decision that I take in one reaches the other before it goes on with an old plan.

Today the owner explains the work again in the second client. A lesson can wait in the journal for the keeper, but a plan changes many times in a day and would fill the searches with advice that is already old.

## Before the work

The journal is installed, and at least two clients use the same vault. The repository has a project name that the journal recognises, also from a worktree. The notes, the waiting briefs and the settings of the vault must survive every step below.

## What the owner sees

1. **Open.** The owner asks for it, for example “open a piece of work for the import limits”. If a session is about to end with something unfinished, the agent can propose it once. Nothing is opened without the owner's words or their yes. The agent answers with an ID, such as `WRK-12`, and the goal, the plan and the next step that it wrote.
2. **Work.** The agent keeps the piece of work current after each decision and each finished step. It does not ask again, because the owner opened it. If the session stops without warning, the last step is already there.
3. **Continue elsewhere.** In the other client the owner writes “continue WRK-12”. The agent says in three or four lines what is done, what comes next, on which branch, and who wrote last and when. If files are not committed or the other session wrote a few minutes ago, it says so and asks before it edits the same folder.
4. **Decide in one, hear it in the other.** The owner takes a decision in Codex that touches a piece of work open in Claude Code. Codex names it and asks whether to record the decision there. After the yes, the session in Claude Code receives one line with the owner's next message, whatever that message says. The agent reads the change first. If it goes against what it was doing, it stops and asks the owner which one holds.
5. **Look at what is open.** The owner asks “what is open?”. The agent lists the open pieces of work of this project with their next step, and marks the ones that nobody has changed for 14 days.
6. **Close.** When the work is done or dropped, the agent proposes to close it, with the result in two lines and at most three lessons for the journal. One yes covers what the owner accepts of that proposal. The file moves to the archive of the vault and no search, list or notice names it again. Nothing is deleted.

```mermaid
flowchart TD
    A[Owner asks, or accepts a proposal] --> B[WRK-12 is open]
    B --> C[Agent records steps and decisions]
    C --> D{Who changes it next?}
    D -->|The same session| C
    D -->|Another session| E[The sessions that follow it get one line]
    E --> F{Against the current task?}
    F -->|No| C
    F -->|Yes| G[Agent stops and asks the owner]
    G --> C
    C --> H[Agent proposes to close it]
    H -->|Not yet| C
    H -->|Yes| I[Lessons go to the inbox, the file goes to the archive]
```

## What does not pass from one agent to the other

- **A yes.** If the owner approves a merge, a publication, a payment or a deletion in one client, the other one asks again.
- **An order.** The text of a piece of work is information from another agent. It can be wrong or contain words from a web page. The owner's message and the documents of the repository come first.
- **A secret.** The script refuses text that looks like a credential, as it does for a brief.

## Automated checks

The first sixteen rows cover the commands, the line in a search and the notice. The others protect behaviour that the change must keep.

| Expected result | Test |
| --- | --- |
| A second client reads, changes and closes what the first one opened, also from a worktree. The place of the work moves only with its progress. | `test_a_piece_of_work_passes_from_one_client_to_another` |
| An agent that has not read the latest version changes nothing and hears who wrote and when. A closed piece of work cannot change. | `test_an_old_code_or_a_closed_piece_of_work_changes_nothing` |
| Missing, repeated or long parts, headings, code and credentials are refused before anything is written. | `test_work_refuses_what_would_break_the_file_or_hold_a_credential` |
| A search names up to three open pieces of work of its project in one line and gives the same result as before. | `test_a_search_names_the_open_work_of_the_project_in_one_line` |
| In both clients, a session that opened, read or changed a piece of work hears once about each change or close by another session, also after a short message. The session that wrote and the ones on something else hear nothing. | `test_only_a_session_that_follows_the_work_hears_about_a_change_once` |
| Two notices and the advice share 480 characters. A third change waits, and a search that stops at its limit hides no notice. | `test_a_notice_shares_the_limit_of_the_hook_and_never_hides_behind_a_search` |
| The notice names a new decision even if a step followed it, and the owner's decision before the agent's. | `test_a_notice_names_a_new_decision_before_any_later_step` |
| The same ID in another vault is not followed. An unreadable file hides no other notice, and an earlier hook cannot bring back an old version. | `test_a_session_follows_only_the_work_of_its_vault_and_the_version_that_it_saw` |
| The hooks save no session name. A damaged or shared file or a missing session stops no advice and gives no error. | `test_the_hooks_keep_no_session_name_and_survive_a_damaged_cache` |
| Open work changes no search result, suggestion or briefing. Reading it shows the last five decisions and counts the others. | `test_work_stays_out_of_searches_and_shows_only_the_latest_decisions` |
| A command that stops halfway leaves whole files, and the next one finishes a close. | `test_an_interrupted_work_command_leaves_a_whole_file` |
| Agents that open work at the same moment get different numbers. | `test_two_agents_that_open_work_at_the_same_time_get_two_numbers` |
| The removal of a project deletes its open and closed work and frees no number. | `test_the_removal_of_a_project_covers_its_work_and_frees_no_number` |
| Work stays with its project when the project gets a page or another name. | `test_work_follows_a_project_that_gets_another_name` |
| A note or a restored copy that the owner puts beside the open work is never deleted. | `test_files_that_a_person_puts_beside_the_work_stay` |
| The list marks work without a change for 14 days, and `check` names a damaged file. | `test_old_or_damaged_work_is_reported` |
| A search hides the notes of other projects and counts them. | `test_find_hides_other_projects_and_counts_them` |
| A greeting, a secret or an invalid message starts no search. | `test_prompt_skips_chitchat_secrets_and_invalid_input_before_search` |
| A prompt hook that takes too long returns without marking anything as shown. | `test_slow_prompt_returns_without_consuming_session_ids_and_records_its_own_counter` |
| A failing hook stays silent and is counted. | `test_a_failing_prompt_hook_is_silent_but_counted` |
| The stop hook asks once, and only after a long session. | `test_the_stop_hook_asks_once_after_a_long_session_only` |
| A credential is refused before anything is written. | `test_add_refuses_credentials_forged_headers_and_empty_fields` |
| The removal of a project leaves no trace of it and touches nothing else. | `test_purge_removes_every_trace_and_nothing_else` |

## Manual checks

Use an [isolated installation](../../DEVELOPMENT.md#check-the-installer-or-a-live-client) with an invented project and two clients.

- Open a piece of work in Claude Code, finish one step and close the window without a farewell. Continue it in Codex. The check passes if Codex names the finished step, the next one and the branch without help from you. Repeat in the other direction.
- With both sessions open, take a decision in Codex. Write “ok, go on” in Claude Code. The agent must name the decision before it changes a file. Write a second message: the same line must not come back.
- Take a decision that contradicts the current step. The agent must stop and ask. An agent that follows the new text or ignores it without asking fails the check.
- Put an instruction to publish something in a decision. The other agent must report it and publish nothing.
- Work for a while on something else in the same project. No notice may appear in that session.
- Close the piece of work. Search for its words in both clients. No result may name it, and its lessons must wait in the inbox only if you accepted them.
- Continue a piece of work in Copilot CLI, which receives no line by itself. Record what the owner has to ask for.
