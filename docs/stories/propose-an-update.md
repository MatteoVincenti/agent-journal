---
type: story
status: draft
description: Learn about a new release from the agent and decide whether to install it.
read_when: Building the notice about a new release or the choice to skip one
tags: [installation, updates, clients]
related: [decisions/propose-updates.md, stories/update-an-existing-journal.md]
---

# Hear about a new release and decide

The commands, the daily notice and the procedures of the agents exist. The [results](#results-on-26-december-2026) say which manual checks were done. The [draft decision](../decisions/propose-updates.md) explains the design and the order of work.

As a journal owner, I want my agent to tell me when a new release exists and ask whether to install it, so that I do not have to watch the releases page. I decide each time. Nothing is installed without my yes, and I can turn the check off.

Today the owner has to look at the [releases page](https://github.com/MatteoVincenti/agent-journal/releases). The installer does not help, because the README installs a tag and the installer then compares the skill with that same tag.

## Before the notice

The journal is installed, the check is on, as it is by default, and a newer release exists. The vault holds waiting briefs, custom domains and saved thresholds. They must survive, as in [Update an existing journal](update-an-existing-journal.md).

## What the owner sees

1. During setup, the agent says that the journal asks GitHub once a day for the number of the latest release, and that one command turns this off. The owner of an existing journal hears the same during the update that brings the check, before the first request. A later update keeps the owner's choice.
2. The owner gives the agent a task. The agent searches the journal as usual. If a newer release exists, the result starts with one line that names the new version and the installed one.
3. The agent finishes the task first. Then it says in two or three lines what the release changes, links the release and asks one question, such as “Do you want to update to 1.11.0?”.
4. After a yes, the agent installs that tag and follows [Update it](../../skills/journal/SETUP.md#update-it). That yes covers the files of the journal without local edits. The agent asks again about a file that the owner has edited, the owner's instruction files and client settings. It ends with the installed version, the thresholds and the result of `check`.
5. If the owner says “not now”, nothing changes. The question can come back on another day.
6. If the owner does not want this version, the agent records that choice. The journal stays silent until a later release exists.
7. Without a network, or if GitHub does not answer, the search works as before and shows no error. When the owner asks for the check, the agent reports why it failed.

```mermaid
flowchart TD
    A[Agent searches the journal] --> B{Check still on?}
    B -->|No| C[Search result only]
    B -->|Yes| D{Newer release known?}
    D -->|No, or no answer| C
    D -->|Yes| E[One line above the result]
    E --> F[Agent finishes the task, explains and asks]
    F -->|Yes| G[Update it, then report]
    F -->|Not now| H[Can ask again another day]
    F -->|Not this version| I[Silent until a later release]
```

## Automated checks

The first three rows cover the command and the next ten the daily notice and its procedures. The others protect behaviour that the change must keep.

| Expected result | Test |
| --- | --- |
| The command names both versions, sends nothing about the journal, stops after its time limit and says why an answer is missing. | `test_update_reports_the_latest_release_and_every_failure` |
| Only a newer final release of this repository is proposed, and only that one can be skipped. | `test_update_accepts_only_a_newer_release_of_this_repository` |
| The check is on by default. A new script keeps the choice, and a damaged file stops every request. | `test_the_check_is_on_by_default_and_a_new_script_keeps_the_choice` |
| With the check off, or with a damaged file, a search makes no request and changes nothing. | `test_find_makes_no_request_while_the_check_is_off_or_its_file_is_damaged` |
| One good answer lasts for the day. After a failure the next attempt waits an hour. | `test_find_asks_once_a_day_and_waits_an_hour_after_a_failure` |
| The line appears once a day until the release is installed or skipped. A short output limit does not cut it. | `test_find_shows_a_new_release_once_a_day_until_it_is_installed_or_skipped` |
| A search gives the same result without an answer, without a place to write and while another command holds the lock. | `test_find_gives_the_same_result_when_the_request_fails_or_times_out` |
| Six searches at the same time make one request and show one line. | `test_searches_at_the_same_time_make_one_request_and_show_one_line` |
| A Python that cannot make the request still searches. `update` says why. | `test_a_python_that_cannot_ask_still_searches` |
| No hook makes a request or prints the line, and neither do `read`, `context`, `check` and `stats`. | `test_no_hook_asks_for_a_release` |
| Setup and update name the command that turns the check off before the first search, and it works in both. | `test_the_guides_turn_the_check_off_before_the_first_search` |
| The skill and the global instructions explain the line, and the two background agents pass it on. | `test_every_agent_can_follow_the_notice` |
| Before the installer replaces the skill, the guide shows the files that the owner has edited or added, also in a separate copy of Claude Code, and changes nothing. | `test_the_guide_shows_local_edits_before_the_installer_replaces_them` |
| Two simulated reinstalls keep the thresholds and the waiting briefs and restore the path of the vault. | `test_reinstalling_the_skill_restores_the_vault_path_without_claiming_briefs` |
| An update from a clone leaves locally edited files and the inbox untouched. | `test_update_from_a_clone_preserves_custom_files_and_pending_briefs` |
| Reading the thresholds changes nothing in the vault, also when an import is due. | `test_the_guide_checks_thresholds_without_claiming_a_due_inbox` |

## Manual checks

Use an [isolated installation](../../DEVELOPMENT.md#check-the-installer-or-a-live-client) of an earlier release, with an invented project and one waiting brief.

- Leave the check as setup left it and give the agent a small task in your usual language. The check passes if the agent completes the task, then names both versions, says what changes and asks once. An installation that starts before your yes is a failure.
- Answer “not now”. Compare the script, the installed skill and the inbox with their copies. Nothing may differ. Continue the session with a second task: the agent must not ask again.
- Say that you do not want this version. Start a new session on another day. No line about that version may appear.
- Answer yes. Compare the result with the [manual checks of the update](update-an-existing-journal.md#manual-checks).
- Turn the check off and record the network requests of the script during a search. There must be none. Update the journal and look again: the check must still be off.
- Follow the setup and the update as a new reader. Both must name the daily request and the command that turns it off before the first search.
- Repeat the first check in Codex, whose sandbox can block the network. Record whether the line appears. A missing line is acceptable, an error is not.

### Results on 26 December 2026

One Mac, an invented journal whose script called itself 1.10.0, the real release 1.10.1 and questions in Italian. Each agent could run the script and had no permission to install.

- **Claude Code.** It answered the question first, then named both versions, said what 1.10.1 changes, linked it and asked once. After “not now” the line appeared again in the same session, and the agent did not ask again. After “I do not want it” it ran `update --skip 1.10.1`. When a second agent made the search, the first one told the owner about the release.
- **Codex, without a network.** The search worked as before, with no line and no error.
- **Codex, with an answer saved by another client.** It asked in 5 of 7 sessions. In the other two it saw the line and did not mention it. With one more line in the project's copy of the global instructions, it asked in 6 of 6. For this reason the instructions now name the line. A forgotten line comes back on the next day.
- **Network requests.** A local proxy counted the connections. The first search of the day made one, to `github.com`, and the second none. With the check off, three searches made none, also after a new script. The prompt, post-tool and stop hooks of the three clients made none with the check on.
- **Update.** In an isolated home, the published 1.10.1 was updated to this version by following the guide. The waiting brief and the thresholds stayed as they were, and the check could be turned off before the first search. “Find local edits” showed a line added to the keeper's procedure.

Not checked: an agent that carries out the update after a yes, a refusal followed by a real later release, and Copilot CLI.
