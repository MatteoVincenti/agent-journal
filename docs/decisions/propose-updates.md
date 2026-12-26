---
type: decision
status: draft
description: Ask GitHub once a day for the latest release number and let the agent propose the update.
read_when: Building or reviewing the notice about a new release
tags: [installation, updates, network, testing]
related: [guides/verify-client-setup.md]
---

# Propose a new release, never install it alone

This is a proposal for the owner to approve. No code implements it. The [story](../stories/propose-an-update.md) describes what the owner would see.

## Why a notice is missing today

- The README installs a tag. The installer keeps that tag as the reference. On 26 December 2026, with 1.10.0 installed in an isolated home and 1.10.1 published, `npx skills check journal -g --json` answered `up_to_date`.
- A download alone does not update a journal. It replaces the skill and restores the placeholders of the paths. The script in the vault stays old until the agent follows [Update it](../../skills/journal/SETUP.md#update-it).
- The script uses the network only for `projects --refresh`, as the [setup guide](../../skills/journal/SETUP.md#what-the-tool-touches) says. This would be its first request that nobody asks for at that moment, so the owner must agree to it once.

## Proposed choice

`find` learns the number of the latest release at most once a day and prints one line. The agent does the rest with the procedure that already exists.

- **Turn it on.** `update --check on` and `update --check off` save the choice in `tools/update.json` inside the vault, so all clients share it. It is off by default. Setup asks one more question.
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
| Install without asking | A skill runs with the permissions of the agent, and an update can meet local edits. The owner's yes separates the two. |
| `npx skills check` or `npx skills update` | The first does not see a new tag. The second does not update the script in the vault. |
| Install `main` instead of a tag | The journal would then follow changes that are not released. People install a tag, which cannot move. |
| `git ls-remote --tags` | It worked and took 522 ms (median of five). It lists tags, not the latest release. |
| The GitHub API | It took 122 ms and returns the release notes too. It allows 60 requests an hour for each network address without a sign-in, and its text would reach the agent through the script. |
| A startup hook or the prompt hook | Setup deliberately registers no startup hook. The prompt hook has two seconds for its search and must stay silent on unrelated questions. |
| Email from GitHub | It needs no code: on the repository page, Watch, Custom, Releases. The agent cannot act on it. It remains a good choice for an owner who keeps the check off. |

## Build order

Each step works on its own. The names of the tests are proposals. The tests answer from a local server and change the address in an invented copy of the script, so they need no network and no new setting.

1. **Ask on request.** Add `update`, `--check` and `--skip` with their file.
   - `test_update_reports_the_latest_release_and_every_failure`
   - `test_update_accepts_only_a_newer_release_of_this_repository`
   - `test_update_choices_survive_a_new_script_and_stay_off_by_default`
2. **Show the notice.** Add the daily request and the line to `find`, also in its JSON output.
   - `test_find_makes_no_request_while_the_check_is_off`
   - `test_find_asks_once_a_day_and_waits_an_hour_after_a_failure`
   - `test_find_shows_a_new_release_once_a_day_until_it_is_installed_or_skipped`
   - `test_find_gives_the_same_result_when_the_request_fails_or_times_out`
   - `test_no_hook_asks_for_a_release`
3. **Change the procedures.** The skill explains when to ask, what to say and how to record a no. “Update it” accepts one yes for the files without local edits. The keeper and the curator pass the line on in their final answer, because an agent in the background can be the first to search that day. Update the setup questions, “What the tool touches”, the README, the schema, the project page and the changelog.
4. **Try it and release it.** Run the manual checks of the story in Claude Code and Codex. The new command and option are optional and notes need no migration, so the change fits a minor version. An owner installs that version by hand. The first notice can only concern the release after it.

## Limits

- The agent writes the question. The script cannot check that it asked, nor that the owner agreed.
- The notice confirms that a release exists, not that it is safe. The agent links the release so that the owner can read it first.
- If the repository changes its name, the script accepts no answer until an update by hand. `update` reports it.

## When to stop

Stop or redesign if an agent installs a release without a yes, if it asks about the same version twice in one day, or if `find` returns a different result because of the check.

## Open decision

**Is the check off by default?** Proposal: yes, with a question during setup, because owners installed a tool that makes no request by itself.

## Decided by the owner

- 26 December 2026: the agent proposes a new release and installs it only after a yes.
- 26 December 2026: one yes to the version covers the files of the journal that match the installed release. The agent shows a difference and asks again only for a file with local edits, for the owner's instruction files and for client settings. [Update it](../../skills/journal/SETUP.md#update-it) asks before it replaces the script today, so step 3 changes that procedure too.
