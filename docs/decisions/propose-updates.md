---
type: decision
status: draft
description: Ask GitHub once a day for the latest release number and let the agent propose the update.
read_when: Building or reviewing the notice about a new release
tags: [installation, updates, network, testing]
related: [guides/verify-client-setup.md]
---

# Propose a new release, never install it alone

The owner has made the decisions listed at the end. No code implements the proposal yet. The [story](../stories/propose-an-update.md) describes what the owner would see.

## Why a notice is missing today

- The README installs a tag. The installer keeps that tag as the reference. On 26 December 2026, with 1.10.0 installed in an isolated home and 1.10.1 published, `npx skills check journal -g --json` answered `up_to_date`.
- A download alone does not update a journal. It replaces the skill and restores the placeholders of the paths. The script in the vault stays old until the agent follows [Update it](../../skills/journal/SETUP.md#update-it).
- The script uses the network only for `projects --refresh`, as the [setup guide](../../skills/journal/SETUP.md#what-the-tool-touches) says. This would be its first request that nobody asks for at that moment, so the owner must hear about it before it happens and be able to turn it off.

## Proposed choice

`find` learns the number of the latest release at most once a day and prints one line. The agent does the rest with the procedure that already exists.

- **On by default, off with one command.** `update --check off` and `update --check on` save the choice in `tools/update.json` inside the vault, so all clients share it and an update keeps it. Setup and “Update it” tell the owner about the daily request and name the command before the first search with the new script. If the file cannot be read, the script makes no request.
- **Ask for the number.** The script requests `https://github.com/MatteoVincenti/agent-journal/releases/latest` without following the redirect. GitHub answers with the address of the latest release, which leaves out drafts and pre-releases. The script accepts only this repository and three numbers. No other text from the network reaches the agent. The limit is two seconds.
- **Ask rarely.** A successful answer lasts until the next day. A failed attempt waits one hour, because a client whose sandbox blocks the network must not use up the attempt of the others. The script saves the attempt before the request. If it cannot write to the vault, it makes no request.
- **Show it once a day.** `find` puts `Update available: 1.11.0 (installed 1.10.1). Finish the task, then ask the owner.` above the result, also from an answer that another client saved. The script compares the number with its own `VERSION`, so an interrupted update keeps the notice.
- **Respect a no.** `update --skip 1.11.0` hides that version. A later release shows the line again.
- **Ask on request.** `update` alone asks now and prints the installed version, the latest one, the choice and the time of the last answer. Only this command reports a network error.

The request holds no project, note, path, user name or installed version. GitHub receives the network address of the computer, as for any visit to the page. The prompt, post-tool and stop hooks make no request and print no notice, so their time limits stay as they are.

On 26 December 2026 the request took 149 ms (median of five, maximum 318 ms) from one Mac on one network. It also worked with the Python 3.9.6 of macOS. Other Python installations can lack certificates. Then the daily check stays silent and `update` shows the error.

## Alternatives

| Alternative | Why it was set aside |
| --- | --- |
| Off by default, with a question during setup | It asks for consent before the first request. An owner who never turns it on would not hear about a release. The owner of the project chose the check on for everyone. |
| Install without asking | A skill runs with the permissions of the agent, and an update can meet local edits. The owner's yes separates the two. |
| `npx skills check` or `npx skills update` | The first does not see a new tag. The second does not update the script in the vault. |
| Install `main` instead of a tag | The journal would then follow changes that are not released. People install a tag, which cannot move. |
| `git ls-remote --tags` | It worked and took 522 ms (median of five). It lists tags, not the latest release. |
| The GitHub API | It took 122 ms and returns the release notes too. It allows 60 requests an hour for each network address without a sign-in, and its text would reach the agent through the script. |
| A startup hook or the prompt hook | Setup deliberately registers no startup hook. The prompt hook has two seconds for its search and must stay silent on unrelated questions. |
| Email from GitHub | It needs no code: on the repository page, Watch, Custom, Releases. The agent cannot act on it. It remains a good choice for an owner who keeps the check off. |

## Build order

Each step works on its own. The names of the tests are proposals. The tests answer from a local server and change the address in an invented copy of the script, so they need no network and no new setting. All other tests turn the check off in their invented journal. Without that, each test that runs `find` could contact GitHub.

1. **Ask on request.** Add `update`, `--check` and `--skip` with their file.
   - `test_update_reports_the_latest_release_and_every_failure`
   - `test_update_accepts_only_a_newer_release_of_this_repository`
   - `test_the_check_is_on_by_default_and_a_new_script_keeps_the_choice`
2. **Show the notice.** Add the daily request and the line to `find`, also in its JSON output.
   - `test_find_makes_no_request_while_the_check_is_off_or_its_file_is_damaged`
   - `test_find_asks_once_a_day_and_waits_an_hour_after_a_failure`
   - `test_find_shows_a_new_release_once_a_day_until_it_is_installed_or_skipped`
   - `test_find_gives_the_same_result_when_the_request_fails_or_times_out`
   - `test_no_hook_asks_for_a_release`
3. **Change the procedures.** The skill explains when to ask, what to say and how to record a no. “Update it” accepts one yes for the files without local edits. The keeper and the curator pass the line on in their final answer, because an agent in the background can be the first to search that day. State the daily request, what GitHub receives and the command that turns it off in the setup guide, “What the tool touches”, the README, the project page, the changelog and the release notes. Update the schema too.
4. **Try it and release it.** Run the manual checks of the story in Claude Code and Codex. Existing commands keep their meaning and notes need no migration, so the change fits a minor version. The daily request is new behaviour for everyone, so the changelog and the release notes name it first. An owner installs that version by hand. The first notice can only concern the release after it.

## Limits

- The agent writes the question. The script cannot check that it asked, nor that the owner agreed.
- The notice confirms that a release exists, not that it is safe. The agent links the release so that the owner can read it first.
- If the repository changes its name, the script accepts no answer until an update by hand. `update` reports it.

## When to stop

Stop or redesign if an agent installs a release without a yes, if it asks about the same version twice in one day, if `find` returns a different result because of the check, or if a request leaves after the owner turned it off.

## Decided by the owner

- 26 December 2026: the agent proposes a new release and installs it only after a yes.
- 26 December 2026: one yes to the version covers the files of the journal that match the installed release. The agent shows a difference and asks again only for a file with local edits, for the owner's instruction files and for client settings. [Update it](../../skills/journal/SETUP.md#update-it) asks before it replaces the script today, so step 3 changes that procedure too.
- 26 December 2026: the check is on by default, in new and in existing journals. One command turns it off.
