# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.17.2] - 2027-01-02

### Changed

- The prompt hook reuses calculations across notes in the same search. It keeps the same time limits and discards the question after the search.

## [1.17.1] - 2027-01-02

### Fixed

- The prompt hook can retry a slow Git lookup once within its one-second limit. If project detection still times out, the hook skips suggestions for that question. You can ask again.
- The [project page](https://matteovincenti.github.io/agent-journal/) warns before the installer replaces local skill files. Copy feedback follows the current command. Installation instructions and examples stay readable if the script fails to load.

## [1.17.0] - 2027-01-02

### Changed

- When a question omits a tool name, the [prompt hook](README.md#how-examples-recognise-your-own-wording) can suggest one verified entry for the current project. A conditional label tells the agent which tool to check.

## [1.16.0] - 2027-01-01

### Changed

- [Review questions](README.md#choose-what-to-check-next) now count Observed owner choices separately when a repeat observation or a tool check date is all that is missing. Use `review --questions --owner-decisions` to see them. Conflicts and evidence warnings remain in the main list.

## [1.15.0] - 2027-01-01

### Added

- [Review questions](README.md#choose-what-to-check-next) can be read one page at a time or exported in full with `review --questions --all --json`.
- The same report can now flag opposing English instructions inside longer paragraphs and Markdown lists. It shows how many entries it could compare.
- [`review --applications`](README.md#review-the-evidence) groups reported successes and failures by note and evidence date. It links each outcome to its receipt and flags possible confirmations for manual review.

## [1.14.0] - 2026-12-31

### Added

- A [Research brief](README.md#reuse-a-conclusion) can preserve a conclusion from several notes. The journal tracks the source versions and warns when the conclusion needs review.
- Entries can name the advice they replace, contradict or depend on. `read` follows explicit replacements.
- [`review --questions`](README.md#choose-what-to-check-next) suggests checks for possible contradictions and gaps in the evidence without changing the journal.

## [1.13.1] - 2026-12-31

### Changed

- The project page now includes OpenCode in both installation selectors, the agent comparison and the drawings. An interactive example shows how to continue a task in OpenCode after saving it in Codex.

### Fixed

- Opening a Consolidated entry with `read` now points only to approved rules with valid sources and unambiguous IDs. If none qualify, the entry appears as history only. Opening a rule directly shows the guideline's scope and warns when a source is missing or ineligible.

## [1.13.0] - 2026-12-31

### Added

- OpenCode CLI can load the shared skill. The optional [OpenCode plugin](skills/journal/SETUP.md#opencode) suggests notes and reports changes to shared work. It uses the current model context to check quotes and remind the agent to propose briefs without starting another turn. On OpenCode 2 it checks only results it saw complete during the current turn. We tested OpenCode CLI 2.7.0 and 1.19.6 on Linux with a simulated provider.
- The project page links to the OpenCode setup and explains when to enable the plugin.

### Changed

- The author's name on the project page now links directly to his English profile. The page and the source code identify the same author in the structured data.

Existing journals need no migration. To enable the plugin, update the vault script and follow [OpenCode setup](skills/journal/SETUP.md#opencode).

## [1.12.0] - 2026-12-29

### Added

- `journal.py work` keeps the goal, the plan, the next step and the decisions of a piece of work in one file of the vault, so that an agent in another client can continue it. It has `open`, `update`, `read`, `list` and `close`. An agent that has not read the latest change cannot overwrite it. `check` and the removal of a project cover these files, and searches for advice never read them.
- `find` names the open work of the project in one line above its result.
- When another session changes or closes work that a session follows, the prompt hook of Claude Code and Codex names the change once, also after a short message. The notice and the suggestions share the limit of 480 characters.
- The skill says when to propose a piece of work, how to keep it current and what to do when it changes. A yes given in one session does not count in another. The stop hook also asks about unfinished work. To make agents more reliable at this, replace the journal section in your global instruction files.

Existing journals need no migration.

## [1.11.2] - 2026-12-29

### Changed

- The skill that agents load is about a third of its former length. `SKILL.md` keeps what most sessions need: search, reading, briefs and the end of a session. Corrections, imports, rule approvals, releases, evidence checks, translations, new skills and deleted projects each have a file in `references/`, which the agent opens when the case comes up. The procedures are the same, with one step added: after your choices in the removal of a project, the agent repeats the dry run and shows you the new list. Clients load the skill again after they summarise a long conversation, so a shorter file leaves more room for the work.
- The README, project page and link previews now show a stack of approved rules with a yellow cover. The same symbol appears in the browser tab and on the phone home screen.
- In the checkout, each contributor skill now holds the guides, templates and examples of its task, and `docs` keeps what several tasks share. Design a logo, publish the page, test search, verify a client and update the third-party skills are skills of their own. The installer still offers only `journal`.
- The project page has more to try. A switch shows what the other agents find with and without the journal, the visitor can answer the agents, and the prompt for the setup takes the chosen thresholds. It also answers eight common questions, which `llms.txt` repeats. The opening has more space, and the visitor chooses one agent or all three to get the right command. The installed skill does not change.
- The install command in the README also names GitHub Copilot CLI. The files go to the same folders as before.

## [1.11.1] - 2026-12-26

### Fixed

- `new` stopped with a Python error when its input was valid JSON but not an object, such as an entry inside a list. It now refuses the input and says what to send.
- `vocabulary --save` no longer names ordinary words, such as “how” or “per”, among the words that count against the advice. In a comparison on invented questions, using them in more examples changed no answer. A word is ordinary when at least three of the 48 everyday messages contain it.

## [1.11.0] - 2026-12-26

### Added

- Once a day, the first `find` asks GitHub for the number of the latest release. When a newer one exists, the result starts with one line that names it. This is on in new and existing journals. Turn it off with `journal.py update --check off`. The request holds no project, note, path or installed version. GitHub receives the network address of the computer. No hook makes a request.
- `journal.py update` asks at once and compares the latest release with the installed script. It installs nothing. `update --skip VERSION` records that you do not want that release.
- The skill has a procedure for a new release. The agent finishes your task, says what the release changes and asks once. The keeper and the curator pass the line on. To make the agent more reliable at this, replace the journal section in your global instruction files.
- “Find local edits” in the setup guide compares the installed script and skill with their release before the installer replaces the skill folder.

### Changed

- One yes to a version covers the script and the skill files without local edits. The agent still shows the differences and asks for edited files, for your global instruction files and for client settings.

## [1.10.1] - 2026-12-26

### Changed

- The word in the project logo is thinner and centred on the symbol, in the README and in its versions for dark and coloured backgrounds. The symbol is unchanged.
- Contributor documentation now covers GitHub Pages limits, publishing, search and shared links, page styles and browser tests. The checkout includes pinned Modern Web Guidance and Playwright skills, and `scripts/check_page.py` compares the facts on a project page with the repository. None of this is installed with the skill.
- The source of a project page, its browser tests and a CI job that runs them in Chrome are in `site/`. A merge that changes the page publishes it at <https://matteovincenti.github.io/agent-journal/>, and the README links to it. The page is not part of the installed skill.
- The project page grows with the window on screens larger than 2560 by 1440, gives each control 44 pixels on touch screens of any width, and no longer scrolls sideways or cuts a label at some widths. Its sitemap gives the date of the release.

### Removed

- The checkout no longer includes the `ui-styling`, `slides` and `banner-design` procedures for contributors, with their fonts. Nothing in this repository used them, and the installed skill never contained them.

### Fixed

- When a file cannot be written, `new`, `consolidate`, `domain` and `links --write` leave every note as it was. Before, `new` could save an entry without its pages, and repeating the command added a second copy. If this happened to you, `check` lists the two entries under `duplicate`.
- The skill says that Claude Code finds a generated skill only through a link in `~/.claude/skills/`.
- The keeper's procedure lists the `CORRECTION:` line in its final answer, so the agent can always report the entry of a correction.
- The setup guide names the temporary files that can remain after a removal, and says that the prompt hook compares a question with the keeper's examples first. The schema no longer describes diagrams, log lines and fields that the tool does not use.

## [1.10.0] - 2026-12-25

### Added

- The agent tells you when a note or rule shaped its answer. A last line that starts with “Journal:” gives the ID, what the agent took from it and why it fits. To get this, replace the journal section in your global instruction files.

## [1.9.0] - 2026-12-25

### Added

- `add --correction` records a brief as the owner's word. After import, the prompt hook can suggest the entry in the same project for 30 days before anyone verifies it, marked “owner said, not verified”. It does so only when Verified entries and Approved rules give no suggestion. Existing notes need no change.
- The skill has a procedure for corrections. When you correct the agent, it fixes the work, proposes one brief and, after your yes, has the keeper import it at once. The keeper creates one entry for that project and reports what contradicts it.
- `find` and `read` show the date of a correction that is not verified. `find --json` returns it as `owner_said`.

### Changed

- The instructions tell the agent to search the journal also for a short question about a tool, an error, a behaviour or a setting, even when it thinks it knows the answer, and to read a fitting suggestion of the prompt hook before it answers. Before, it often answered from memory. To get this, replace the journal section in your clients' instruction files as described in the setup guide.
- When an owner's correction contradicts an Approved rule, the curator leaves the rule in force and proposes the change. An edited rule would stop appearing before the owner approves the new text.

## [1.8.0] - 2026-12-25

### Added

- `claim --receipt ID` claims one waiting brief and leaves the others in the inbox, in the same order. The keeper imports it without the pending suggestions and earlier items of a regular import. If the command is interrupted, run it again. It never loses the brief or claims it twice.
- The README opens with the project logo, in a version for light and one for dark themes.

### Changed

- The keeper writes half of the example requests in the plainest words and covers the requests that start a task when the advice is a decision or a preference. Before, it changed the words in every example, so the ordinary name of the subject often appeared only in the nearby requests and counted against the advice.
- Advice that names a tool needs a slightly lower score to be suggested when the question names that tool. Advice without a tool keeps its limit. Items reviewed by an earlier release keep their examples. To rewrite them, ask the keeper for “Vocabulary only, revise existing vocabulary” with their IDs.
- The keeper records files and commands that belong to one tool, such as `dockerfile`, among its names. A question that says only "Dockerfile" can then reach advice about Docker.
- `vocabulary --save` names the words that count against the advice, so the keeper can correct the examples it has just written.

### Fixed

- `vocabulary --save` accepts a review in the form that `--revise` returns. Before, it refused the `tools` field that the script had added itself.
- One note that cannot be read, such as a link without its file, no longer stops `find`, `read`, `context` and the prompt hook for the whole journal. They skip it. The commands name it on standard error and `check` reports it as `unreadable`. Commands that write notes still stop, so they cannot reuse its ID.
- The prompt hook, `find` and `context` work when the session's folder has been deleted, such as a removed worktree. They use only the advice shared by all projects. Before, the hook stayed silent for the rest of the session.
- An error inside the prompt hook leaves a count, `prompt_error` in `stats`. Before, a broken hook looked the same as a question without a match. The count holds no text.
- Hidden files that editors and sync clients leave beside the notes are no longer read as notes.
- `find`, `add` and `context` report an import that stopped more than an hour ago. Before, its briefs stayed out of sight until another import was due.

## [1.7.0] - 2026-12-25

### Added

- `stats --notes` shows how often each note was suggested by the prompt hook and opened by an agent, and whether briefs report that it held or failed. For this the journal now records the date, the action and the note ID in `tools/note-use.tsv` inside the vault. It records no question, project name or session ID. `stats --notes --log off` stops the recording for every client. A confirmed project purge removes the rows of the deleted entries.
- `read --uncounted` leaves a read out of that report. The keeper uses it during an import.

## [1.6.2] - 2026-12-25

### Fixed

- The keeper adds ordinary requests with the same everyday nouns to the nearby requests of advice that names no tool. Before, a note about several repositories could appear for an unrelated question about a projects folder. To correct an existing item, ask the keeper for “Vocabulary only, revise existing vocabulary” with its ID.

## [1.6.1] - 2026-12-25

### Fixed

- After a successful rule approval, the journal skill sends the selected versions to the keeper for vocabulary review in the vault's languages. Interrupted reviews can resume by ID without importing briefs or repeating the approval.
- Prompt suggestions filter out short matches that only repeat a reviewed subject and isolated fragments of a task in an unrelated request. Manual search stays available.
- The prompt hook recognises questions in the user's own words. For each item and language the keeper writes example requests, nearby requests that need other advice, expressions of the symptom and other names of the tool. A small classifier in the script compares a question with them, in any language or script. It uses the standard library, calls no language model and stores no question. It compares word parts, not meaning: it still misses some descriptions and can suggest an item for a nearby request. Earlier expressions keep working until the regular import adds examples, up to 20 items at a time.
- Vocabulary validation names the text it refuses. A project or folder with a one-letter name no longer makes words such as the Italian “a” private.
- The keeper can record indirect descriptions for tool-specific advice. When ordinary search is silent, the prompt hook checks each combination separately and requires a complete subject and outcome in the same sentence. Existing reviews need no migration.

### Changed

- The prompt hook starts faster. Setup now writes a hook command that lets Python reuse a compiled copy of the script from `tools/__pycache__`. Existing hook commands keep working. To adopt the new one, replace the command as described in [the hook setup](skills/journal/SETUP.md#hooks-the-loop-without-relying-on-memory). Codex asks for approval of the changed command.
- The hook loads fewer modules and builds the options of the requested command only.
- `links` and `check` take time in proportion to the number of notes. Before, adding missing entries to a large domain or topic page slowed down with the square of its size.

## [1.6.0] - 2026-12-24

Existing journals need no note migration or forced import. Use [Update it](skills/journal/SETUP.md#update-it) to move any thresholds previously edited in the script to the vault once.

### Added

- `thresholds` saves import and consolidation limits in the vault across skill and script updates. It shows saved and effective values, supports partial changes and reset, and keeps environment overrides local to the process.
- `review --impact` shows which eligible shared rules cite evidence that needs another check. It keeps existing approvals and retrieval decisions intact. The optional JSON view has its own schema version.
- The update guide includes a checklist for distinguishing an incomplete installation from a supported configuration or an unverified client.

### Fixed

- Setup reports a separate Claude skill folder, a broken link or a link to the wrong directory without writing through it.
- `check` reports `ambiguous-id` when a guideline rule and an entry share an identifier.

### Changed

- Contributor documentation now links tasks to prerequisites and checks. Run `python3 scripts/docs.py --for PATH` to find the reading order. The checkout includes optional design tools and independent copy and page review procedures. Web frameworks and browser test tools stay with the projects that use them.
- The README now explains the journal workflow entirely in text.
- The install command explicitly selects `journal`. Development skills and the code reviewer stay in the repository.

## [1.5.0] - 2026-12-24

Existing journals need no migration or vocabulary rebuild. Follow [Update it](skills/journal/SETUP.md#update-it) to update the vault script and keep local settings.

### Changed

- The update guide checks both installed versions, shared skill paths and leftover files before cleanup.

### Fixed

- A longer question can match a reviewed topic and outcome even when their words are separated. The prompt hook checks whether direct hits on a reviewed item support the task and withholds tied alternatives. Tool and project limits still apply.

## [1.4.0] - 2026-12-23

Existing journals need no migration. Follow [Update it](skills/journal/SETUP.md#update-it) to preserve local thresholds and vocabulary.

### Changed

- The prompt hook reuses eligible fields in an optional, owner-only vault cache. It checks project scope and source changes on every search and bounds Git lookups. A confirmed purge removes the cache.
- Two independent parts of reviewed expressions can recover longer compounds and unsegmented text. A shared subject word cannot establish a recurring task clue.
- The prompt hook recognizes open, hyphenated and closed compounds, tools at the start of hyphenated words and short paraphrases of reviewed expressions. Exact wording wins. Partial matches need an applicable tool and independent supporting words.
- The README explains how to set import and consolidation thresholds. The update guide shows how to verify them in each client and preserve local edits when replacing the vault script.

### Added

- `vocabulary --coverage` reports pending work, deliberate skips and current reviews per language. The keeper can work through a backlog between imports on request.
- `review --receipt ID --transcript PATH` checks earlier tool output against the original receipt without changing the saved brief. An optional `Command:` line separates commands from quoted evidence.
- `vocabulary ID --revise` lets the keeper inspect and correct overly broad task expressions without overwriting a concurrent review.
- The keeper reviews up to 20 older eligible entries or Approved rules at each import. `vocabulary` lists outstanding work by language and revision. `vocabulary --save` checks a batch before saving it in the local dictionary.
- The keeper generates multilingual synonyms, compound expressions and word forms during import. `synonyms --languages` shows the vault preferences. `synonyms --entry ID --add` checks new vocabulary against an eligible entry.
- Search recognizes expressions of up to six parts. When no stronger match exists, a reviewed expression can match an entire compound keyword in the prompt hook.

### Fixed

- A common phrase alone no longer identifies unscoped advice when a tool or a more specific subject is present. Comparisons can match across clauses when three concepts also occur in the advice.
- The prompt hook checks terms before expensive scope comparisons, reuses word forms and stops searches after two seconds. Interrupted searches leave session IDs untouched and have a separate counter.
- Quote checks recognize nested tool output, additional quotation marks, equivalent Unicode composition and terminal colors.
- The prompt hook checks whether multiple rules for the same tool share all recognized clues. An isolated word from a longer task expression can no longer turn a repeated environment label into evidence for that task.
- Prompt suggestions filter scattered word pairs in entries and repeated setup details in rules. When ordinary matches fail, a named tool, a whole topic word and two independent task clues can recover related spellings from a single vocabulary review.
- Prompt suggestions check tool conditions before titles and distinguish a task from platform details and common words. Rules citing the same evidence compete on their own titles and instructions before either suggestion is shown.
- The hook skips incidental pairs in longer questions and checks the instructions of rules that match the same title concepts and cite the same evidence.
- Prompt matching recognizes versioned tool labels with build details. Independent expressions for a topic and a task can identify advice in any reviewed language. A weaker citation can no longer repeat the same evidence as a direct title match.
- `find` recognizes a known expression after an elided prefix with either a straight or curly apostrophe.
- Prompt suggestions check the tool named in the question against each entry or rule's scope before ranking. They skip ambiguous compound matches and incidental pairs of words in cited sources. Manual search remains available across tools.
- The keeper can distinguish tasks that share a tool and topic with `synonyms --entry ID --set-operation`. The hook checks these expressions before ranking and resolving ties. Manual search is unchanged.
- In longer questions the hook filters scattered pairs of words and common terms that miss a rarer subject. It recognizes reordered task descriptions, short insertions and a complete operation with independent evidence from part of a reviewed topic.

## [1.3.0] - 2026-12-22

### Added

- The keeper registers a domain when no existing one fits a finding. `journal.py domain` adds its schema row and hub. Keeper imports use `new --require-domain` to prevent unclassified entries. Existing journals need no migration.

## [1.2.0] - 2026-12-22

This version includes the changes from the [first release candidate](#120-rc1---2026-12-19) below. Existing notes and briefs need no migration.

### Changed

- The keeper checks each complete spelling, including changes to accents and stems, before recording a family of inflections.
- The journal waits for a question. Setup omits startup hooks for all three clients. Older `hook session-start` commands stay silent. Request the project briefing with `journal.py context`.
- Prompt matching uses local synonyms, counts aliases once and favors the best coverage of the question. A short character budget can still fit a reference to the top result.

### Fixed

- `find` and the prompt hook separate Latin tool names and diagnostic codes from adjoining text in other scripts. A tool name followed by a Japanese particle could previously disappear from search.
- The prompt hook ignores incidental matches on domain suffixes in URLs and hostnames with subdomains. A common word in a question could otherwise promote advice about a different tool.
- When notes match the same number of distinct query concepts, `find` and the prompt hook now favor matches in the title and the entry summary or rule’s `Do` line. Repeated mentions in the text or sources used to push less relevant notes ahead.
- `read` now checks translation suggestions against all eligible IDs in the call. Previously it silently skipped every suggestion when the agent opened several notes together.
- The quote check now distinguishes a missing comparison from zero matches. `review` reports recent skip reasons, including multiple receipts in one shell result.
- Simultaneous prompt hooks retry a busy cache lock briefly so that a short write by another session no longer causes repeated suggestions.
- The update guide explains how to finish an update after `npx` replaces the skill. Setup restores the vault path in the skill and both procedures, refreshes the client profiles and checks the version of the script in the vault.
- The manual briefing now gives the newest verified project entry room before global rules fill the character budget. On the same date, higher entry numbers come first.
- The post-tool hook reads JSON-encoded shell results in Codex and checks the exit status. When Copilot CLI supplies only a session ID, it checks that session's local event log. Reading the setup guide's example output no longer suppresses the stop reminder.
- Copilot CLI can send a hook before earlier tool results reach disk. The journal now waits up to one second for the matching event before reporting missing quotes or requesting a follow-up.
- The generated Codex and Copilot CLI configurations limit the post-tool hook to shell commands so that other tool calls skip Python startup.
- A delayed post-tool event could mark a different brief and count assistant text as evidence. New briefs have unique receipts. The hook checks recognized tool output only. Quote counts alone no longer qualify a rule.
- The stop hook now distinguishes tool results from examples in instructions. The briefing keeps rule conditions and respects the character budget. Text limits include the truncation notice.
- Known remote conflicts no longer expose a project with the same folder name. Consolidation checks the full source link on the Sources line and requires cross-project eligibility. Invalid sources stay out of automatic results.
- Waiting briefs now use synonyms, coverage ranking and the requested limit. Rule-only and domain filters skip unclassified briefs. Setup distinguishes legacy, installed and new journals and isolates the demo from vault overrides.

### Added

- `approvals` preserves unchanged rules and shows the owner a diff for each new or changed rule before selective approval.
- `archive --decisions` records the keeper's reason and destination for each brief. `decisions` reads the record without changing archived briefs.
- `read --language` lets the agent send a short language code with generic translation suggestions. The keeper can choose inflections for that language without receiving the question. Existing suggestions and dictionaries still work.
- The keeper can record common inflections with `synonyms --forms` when accepting a translation or extending an existing group. Both prompt suggestions and `find` recognize the forms as one concept and skip duplicate proposals.
- Agents can suggest generic equivalents from questions in any language during a normal `read`. The keeper reviews them with `synonyms` at the next import. Only accepted terms affect searches. Prompt matching now handles combining marks and known words in scripts without spaces.
- Codex and Claude Code can look up a question locally with `UserPromptSubmit`. The hook skips casual replies and suggests at most two new matches within 480 characters. `stats` reports the number of searches and the size of the extra context.
- `review` reports quote checks, missing results, applications of advice and entries to recheck for the selected project. It counts each receipt once, separates older briefs without IDs and shows anonymous search and retry totals across the vault. Use `--json`, `--project` or `--tool "NAME=VERSION"` without writing to the journal.
- Entries can set an inclusive `valid_until` date. The briefing skips expired entries and rules that cite them. `find` and `read` warn about expired or malformed dates. The keeper sends suspended rules to the curator for review.
- The skill now calls for one `add` per shell tool call so the hook can identify the brief unambiguously.
- `find --retry` marks a reformulated search. Local `stats` separates retries, counts pending hits and reports p95 processing time and estimated output tokens. Existing usage logs remain readable.

## [1.2.0-rc.1] - 2026-12-19

This test build ran on the development branch without a published tag. Version 1.2.0 replaces its automatic startup briefing with search on demand.

### Changed

- The keeper and the curator may use web search and MCP tools, but only to check whether a claim is outdated or has a better known solution: at most 3 lookups per import and 5 per curator run, with generic technical words and no private detail in a query. A lookup never creates a note, and a better way found on the web stays Unverified until a session proves it. The agent files no longer restrict the tools, so each client gives its own.

- The curator no longer lets the newer claim win a contradiction by date. It first finds why two notes disagree and settles it by the cause: different conditions (both hold, each narrowed), the same finding in other words (merged), one of them wrong (corrected, kept as outdated), or unclear (asked to the owner).
- Rules are for knowledge that holds across projects; the curator now says so, and why.
- The lines for the global instruction files are a short core of about 150 tokens instead of 400: where the journal is, `find` before a task, the skill for recording, and notes as evidence. The hooks, the tool's own messages and the skill say the rest.

### Added

- `journal.py context` prints a short briefing for the current project: the Approved rules with the most evidence (Draft rules stay out) and the newest verified notes, under a character limit.
- `journal.py hook session-start` and `hook stop`, with `--client claude|codex|copilot`. At start the hook prints the briefing; at stop it asks once per long session, that recorded no brief, to close the session; `JOURNAL_RETRO_LINES` sets how long a long session is. Both are silent on any error, and `JOURNAL_HOOK=off` turns them off.
- Hook files for Claude Code, Codex and GitHub Copilot CLI. Step 4 of the setup guide writes them and step 5 installs them after the user agrees, without changing a file that exists.
- "The loop" and "Close a session" in the skill: a session proposes at most three briefs and records them after the owner's yes. Zero briefs is a valid answer.
- "Evolve a skill": when Approved rules describe a recurring procedure, the curator proposes a skill with an `EVOLVE:` line. The session explains the skill to the owner and generates it only after a yes, never over an existing one.
- `add --model` (optional) records the model that wrote a brief, as the client names it, and the keeper copies it to the entry as `models`. The author stays the product.
- Knowledge that holds in two or more projects is found and offered for promotion. The keeper adds a second project to an existing entry instead of copying it, and keeps different choices in different projects apart. `stats` prints a `PROMOTE:` line, and the session asks the owner whether each note holds for all projects, for one technology, or only for those projects.
- `confirmed` counts the dates on which an entry was applied and held; `find` shows it as "held Nx". At the second confirmation of an Observed entry the keeper spends one web lookup: a reliable source makes it Verified, an outdated one corrects it, nothing found leaves it Observed with its count. A correction of What to do resets the count.
- `synonyms.md`: groups of words that mean the same in a search. `find` matches a query word, or a pair of words, against any word of its group, so "package manager" finds a note about pnpm. The keeper adds a group when a brief and a note name the same thing in other words, and writes the category and common synonyms into `keywords`. A test journal of 10,000 entries found 20 of 20 planted notes with their own words and 6 of 20 with other words before this change.
- `find` shows the notes that match every word of the query first, and leaves out partial matches when there is at least one; otherwise it marks them "partial: k of n words". An agent no longer spends tokens on five results that share two common words with its question.
- `JOURNAL_IMPORT_BRIEFS` and `JOURNAL_IMPORT_HOURS` change when an import is due (40 briefs or 72 hours by default), and `JOURNAL_CONSOLIDATE_ENTRIES` when a domain is due for the curator (20 entries by default).
- A defence against hallucinated briefs, with no extra tokens. `journal.py hook post-tool` runs after `add`, looks for the commands and output that the Evidence quotes in the session transcript, and writes `Grounding: k of n` into the brief; in Claude Code it also tells the agent what it did not find. `add` refuses a brief that writes its own Grounding line. The keeper marks claims on missing items Unverified, and the curator builds no rule on one source alone.
- `Applied: <ID> held` or `Applied: <ID> failed: <why>` lines in a brief. The keeper confirms an entry that holds and raises it to Verified when the evidence shows a run. It corrects an entry that fails, and sends a rule that fails to the curator.

### Fixed

- `check` did not notice a rule whose Sources cite an entry that does not exist, such as one an agent invented. It now reports `missing-source`.
- `check` and `links` grew with the square of the number of notes: each note searched the whole index, and each link scanned a hub's full list. They now read the index once and keep links in sets. On a test journal of 10,000 entries `check` went from about 50 s to 9 s, and `links --write` on 2,000 entries from 2.8 s to 0.5 s, with output identical byte for byte.
- Reading notes is faster: compiled patterns, a plain search for the end of the frontmatter, quoted values without escapes read without a JSON parse, and "What to do" taken without a parse of the whole body when the note has no code fence. On 10,000 test entries `find` went from about 1.2–1.4 s to 1.0 s, with the same results on 21,000 test notes.

## [1.1.0] - 2026-12-19

### Added

- Agent files for GitHub Copilot CLI, and a section of the setup guide for any other client.
- `add --author` takes the name of any product in one capitalised word, such as Copilot or Cursor. Before, it took only Claude, Codex and Owner.

### Changed

- No file names a model. The two agents asked for a fixed Claude model; now Claude Code and Codex use the model of the session, and Copilot its default. An import can cost more when the session runs on an expensive model: the skill says what to choose when the client allows it.
- The procedures of the two agents are in the skill, in `references/`, and no longer in the folder of Claude Code. The agent files of each client only point to them. The setup guide says how to update from 1.0.

## [1.0.1] - 2026-12-18

### Fixed

- A new note that contradicts a rule now starts the curator at once. Before, the keeper reported the contradiction and nothing followed: the curator ran only for a domain with at least 20 notes to consolidate, so a wrong rule could stay in use.
- Between two decisions of the owner on the same subject the later one holds. The owner is asked only when their dates and text do not settle it, and the question comes in the next reply.

### Changed

- The README adds an overview of how a brief can help a later session.

## [1.0.0] - 2026-12-18

### Added

- The skill `journal` for Claude Code and Codex, and the two agents that import notes and propose rules.
- The tool `journal.py`: search, reading, briefs, import, numbering, links, checks, renames and deletion of a project.
- The setup guide, with the steps to update and to remove everything.
- A comparison of [Obsidian and Notion](docs/references/obsidian-or-notion.md) for the notes of an agent.

[Unreleased]: https://github.com/MatteoVincenti/agent-journal/compare/v1.17.1...HEAD
[1.17.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.17.0...v1.17.1
[1.17.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.16.0...v1.17.0
[1.16.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.15.0...v1.16.0
[1.15.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.14.0...v1.15.0
[1.14.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.13.1...v1.14.0
[1.13.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.13.0...v1.13.1
[1.13.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.12.0...v1.13.0
[1.12.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.11.2...v1.12.0
[1.11.2]: https://github.com/MatteoVincenti/agent-journal/compare/v1.11.1...v1.11.2
[1.11.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.11.0...v1.11.1
[1.11.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.10.1...v1.11.0
[1.10.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.10.0...v1.10.1
[1.10.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.9.0...v1.10.0
[1.9.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.8.0...v1.9.0
[1.8.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.6.2...v1.7.0
[1.6.2]: https://github.com/MatteoVincenti/agent-journal/compare/v1.6.1...v1.6.2
[1.6.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.6.0...v1.6.1
[1.6.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.5.0...v1.6.0
[1.5.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.1.0...v1.2.0
[1.2.0-rc.1]: https://github.com/MatteoVincenti/agent-journal/commit/4af36bb1fe919d9e655e2d7e76b48002217f93df
[1.1.0]: https://github.com/MatteoVincenti/agent-journal/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/MatteoVincenti/agent-journal/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/MatteoVincenti/agent-journal/releases/tag/v1.0.0
