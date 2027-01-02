<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo.svg" alt="Agent Journal" width="340">
  </picture>
</p>

# Agent journal

A shared memory for coding agents, kept in plain Markdown. Agents search it before they work and record what they learn, so that the next session does not repeat a mistake or rebuild what exists.

The [project page](https://matteovincenti.github.io/agent-journal/) follows one lesson from an agent to a rule you approve, and lists what the journal cannot do.

- One folder of notes outside your repositories, wherever you choose. You can open it with Obsidian or any editor. [Obsidian or Notion?](docs/references/obsidian-or-notion.md) explains when each is worth it.
- One Python script, standard library only. No server, no database file, no embeddings.
- One skill in the open [Agent Skills](https://agentskills.io/specification) format, with ready agent and hook files for Claude Code, Codex and GitHub Copilot CLI. OpenCode uses the same skill and has an optional [plugin](skills/journal/SETUP.md#opencode). Other clients can follow the shared procedures.
- Optional hooks suggest relevant notes when you ask a question, check a new brief's evidence and remind a long session to record what it taught.
- Two agents: the keeper imports notes, the curator proposes rules. No file names a model, so each client uses its own.

## Set it up with your agent

If you already have a journal, follow [Update an existing journal](#update-an-existing-journal).

**For OpenCode**, [clone the release](skills/journal/SETUP.md#step-2-get-the-files) and ask the agent to follow `skills/journal/SETUP.md` in that copy. The shared skill works on its own. Enable the [optional plugin](skills/journal/SETUP.md#opencode) for automatic suggestions, quote checks, notices about shared work and a reminder during long sessions. We tested OpenCode CLI 2.7.0 and 1.19.6 on Linux with a simulated model provider.

For a **first installation with Claude Code, Codex or GitHub Copilot CLI**, choose a tag from [Releases](https://github.com/MatteoVincenti/agent-journal/releases). The command below installs `v1.17.1`. You need macOS or Linux, Git, Python 3.9 or later with SQLite FTS5, and Node.js with `npx` for this command.

```bash
npx skills add MatteoVincenti/agent-journal@v1.17.1 --skill journal -g -a claude-code -a codex -a github-copilot
```

This installs the skill in `~/.agents/skills/journal` and links it for Claude Code. GitHub Copilot CLI reads the same folder as Codex. The agent then sets up the vault, copies `journal.py` to its `tools/` folder and creates the keeper and curator profiles for your chosen clients. The clients use the script in the vault. They run independently of the source repository.

Give your agent the following prompt.

```text
Set up a development journal that my coding agents share.
Read SETUP.md in the folder of the installed `journal` skill and follow it step by step.
Read every file it lists before you run anything. Ask me its questions first.
Never overwrite a file of mine, and show me any change to my global instruction files before you make it.
Finish with the report of step 7.
```

`npx skills` is a third-party tool. Set `DISABLE_TELEMETRY=1` to turn off anonymous usage reporting. You can also [clone a release](skills/journal/SETUP.md#step-2-get-the-files) and use its `skills/journal/SETUP.md`. Review the files first. A skill runs with the permissions of your agent.

## Update an existing journal

Check the installed version with `python3 "/path/to/your/journal/tools/journal.py" --version`. Saved [thresholds](#configure-thresholds) live in the vault and survive updates. The installer can replace the entire `~/.agents/skills/journal` folder. Move personal files and save local edits outside it before running the command.

For OpenCode, use [a fresh clone of the release](skills/journal/SETUP.md#step-2-get-the-files) and ask your agent to follow [Update it](skills/journal/SETUP.md#update-it) in that copy. If you have enabled the plugin, compare the installed file with the new one before replacing it.

For the other three clients, run the [same install command](#set-it-up-with-your-agent) with the new [release tag](https://github.com/MatteoVincenti/agent-journal/releases). `npx` replaces the skill files, including `SKILL.md` and the procedures in `references/`. Your vault still runs its previous script until your agent completes [the update](skills/journal/SETUP.md#update-it). Give it this prompt.

```text
I installed the new skill with npx. Read ~/.agents/skills/journal/SETUP.md
and the files it lists. Follow "Update it" using that folder as the source.
Reuse my existing vault path and clients. Skip the demo.
Preserve my domain rows, pending briefs and client settings.
Identify any local edits to the vault script before replacing it.
Show me the changes to existing vault and client files before applying them.
Report the installed version, the active thresholds and the result of the check command.
```

If an update appears incomplete, use the [diagnostic checklist](skills/journal/SETUP.md#diagnose-an-incomplete-update). Check the shared files, the vault script and the selected clients separately. A configured hook still needs a client check. If Claude Code points to a different copy, confirm the destination before changing either copy.

**Upgrading to 1.17.1** requires no note migration or forced import. The OpenCode plugin is optional. Existing hook commands stay the same.

If you are coming from a version before 1.12.0, the vault gets a `work/` folder when you open the first [piece of work](#continue-work-in-another-agent). The prompt and post-tool hooks also carry its notices. Since 1.11.2 the skill opens the procedure of each rare case from `references/`. Since 1.11.0 the first search of the day asks GitHub for the latest release. You can [turn it off](#hear-about-a-new-release). If you previously edited thresholds in `journal.py`, the [update procedure](skills/journal/SETUP.md#update-it) moves those choices into a separate file once. Future updates leave that file alone. Existing environment overrides still work. To receive the new instructions on short questions, corrections, the “Journal:” line, new releases and shared work, also replace the journal section in your global instruction files. Setup prints `EXISTS` for a file that already has the section and leaves it alone.

If you use Claude Code, verify that its link points to the shared skill directory after the update. Follow the [cleanup checks](skills/journal/SETUP.md#check-for-leftover-files) before removing old files. Check the installed skill and the script the clients run. Replace the example vault path with your own. For a Git installation, use the clone’s `skills/journal/journal.py` in the first version check.

```bash
J="/path/to/your/journal/tools/journal.py"
python3 "$HOME/.agents/skills/journal/journal.py" --version
python3 "$J" --version
env -u JOURNAL_VAULT python3 "$J" thresholds
env -u JOURNAL_VAULT python3 "$J" check
env -u JOURNAL_VAULT python3 "$J" vocabulary --coverage
```

Both version checks should print `journal.py 1.17.1`. Confirm the saved and effective thresholds for this vault. The vault check should end with `all checks passed.` The last command shows how many eligible entries and rules still need [search vocabulary](#how-older-knowledge-gets-vocabulary) in each language. See the [changelog](CHANGELOG.md) for all changes.

### Hear about a new release

Once a day, the first search asks GitHub for the number of the latest release. When a newer one exists, your agent finishes the task, says what changes and asks whether to install it. Nothing is installed without your yes. Your yes covers the script and the skill files that you have not edited. For the others, for your global instruction files and for client settings the agent shows the differences and asks again.

The request holds nothing about you or your journal. GitHub receives the network address of your computer, as for any visit. The hooks make no request, and a search without a network works as before. The check is on by default. This command turns it off for every client that uses the vault, and later updates keep the choice.

```bash
env -u JOURNAL_VAULT python3 "/path/to/your/journal/tools/journal.py" update --check off
```

Use `--check on` to turn it on again. `update` alone asks at once, also while the daily check is off. If you do not want one release, tell your agent. It stays silent until a later one.

## How it works

1. The agent runs `find` with the tools, the error and the subject. It gets single rules and notes, not whole files.
2. It opens only what applies with `read`.
3. When the work teaches something, it proposes a short brief. After you approve it, `add` puts the brief in the inbox.
4. When the inbox reaches [either import threshold](#configure-thresholds), the keeper turns briefs into notes with evidence, confidence and links. It groups notes into domains by what they teach.
5. The curator reviews a domain when enough notes apply everywhere, a new note contradicts a rule or a source expires. Search shows changed rules as Draft until you approve them.
6. Briefs say whether advice held when someone tried it. The keeper checks the evidence and sends failed rules to the curator. Future questions can bring up Approved rules whose sources are still valid.

**Automatic domains.** The keeper reuses the domains in the vault's `SCHEMA.md`. When none fits, it automatically adds a row and a domain page, then reports the new domain with its first entry. For example, a lesson about transactions might start a Databases domain. A lesson about testing those transactions might still belong to Testing. This happens during import and adds no work to prompt searches. Existing notes keep their domains. The keeper fills a missing domain when it next updates a Current entry.

Notes of other projects stay hidden unless the agent asks for them. Deleting a project removes its notes after a dry run that lists them. The instructions tell the agent to ask you first; the tool cannot check that it did.

## What do you want to do?

| You want to | Use |
| --- | --- |
| Look something up before a task | `journal.py find WORDS`, then `read ID` |
| Request a project briefing | `journal.py context` shows recent verified project entries and the best-supported Approved rules in up to 1,800 characters |
| Find notes relevant to a new question | the optional `UserPromptSubmit` hook for Codex and Claude Code, the [OpenCode plugin](skills/journal/SETUP.md#opencode) or `journal.py find` in any client |
| Record what a session taught | "Close a session" in the skill proposes at most three briefs and waits for your yes. The [hooks](#hooks) can remind the agent once in a long session. |
| Tell the journal a rule worked or failed | an `Applied: TST-12 held` line in the next brief |
| Save a conclusion drawn from several notes | ask your agent to [record the conclusion with its sources](#reuse-a-conclusion) |
| Record one finding now | `journal.py add` |
| Carry a correction to the next sessions | correct the agent and answer yes when it proposes the brief ([how it works](#correct-an-agent-once)) |
| Continue in Codex what you started in Claude Code, or the other way round | write “continue WRK-12” ([how it works](#continue-work-in-another-agent)) |
| Import one brief without waiting for the others | ask the agent, which runs `journal.py claim --receipt ID` and starts the keeper |
| Turn a recurring procedure into a skill | "Evolve a skill": the agent explains the skill and asks you; nothing is generated without your yes |
| Check the journal | `journal.py check`, `stats` |
| Know when an answer comes from the journal | read the last line of the reply, which starts with “Journal:” |
| See which notes help | `journal.py stats --notes` |
| Find missing evidence, expired advice and version differences | [`journal.py review`](#review-the-evidence) |
| Find out when advice held or failed | [`journal.py review --applications`](#review-the-evidence) |
| Look for conflicting advice or missing checks | [`journal.py review --questions`](#choose-what-to-check-next) |
| Trace a version change or expired source to shared rules | [`journal.py review --impact`](#which-rules-need-review) |
| Set import and consolidation thresholds for all clients using a vault | [`journal.py thresholds`](#configure-thresholds) |
| See whether a newer release exists | `journal.py update` asks GitHub and installs nothing |

Use `find --retry` only for a second, more specific search. `stats` separates retries from first searches and reports local timings and approximate output tokens. A search hit can still be irrelevant. The journal stores no queries or session text in its usage log.

When a note or rule shapes an answer, the instructions tell the agent to say so in a last line, for example “Journal: TST-12, I ran the migration on a copy first, because this change also rewrites existing rows.” The line names the ID, what the agent took from it and why it fits. The agent writes this line itself and the tool cannot check it, so a missing line does not prove that no note was used.

`stats --notes` shows how often the prompt hook suggested each note, how often an agent opened it, and whether the briefs report that it held or failed. A note that is often suggested and never opened may need narrower conditions. The counts cover the whole vault. The report names only shared notes and those of the current project unless you add `--all-projects`.

For this report the journal records the date, the action and the note ID in `tools/note-use.tsv`. The file is readable only by the owner and holds no question, project name or session ID. To stop recording for every client, run `journal.py stats --notes --log off`. Use `--log on` to resume. You can delete the file at any time.

## Configure thresholds

By default, an import is due when **40 briefs** are waiting or the oldest has waited **72 hours**, whichever comes first. The next `find` or `add` reports `Import due` so the agent can start the import. An import that stopped more than an hour ago is reported in the same way. The journal runs no timer in the background.

Ask your agent to “import after 20 briefs or 24 hours and review each domain after 20 shared entries”. You can also run the command yourself. Substitute the absolute path to your vault.

```bash
J="/path/to/your/journal/tools/journal.py"
env -u JOURNAL_VAULT python3 "$J" thresholds --briefs 20 --hours 24 --entries-per-domain 20
env -u JOURNAL_VAULT python3 "$J" thresholds
```

The second command only reads settings. Look for `Effective: briefs=20 hours=24 entries_per_domain=20`. Choices are saved in `tools/thresholds.json` inside the vault. Each client reads them on its next command, including apps opened from the macOS Dock. There is no need to change the script, export variables or reapply the settings after an update.

| Option | Default | What it controls | Optional environment override |
| --- | ---: | --- | --- |
| `--briefs` | 40 | Waiting briefs across the vault | `JOURNAL_IMPORT_BRIEFS` |
| `--hours` | 72 | Age of the oldest waiting brief in hours | `JOURNAL_IMPORT_HOURS` |
| `--entries-per-domain` | 20 | Current entries shared across projects in one domain, excluding conclusions and dependencies recorded with `derived_from` or `depends_on` | `JOURNAL_CONSOLIDATE_ENTRIES` |

Use positive whole numbers up to nine digits. The examples unset `JOURNAL_VAULT` for that invocation so the script uses its own vault. `env -u JOURNAL_VAULT python3 "$J" thresholds --hours 48` changes only the age limit. `env -u JOURNAL_VAULT python3 "$J" thresholds --reset` clears all three saved choices. Neither command starts an import. Contradictions and suspended rules can still trigger review below the consolidation threshold.

An environment variable takes precedence for that process only. If clients disagree, [check the saved and effective values](skills/journal/SETUP.md#check-the-active-thresholds) in each client. Remove unwanted overrides from the environment that starts the client.

## Reuse a conclusion

Suppose one note says that a preview survives a rebuild. A second shows that the build leaves the preview cache intact. The useful conclusion for your next session is when to clear that cache.

Ask your agent to save the conclusion, the conditions and the notes behind it. Check those details before you say yes. The agent records a Research brief with `add --type Research --derived-from` and at least two source IDs. Keep the receipt. If a source changes while the brief waits, the keeper defers it. Check the new evidence before proposing a revised conclusion.

After import, use `find` as usual and open the result with `read`. Follow its source IDs to inspect the evidence. If that evidence changes, `find` and `read` warn you and the prompt hook withholds the affected advice. The conclusion cannot serve as independent evidence for a rule.

When an entry is Superseded, `read` can follow an explicit chain of replacements. If there is no clear successor, check the evidence. Older links between related notes can mean several things. Existing notes need no migration.

## Correct an agent once

When you correct something that a later session would get wrong again, the agent fixes the work, then proposes one brief with the advice and the project. Nothing is saved without your yes. If you say no, it does not ask again about that correction.

After your yes, the keeper imports that brief alone and the agent gives you the note's ID. For the next 30 days the prompt hook can suggest the note in that project, marked “owner said, not verified”. The mark disappears when the keeper verifies the advice. After 30 days without proof only `find` shows it.

The hook suggests a correction only when it finds no Verified note or Approved rule for the question. If your correction contradicts an Approved rule, the agent shows you both. The rule stays in force until you approve the change that the curator proposes. If a correction was wrong, tell the agent. It records what holds now, and the keeper replaces the old note.

## Continue work in another agent

Sessions of different clients cannot talk to each other. A **piece of work** gives them one place in your vault for the goal, the plan, the next step and the decisions.

1. Ask for it, for example “open a piece of work for the import limits”. The agent can also propose it when a session ends with something unfinished. It opens nothing without your words or your yes, and gives you an ID such as `WRK-12`.
2. The agent keeps it current after each decision and each finished step. The script notes the branch, the commit and how many files are not committed.
3. In the other client, write “continue WRK-12”. The agent tells you what is done, what comes next and who wrote last. If the other session may still be at work in the same folder, it asks first.
4. Take a decision in one client. If it touches work that is open elsewhere, the agent asks whether to record it there. The other session gets one line with your next message, reads the change and stops to ask you if it goes against its task.
5. When the work is done, the agent proposes the result and up to three lessons. After your yes the file goes to the archive of the vault. Nothing is deleted.

A yes that you give in one session never counts in another: each agent asks again before it merges, publishes, pays or deletes.

The line needs the optional prompt and post-tool hooks of Claude Code or Codex, or the [OpenCode plugin](skills/journal/SETUP.md#opencode). It arrives with your next message, because no client can be called while it waits. Copilot CLI and sessions without hooks see open work when they search the journal. An agent that has not read the latest change cannot overwrite it. It all happens on one computer.

`journal.py work list` shows what is open in the current project and marks what has not changed for 14 days. Searches for advice never read these files.

## Review imports and rule changes

The keeper records a reason and destination for each brief, including updates, grouped entries, deferrals and drops. Run `journal.py decisions <archived file>` to see the decisions in order. A missing record means the outcome is unknown. The archived brief and the hook's evidence check stay separate.

If an old entry is marked Consolidated, use `read` to see which approved rules you can follow. Check each rule's scope. If none qualify, the entry is history only. Recheck the evidence before reusing the advice.

Before editing a guideline for the first time, the curator preserves its existing approvals with `journal.py approvals "Guideline — Testing" --start`. Unchanged approved rules remain available. New or modified rules wait for your review. Existing Draft pages have no approval history to recover automatically.

Run `journal.py approvals "Guideline — Testing"` to see the differences. To accept only the versions you reviewed, use their IDs and the printed code, for example `journal.py approvals "Guideline — Testing" --approve TST-1 TST-2 --confirm CODE`. If the page changed, review it again. Expired sources still suspend the rules that cite them.

After you approve a rule through the skill, the agent immediately asks the keeper to review that version in the vault's languages. You can ask about it before the next import. The keeper leaves waiting briefs and languages already reviewed for the current version alone.

If you ran the command yourself, give your agent each `Vocabulary only:` line from the successful approval. The command alone saves the approval and prints the IDs. To check progress, run `journal.py vocabulary TST-1 TST-2 --coverage` with your IDs. For each language, `skipped` counts rules for which the keeper found no reliable expressions. If `remaining` is positive, send the same batch again. The keeper processes only missing reviews. The approval still stands.

## Review the evidence

Run the journal's script from your project folder. Use the same path to `journal.py` as for `find`.

```bash
python3 /path/to/journal/tools/journal.py review
python3 /path/to/journal/tools/journal.py review --project my-app --json
python3 /path/to/journal/tools/journal.py review --tool "Codex CLI=0.180.0"
```

`review` reads the current project's notes and briefs plus those shared with all projects. It leaves the vault unchanged and starts no service. The text and JSON reports cover the same evidence.

| Report | How to use it |
| --- | --- |
| Quote checks | Inspect the listed Brief IDs for missing hook results. Complete, partial and zero matches count literal quotes found in tool output. Briefs with nothing quoted or an invalid result have separate counts. |
| Applied | Compare reports that advice held or failed. The journal counts a receipt once across the inbox, claimed batches and archives. Older briefs without an ID have separate totals. |
| Entries and rules | Recheck expired advice, tools without a verification date and known version differences. The standard report names the rules already withheld by expiry checks. |
| Searches | See how many first searches and retries returned nothing. Counts cover the whole vault, including with `--project`. The anonymous log cannot tie a retry to a search or a project. |

To trace a result to the original brief, run `python3 /path/to/journal/tools/journal.py review --applications`. The report groups successes and failures by Current entry or eligible shared rule and evidence date, with failures first. Find the listed Brief IDs in the inbox or archives. Use `review --receipt ID` to check the quotes separately.

A **candidate** is a day worth checking for a possible independent confirmation. Two reports on the same day provide at most one candidate. A failure on that day rules it out. Compare the original run with the current advice and its History before counting it. A brief may describe an older version or repeat another agent's result. The report changes no notes or approvals. See [which dates qualify](skills/journal/SCHEMA.md#reported-applications).

An entry can have an optional `valid_until` date in [its frontmatter](skills/journal/SCHEMA.md#frontmatter). For example, `valid_until: 2027-03-31` includes March 31 in local time. From April 1 the briefing skips the entry and any rule that cites it. A malformed deadline also keeps the advice out of the briefing. `find` and `read` still show a warning. Use `find --all-status` to see a consolidated source. Entries without a deadline stay valid regardless of age. Existing journals need no migration.

Use `--tool` once per known tool version. The command compares dotted numbers for the same tool name without running any tool named in a note. A difference calls for a compatibility check. It leaves confidence and the briefing unchanged.

### Choose what to check next

Ask your agent to look for conflicting advice and gaps in the evidence. For a read-only list of suggested checks, run the following command from the project folder with your journal's path.

```bash
python3 /path/to/journal/tools/journal.py review --questions
```

Suppose you asked the agent to keep generated files out of Git. Repeating a build cannot tell the agent whether that choice still applies. When the report lists owner decisions separately, run `review --questions --owner-decisions` with the same project and tool versions. Read the original choice and check whether later instructions changed its scope. Conflicts, expired advice and version differences still appear in the main report.

The first page of either list shows up to 20 checks. Repeat with `--offset 20` to skip the first 20, or set a page size with `--limit`. Keep the same filters. If you plan to edit notes as you go, export the checks first with `review --questions --all --json`. If `decision_count` is positive, also export `review --questions --owner-decisions --all --json`. Each new request reads the current state of the journal.

Open the listed IDs with `read`. For example, “Use the cache” and “Avoid the cache” may both be right if the notes describe different versions. Compare the conditions and decide which test, if any, would settle the question. A finding seen only once may need another run.

The report covers Current entries visible to this project. It lists recorded disagreements. It also looks for opposing English instructions in paragraphs and lists, such as “Keep `out/Report.json`” and “Delete `out/Report.json`”. The counts at the top show how much advice it recognized. It can miss conflicts expressed in other words. It runs no tests and edits no notes. Use [the report options](skills/journal/SCHEMA.md#review-questions) to select a project, supply known versions or read the result as JSON.

### Which rules need review?

Use `review --impact` to trace each source that needs a check to the shared rules citing it. This optional report runs only when requested.

```bash
python3 /path/to/journal/tools/journal.py review --project my-app --tool "Widget CLI=3.0" --impact
```

Suppose `JRN-72` records Widget CLI 2.0. If an Approved rule and a Draft both cite it, the report lists each rule with that source and both versions. Check what the tool did in the original evidence. A version recorded for a screenshot may have no bearing on the procedure. Follow up with `read RULE-ID` and `read JRN-72 --section Evidence`.

An expired source can already be keeping a rule out of prompt suggestions. Recheck that evidence before reuse. A draft still needs owner approval. With no `--tool`, the report still checks deadlines and verification dates.

Only active shared rules with eligible sources appear. The report does not determine whether their scope matches a particular task. Run `check` separately for broken citations. Use the ordinary `review` for uncited entries, brief receipts and search counts. The [JSON format](skills/journal/SCHEMA.md#rule-impact) describes exactly what this read-only view returns.

## Hooks

**The journal sends no briefing when a session opens or resumes.** The first useful question starts a local search in Codex and Claude Code. Later questions can surface different notes. Run `journal.py context` when you want an overview.

The optional [OpenCode plugin](skills/journal/SETUP.md#opencode) also searches on questions and checks quotes after `add`. If the current model context contains at least 40 messages and no successful `add`, the plugin can deliver one reminder with the next request. It starts no extra turn.

| Hook | What it does | Cost |
| --- | --- | --- |
| Prompt submission in Codex and Claude Code | Suggests up to two relevant IDs with titles and conditions. A conditional suggestion also names the tool to confirm. Skips common greetings, acknowledgements, weak matches and recently shown IDs. | Local search. Zero extra context when silent, at most 480 characters per match list |
| Prompt submission, when another session changed a piece of work that this one follows | Names the change once, with its client and the latest decision or step, also after a short message such as “ok”. | Local files. Up to two lines, inside the same 480 characters |
| After `add` | Uses the printed Brief ID to check quotes against tool output. A match alone cannot establish that the claim is true. Ambiguous results and claimed batches are skipped. | Local text matching |
| Stop in Claude Code, Codex and Copilot CLI | Once per session, after a long session that recorded no brief (40 lines of transcript, or `JOURNAL_RETRO_LINES`), asks the agent to propose briefs. The agent waits for your yes before it records them. | One extra turn, at most once |

For example, `OK, thanks` adds nothing. A question about `git worktree` can surface a verified note. A later question about SQLite can bring up a different one. Returning to Git in the same session skips the IDs already shown.

The hook looks for two distinct concepts together in a title or keyword, or a specific error code such as `E42`. It considers only Current, Verified entries for this project or all projects, and Approved rules with eligible sources. Expired advice stays out. When these give nothing, the hook can suggest something you said yourself in this project, if it was recorded with `add --correction` in the last 30 days. It marks that advice “owner said, not verified”.

### How the hook checks which advice applies

A question about the same topic can call for different advice depending on the tool. For example, a note about setting a rate limit in Finch can match “Come imposto il limite di frequenza in Finch?” Once the keeper has recorded the translation, you can ask in Italian or any other language with a matching expression. “Limite di frequenza” alone gives too little context. [Reviewed examples](#how-examples-recognise-your-own-wording) can support a conditional suggestion when you omit the tool. Use `find` to search across tools.

- For an ordinary match the hook checks the conditions first. If they name recorded tools, the question must mention at least one of those tools. Otherwise it checks the title. For example, “Read Finch reports” with the condition “Running on Rook” requires Rook. Mentioning Finch alone could mean you want to produce the report. Rules use their own scope and conditions with the tools recorded on their sources.
- Older notes can lack tool metadata. If their own records supply no applicable name, the hook checks their title and conditions against names from other eligible results for this project. Hidden, expired or unverified entries cannot supply extra names.
- The hook treats `Finch 2.4 (build 31)` and `Finch 2.4 arm64` as `Finch`. It keeps embedded digits and punctuation such as the `++` in `C++`. When several recorded components share a first word, their family name also qualifies if the title uses it on its own. A single multiword name still needs the complete name. These checks use the recorded labels and work across scripts.
- A tool can lead a hyphenated word such as `Finch-Projekt`. The hook keeps `my-Finch`, `FinchBox` and longer recorded products such as `Finch-Pro` distinct. It keeps one-letter names separate from hyphenated prefixes.
- The keeper can associate two groups of expressions with a specific entry or rule. One describes the subject, the other a symptom or goal. For example, “backup” and “unreadable” together can identify advice on damaged archives. A single occurrence cannot satisfy both groups. A unique match in scope takes precedence. If several items match, the hook looks for independent evidence in those items.
- In longer questions, two words scattered across a title can give a misleading match. The hook looks for nearby terms unless it has stronger evidence, such as a third concept, two reviewed concepts or a matching operation. If an entry or rule applies across tools and relies on just two words, the hook also checks that they occur together in the question, allowing one filler or a short connecting word of up to two characters. A pair found only in a rule's source needs adjacent terms. Their order can differ.
- A rule can repeat the name of a format or component in both its title and its conditions. For example, “Measure delays on Lark Box7 links” can apply to Lark deployments using Box7. A request to set up Box7 in Lark needs different advice. The hook checks for evidence of the task in the rule itself before using a repeated subject.
- A word from a longer task can describe an unrelated operation. If the keeper recorded “transfer time”, a request to create a file on every transfer can still mention the same format. The hook discounts that isolated fragment. It also checks whether several rules for the same tool share all the recognized clues. In a longer question, a distinguishing action or symptom can resolve that ambiguity.
- When several rules cite the same source, the hook checks which titles explain the question. A rule that covers only part of a stronger title cannot return through the shared citation. For tied subjects with at least two title matches, the hook looks for distinguishing concepts in the rules' own instructions. A tie with no such evidence stays silent.
- The hook counts how often the question's concepts occur in eligible notes and rules. When every direct match in a result is at least ten times as common as the question's rarest known concept, the hook skips that result unless a reviewed operation supports it. A common phrase such as “sample report” can still work on its own.
- If the match comes only from a rule's source, at least one of the matched concepts must also occur in the rule title, its conditions or the other field of that same source. When another title covers the same pair and the rule adds no new evidence, the hook keeps the stronger result. Exact diagnostics still qualify directly.
- When no stronger match survives, a known expression can match an entire compound keyword. If several entries match the same set of concepts in their titles, keywords and tools, the hook withholds those ambiguous suggestions. Add the operation or use `find` to see the alternatives.

### Why a suggestion can be missing

A tool label such as `Rook 2.4 (Falcon)` identifies the environment. Its build details cannot supply the task. For ordinary keyword matches that require a tool, the hook also looks for evidence about the task beyond tool names and common terms. It treats a term as common when it occurs in at least ten eligible items and at least 10% of them. Repeated mentions and translations in one item count once.

If another recognizable term points away from a single subject, the hook looks for supporting evidence in the advice itself. A specific identifier beside a second term, or a matching escape or long option in the title, can clarify a technical question. An action named in the title and listed as a whole keyword can still match when you ask about two actions together. Before ranking, an item with at least two distinctive concepts in its title or entry keywords can displace weaker matches. The second suggestion must pass the same checks as the first.

When ordinary matching finds nothing, the hook can recognize related spellings in one keeper review. It needs the tool, a whole topic word and two distinct words that support the task. One must match at least two reviewed expressions. For example, a question about a thermometer can use “termómetro” and “temperaturas mínimas” when the review contains “termometro”, “temperatura minima” and “temperatura massima”. A second qualifying item makes the hook stay silent. The check never adds a synonym or bypasses an entry's operation filter.

When the hook recognizes a tool or a more specific subject, a phrase common across the journal cannot identify unscoped advice on its own. For comparisons that span several clauses, three distinct concepts shared by the question, the entry title and the advice can establish a match. Tool and operation checks still apply.

These are local text checks. They cannot translate unfamiliar words. If the hook recognizes only the tool and a shared subject, it can miss useful advice as well as skip an unrelated suggestion. Mention the symptom or intended outcome, ask the keeper to review the language, or use `find` for broader results. The prompt filters leave manual search unchanged.

### How examples recognise your own wording

People describe the same problem in ways that share few words. For each entry or rule and language, the keeper writes about a dozen messages that someone with that problem might type, a dozen requests about the same tool that need other advice, and short expressions for the symptom. The hook compares your question with both sides. Suppose a note explains why Finch labels print blank. “Finch gives me white stickers with no text” is close to the first group. “Finch: print two copies of every sticker” is close to the second, so the hook stays quiet even though both mention stickers.

The comparison looks at parts of words, so it copes with inflections, compounds, small typing errors and writing without spaces. Naming the tool or one of its reviewed abbreviations helps the hook distinguish similar tasks. Advice that depends on no tool needs a closer match.

Suppose you ask “Why are my parcel stickers coming out blank?” and leave out the printer name. If ordinary searches turn up nothing, the hook can show a hint marked `(if using finch)`. The agent should confirm which printer you use before applying the advice.

This last check requires a recognized project and a single strong match among Current, Verified entries that explicitly list it. An entry shared only with All projects cannot supply this hint. The hook checks the task against the entry's reviewed examples and skips the hint when it detects another tool or competing matches. It never needs a previous question to infer the context.

This is a small statistical comparison in the script. It does not understand meaning. A question far from every example can still be missed, and a nearby request that the keeper did not foresee can still match. If that happens, ask the keeper for “Vocabulary only, revise existing vocabulary” with the ID and describe the kind of request, without pasting your question.

When the keeper saves examples, the script names the words that count against the advice because they appear mostly in the nearby requests. It leaves out ordinary words, such as “how”, that at least three of the 48 everyday messages contain. The keeper can then rewrite those examples in the same session.

The next three sections describe expressions that earlier releases saved. They keep working for each item until the keeper adds examples.

### Paraphrases and compound words

The hook can recognize a reviewed expression when the spacing changes. For example, `workspace`, `work space` and `work-space` can match the same concept. A spelling already assigned to another group keeps its meaning. The hook skips ambiguous inferred spellings and never guesses a match from a word prefix.

For an item's two groups, the hook prefers exact wording. It also recognizes short insertions and can reverse two content words. If the keeper recorded “work space” and “lost keys”, “Finch workspace keys are lost” can find that item. Each expression allows at most two extra words. Words inside that span cannot double as evidence for the other group.

For a partial expression with one exact group, the hook can use a recurring word when the question names a required tool. Outside that match it needs a word used in at least two expressions from the other group and a further distinct word from either group. Several endings of one word count as one expression. These checks run locally in any reviewed language. A paraphrase with no shared vocabulary can still be missed.

A recurring word must distinguish the task from the subject. When the task matches exactly, a recurring subject word can still help identify the item. If ordinary matching fails, the hook can also recognize parts of longer compounds. For example, a review with the German words `Fotorahmen` and `Farbe` in different task expressions can support `Rahmenfarbe` when the tool and a separate subject match. In writing without spaces, two non-overlapping fragments from different task expressions can support a complete subject. A single fragment is insufficient. These checks skip entries with explicit operation requirements and stay silent on ties.

If a review lists “shows nothing” and “returns nothing”, the word “nothing” alone in “hide the invoice reports and change nothing else” does not describe the failure. The hook checks how a lone fragment connects to the subject or to a separate condition in the advice. A second translation cannot make the subject count as an action. A short question naming just the reviewed subject can also stay silent. Use `find` for a broader search.

### When you describe the result in other words

Suppose a rule concerns unreadable invoice reports. You might write “My monthly statement arrived as a blank page in Lark.” The keeper can record “monthly statement” and “blank page” as a pair that also requires “arrived”. The hook can then find the rule without treating every question about a statement as a failure. “My monthly statement arrived intact in Lark. How do I add a blank page to a letter?” stays quiet for that combination.

The hook checks these alternatives only after ordinary search returns nothing. It needs the applicable tool and separate, complete expressions from one language review. The subject and the outcome must occur in the same sentence. An optional condition can also appear in the sentence immediately before or after it. Words in the tool name supply no evidence. Ties stay silent. Entries with an explicit operation keep their existing checks.

Updating the script leaves these reviews intact. The hook uses the local dictionary and never sends the question to a translation service.

### When the question separates the subject from the problem

Suppose a review pairs “shipping invoice” with “duplicate charges”. A question such as “Why does the Finch shipping invoice show duplicate customs and handling charges?” can still match. Asking how to change the paper size for that invoice should stay quiet. Both questions name the same tool and document.

After checking complete expressions, the hook can combine words from one review with the item's own title, conditions, advice and entry keywords. It looks for separate evidence of the subject and the problem. A few matching words in a rule's sources alone cannot establish that connection. Tool names do not count as evidence of an action. A required tool must still match, and an explicit operation cannot be bypassed by loose wording.

The extra check uses words that are unusual among the visible reviewed items. When several new candidates qualify, it favors the most distinctive combination and stays silent on a tie. A direct keyword hit can also drop out when it names only the subject of a reviewed item.

`vocabulary --all-projects --coverage` reports which eligible items the keeper has reviewed for each language. Even at full coverage, questions can use unfamiliar words or leave out a required tool. To measure retrieval, use new questions with expected answers and separate controls about different tasks. Count missed answers and irrelevant suggestions separately, including second suggestions.

### Different tasks in the same tool

Two entries about the queue limit in Finch might explain how to upload and download files. During import the keeper can record expressions for each task in the vault languages. A question about sending files can then select the upload entry. Asking how to display the queue limit skips both entries, even if the tool and topic match.

The hook checks each entry's operation before comparing matches. A listed expression, a reviewed synonym or one of its forms can qualify. A two-word operation can also match in reverse order with up to two intervening words. For example, “rejected files” can match “files that get rejected”. An exact diagnostic such as `E42` still needs the right tool but skips this extra check.

If a question uses only part of a reviewed topic, a complete multiword operation and a separate word from that topic can identify a single entry. An expression with at least three words can include up to two intervening words, so “send the files” also matches “send in Finch the files”. This fallback runs only when direct and whole-topic matches are missing.

Some questions name the method directly. If no other match qualifies, a single entry can still appear when the question matches two distinct keywords that occur in both its title and summary. One must be a reviewed compound expression. Tool names do not count toward the pair. All matching runs locally. Unfamiliar wording can leave a relevant entry out, so use `find` for a broader search.

The hook and `find` rank notes by how many distinct concepts from the question they cover. A term, its translations and its forms in `synonyms.md` count as one concept in any language. At equal coverage, each concept scores two points in the title and one in the entry summary or the rule’s `Do` line. Repeating a term in the same field adds no points. The full-text score (BM25) breaks remaining ties. The hook shows up to two notes with the best overall coverage.

The prompt hook ignores incidental domain suffixes in URLs and hostnames with subdomains. For example, the Portuguese word `com` adds no weight to a reference to `registry.example.com`. Asking about the full hostname still works.

The [Codex](https://developers.openai.com/codex/hooks/) and [Claude Code](https://code.claude.com/docs/en/hooks#userpromptsubmit) hooks receive the prompt on standard input. The journal calls no language model and saves no prompt text. A small temporary file holds hashes to suppress repeats within a session. If another hook is writing to the file, the journal retries briefly. A suggestion can repeat if the file stays unavailable. `journal.py stats` reports prompt searches and output size separately. [Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference#userpromptsubmitted--userpromptsubmit) discards output from this event in file-based hooks. It uses `find` for non-trivial tasks and keeps the quote check and stop reminder.

### Prompt response time and privacy

The first useful question reads the project pages, entries and guidelines. Later questions can reuse the eligible fields in `tools/.prompt-cache` inside the private vault. This file contains note text and is readable only by the owner. It contains no question, search result history or session ID. Keep it private like the notes themselves.

The hook checks the project and source files each time. A different project, a new day, an edited source or a script update requires a fresh read. Changes to `synonyms.md` apply on the next question. If the cache is unavailable the hook reads Markdown directly. A confirmed project purge clears the cache. You can delete it at any time or set `JOURNAL_PROMPT_CACHE=off` in the client's environment to disable reuse and writes. The same applies to `tools/.prompt-weights`, which holds numbers calculated from the examples and no text.

Python compiles a script each time it starts. The command that setup writes for new hooks loads the script as a module, so Python can reuse a compiled copy from `tools/__pycache__`. The copy holds code and no notes. An older hook command still works and starts more slowly. [Compare your hook files with the generated ones](skills/journal/SETUP.md#hooks-the-loop-without-relying-on-memory) to change it.

The client allows three seconds. The hook reserves one second for startup and delivery by stopping its search after two seconds. An interrupted search sends nothing, leaves every ID available for the next question and increments `prompt_budget` in `stats`. The hook gives Git one second in total to identify the project. Each attempt gets at most half a second. If a lookup times out, the hook retries that lookup once if time remains. A second timeout or an exhausted Git budget stops the search and counts toward `prompt_budget`. If Git cannot start or the session's folder no longer exists, the hook uses only shared knowledge. An error inside the hook also sends nothing. It increments `prompt_error` in `stats`, so check that count if suggestions stop. The timer starts inside Python. A stalled process or slow startup can still exceed the client limit. Measure the complete command when investigating a timeout.

### Hook setup and quote checks

When updating an earlier test build, follow [Update it](skills/journal/SETUP.md#update-it) to remove the journal's old startup command. The updated tool silently accepts that command while older configurations still reference it.

Run **one `add` per shell tool call**. Check `journal.py review --project NAME --receipt ID` before writing the next brief. The report distinguishes multiple receipts, an unavailable transcript, an incomplete log and no usable output. The reason is `unknown` when the hook left no diagnostic. A skipped comparison counts as missing. Zero matches means the hook checked actual output. Never resubmit a saved brief just to retry the check.

Put an optional `Command:` line before `Evidence:`. Reserve quotes in the evidence for exact snippets of tool output, 6–200 characters each. Describe other observations in plain text. To investigate a missing or partial check, run the following command with the original local session log.

```bash
python3 "$J" review --project NAME --receipt ID --transcript /path/to/session.jsonl
```

The report shows how many quotes matched and the positions of any missing quotes, starting at 1. It considers only recognized tool output before the original receipt, ignores terminal colors and accepts equivalent Unicode composition. It leaves the brief and its original check intact.

| Client | File |
| --- | --- |
| Claude Code | `~/.claude/settings.json` |
| Codex | `~/.codex/hooks.json`; approve the hook with `/hooks` |
| GitHub Copilot CLI | `~/.copilot/hooks/journal.json` |
| OpenCode CLI 2.7.0 and 1.19.6 | `~/.config/opencode/plugins/agent-journal.js` |

Claude Code, Codex and Copilot CLI use local transcripts for quote checks and stop reminders. When Copilot CLI supplies only a session ID after `add`, the hook checks the matching [local event log](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#session-state). Stop can request one follow-up per long session.

OpenCode checks only earlier successful tool results still visible in the model's context. Compaction can remove evidence. On OpenCode 2, the plugin also needs to have seen the tool finish in the current turn. Check the original output before relying on the result. Hook errors are silent. `JOURNAL_HOOK=off` disables the hooks in all four clients.

### Questions in other languages

During each import the keeper generates synonyms, compound expressions and common word forms for your corrections and for new or updated Current, Verified entries with valid dates. It uses the entry's title, keywords and tools. You can get a match on your first question, even with no previous searches.

Set the languages you use in one line in the journal's `synonyms.md`. Use any two- or three-letter ISO 639 codes. English is always included. For example, an owner who asks questions in Italian and Japanese might see these groups after an import.

```text
Languages: it, ja

- access control list: access list, lista di controllo degli accessi, elenco di controllo degli accessi, アクセス制御リスト
  Forms: list{a|e} di controllo degli accessi
```

Run `journal.py synonyms --languages` to check the list and any pending suggestions. If you omit the line, the keeper starts with English. It adds the languages of suggestions it accepts for that import only. The keeper skips doubtful translations. Each entry can contribute up to 16 generic pairs of up to six parts each. The keeper does this work during import. The hook uses only the local dictionary.

Both `find` and the hook prefer the longest known expression, including short words and elisions. In the example above, both “l’elenco di controllo degli accessi” and “l'elenco di controllo degli accessi” match `access control list`. Check the title and conditions before applying a suggestion.

#### How older knowledge gets vocabulary

Each import covers new and updated entries, then the keeper reviews up to 20 earlier entries or Approved rules across the vault. The next import continues where it left off. [New approvals](#review-imports-and-rule-changes) get their own review immediately through the skill. The first question in a session never has to translate the journal.

Run `python3 "$J" vocabulary --coverage` for current totals by language. The report separates items with examples, deliberate skips and pending work. `expressions_only` counts pending items that still use expressions from an earlier release. `remaining` counts each item missing one or more requested languages once. For a large backlog, ask the keeper for “Vocabulary only, catch up” in this project. It checks progress after each batch without importing briefs. Add `--all-projects` to the coverage command to inspect the whole vault.

Run `python3 "$J" vocabulary` to see the number of eligible items still waiting in this project and the next five. Use `--all-projects` for the whole vault or `--limit 10` for a larger batch, up to 20. The count includes the items shown. To review specific items between imports, ask the keeper for “Vocabulary only” with their IDs. Use “preview only” to inspect the proposed terms without saving. Existing notes, approvals and pending briefs stay intact.

The keeper saves the examples in `synonyms.md` for one ID, language and revision of the advice. The first review in a language also saves 48 everyday messages, which show the hook which words are common in it. A change to the advice invalidates its old examples. Adding a language requests just the missing work. The keeper can skip a language when no safe distinction exists. The hook uses these examples only for that item. Manual `find` continues to use the shared equivalents.

If existing vocabulary triggers unrelated advice, ask the keeper for “Vocabulary only, revise existing vocabulary for TST-14, preview only” with the affected ID. The keeper can add that kind of request to the ones that need other advice. It inspects the current review with `python3 "$J" vocabulary TST-14 --revise`. When you ask it to save a correction, the tool checks that the advice and the original terms still match. Other languages keep their reviews.

Any language can be requested. Coverage depends on the examples the keeper actually wrote. A question in a language outside your preferences can still match technical terms, but the hook has no live translator. Use `find` when you need a broader search.

The keeper also supports “operations only” for entry IDs. It uses `synonyms --entry ID --set-operation` to set or replace the operation filter for the existing keyword search.

#### When a translation is missing

A new translation can still miss. For example, an Italian question such as “Come elimino un ramo?” may miss an English note titled “Delete a local branch”.

For a non-trivial task the agent already searches in English. When that search recovers a useful match, the agent can suggest translations in its usual `read` call. It can open several notes together.

```bash
python3 "/path/to/your/journal/tools/journal.py" read JRN-34 JRN-35 --language it --suggest 'elimino=delete' --suggest 'ramo=branch'
```

The journal checks up to two suggestions per call. It considers only the entries and rules opened by that call that the hook could suggest. Each English term must appear in a title, keyword or tool name. The two terms can come from different notes. A failed read or a request for a specific section queues nothing.

The agent supplies the question's two- or three-letter language code when it can identify the language. It omits `--language` when unsure. Run `journal.py synonyms` to see what the keeper receives.

```text
it:elimino=delete
it:ramo=branch
```

The private queue at `inbox/synonym-candidates.md` holds up to 32 distinct suggestions. Only the generic terms and optional code go into the queue. The journal saves no question text. Names and private terms stay out. To opt out, tell the agent to omit `--suggest`.

The keeper checks the pairs at the next regular import. Accepted terms join `synonyms.md` and work across projects. Rejected terms leave the queue. Once both pairs above are accepted, the same question can surface the English note. The hook recognizes known terms even in continuous text such as `删除分支` when `删除` and `分支` are in the dictionary.

`find` and the hook separate Latin tool names from adjoining text in other scripts. For example, once the keeper accepts `キャッシュ=cache`, both `SQLite3でキャッシュを確認` and `SQLite3 キャッシュ` can find a note about the SQLite3 cache. Quoted phrases in `find` stay intact. The hook calls no translation service or model.

#### Learning word forms

Two languages can share a spelling and use different inflections. The code helps the keeper choose forms in the language of the question. It disappears when the keeper reviews the suggestion. Pairs without a code still work. For the Italian example, the keeper can save these groups in `synonyms.md`.

```text
- delete: elimino
  Forms: elimin{o|are|a|ato|ata|ati|ate|ando}
- branch: ramo
  Forms: ram{o|i}
```

Now “Elimina il ramo” and “Ho eliminato due rami” can find the same note. Both `find` and the hook count each group once. The spelling `eliminatoria` shares a prefix and stays outside the group.

The [same notation](skills/journal/SCHEMA.md#operations) works in any script. The keeper checks the complete spelling of each form before shortening a pattern. For example, Spanish `{jardín|jardines}` preserves the accent in the singular only. The journal keeps accents distinct. The keeper can extend existing groups without waiting for another question. Unlisted spellings can still miss.

To test two languages with shared vocabulary, include a form unique to each one. For example, both Spanish and Portuguese use `filtrado`. Check that Spanish forms alone match `filtré` and miss `filtrei`, then check both forms after adding the Portuguese family.

## Files

| Path | What it is |
| --- | --- |
| `skills/journal/SETUP.md` | The guide for the setup, written for an agent |
| `skills/journal/SKILL.md` | The skill |
| `skills/journal/journal.py` | The tool |
| `skills/journal/SCHEMA.md` | The shape of the notes |
| `skills/journal/references/keeper.md`, `curator.md` | The procedures of the two agents |
| Other files in `skills/journal/references/` | The cases that the skill opens only when they come up, such as a correction or an import |
| `skills/journal/instructions.md` | The lines for your global instruction file |
| `docs/references/obsidian-or-notion.md` | Reading and sharing options for a private journal |
| `docs/` and `AGENTS.md` | Contributor rules, user stories, guides and the generated documentation map |
| `vendor/skills/` | Optional design and browser procedures for contributors, outside the installed skill |
| `site/` | The [project page](site/README.md), its source and its browser tests |
| `tests/` | Tests of the tool on an invented journal, and of the documents, images and page |

## Tests

Run the suite from the repository root. It creates a temporary home and an invented journal. You can [test an update with a pending brief](DEVELOPMENT.md#test-an-update) without installing the skill or opening your own vault.

```bash
python3 -m unittest discover -s tests
```

The tests cover search, refused credentials, parallel writers, links, simulated client events, expiry, project isolation, read-only review and a deletion that is interrupted at each write and then run again. The [OpenCode plugin test](DEVELOPMENT.md#test-the-opencode-plugin) runs the CLI with a simulated model provider.

CI runs Python 3.9 and 3.15 in parallel on each Linux and macOS runner. The tests that run the configured prompt hooks flag an interrupted search even when the expected response is empty. A separate test checks that a slow search leaves the same suggestions available on the next prompt.

## Versions

Releases follow [Semantic Versioning](https://semver.org/), and [CHANGELOG.md](CHANGELOG.md) lists what changed. A new major version means that a command changed meaning or that existing notes need a migration. `python3 journal.py --version` prints the version of your copy. The guide has the steps to [update](skills/journal/SETUP.md#update-it) and to [remove](skills/journal/SETUP.md#remove-it) everything.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for issues and pull requests. The [development guide](DEVELOPMENT.md) covers Ruff, tests and [checks on staged files](DEVELOPMENT.md#check-the-staged-files). Use the [documentation map](AGENTS.md#documentation-map) to find the [architecture rules](docs/rules/development/architecture.md), [search tests](.agents/skills/test-search/SKILL.md) and [design kit](design-kit/README.md).

To find the rules for the files you are editing, run `python3 scripts/docs.py --for skills/journal/journal.py` from the checkout. The [documentation guide](.agents/skills/write-document/references/relations-and-map.md) explains the reading order. Follow the [client verification guide](.agents/skills/verify-client/SKILL.md) for a change that affects setup or discovery.

The [development skills and reviewers](DEVELOPMENT.md#work-with-a-coding-agent) belong to this checkout. The [optional design tools](docs/guides/design/choose-design-tools.md), including Impeccable and UI UX Pro Max, are for explicit visual tasks. The install command selects only `journal`. The vault script uses the Python standard library.

Everyone who takes part follows the [Code of Conduct](CODE_OF_CONDUCT.md). Report a vulnerability in private, as [SECURITY.md](SECURITY.md) says.

## Limits

- macOS and Linux only, with Python 3.9 or later and FTS5 in its SQLite.
- Search matches words, not meanings.
- The benefit for your work is not measured. A short file that you keep up to date can be enough.
- A client that changes its hook format may skip events silently. Stop reminders in Claude Code, Codex and Copilot CLI require a transcript path. OpenCode uses only the current model context for its reminder.
- The credential filter catches common shapes only. Do not record secrets.

## License

[MIT](LICENSE)
