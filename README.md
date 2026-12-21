<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="art/logo.svg">
    <img src="art/logo-light.svg" alt="Agent Journal" width="360">
  </picture>
</p>

# Agent journal

A shared memory for coding agents, kept in plain Markdown. Agents search it before they work and record what they learn, so that the next session does not repeat a mistake or rebuild what exists.

- One folder of notes outside your repositories, wherever you choose. You can open it with Obsidian or any editor, and manage it as you like; [Obsidian or Notion?](docs/obsidian-or-notion.md) explains when each is worth it.
- One Python script, standard library only. No server, no database file, no embeddings.
- One skill in the open [Agent Skills](https://agentskills.io/specification) format, with ready agent and hook files for Claude Code, Codex and GitHub Copilot CLI. Other clients can follow the same procedures without them.
- Optional hooks: one opens each session with the best rules, one checks a new brief's evidence against the session, one asks a long session to record what it taught. The journal then works without the agent having to remember it.
- Two agents: the keeper imports notes, the curator proposes rules. No file names a model, so each client uses its own.

## Set it up with your agent

**Already have a journal or a `journal` skill?** [Update it from a separate clone](#update-an-existing-journal). Running the install command again can overwrite the configured skill before you see a diff.

For a **first installation**, use the published [v1.1.0 release](https://github.com/MatteoVincenti/agent-journal/releases/tag/v1.1.0). You need macOS or Linux, Git, Python 3.9 or later with SQLite FTS5, and Node.js with `npx` for this command.

```bash
npx skills add MatteoVincenti/agent-journal@v1.1.0 -g -a claude-code -a codex
```

This installs the skill in `~/.agents/skills/journal` and links it for Claude Code. GitHub Copilot CLI reads the same folder as Codex. The agent still needs to create the journal and connect the clients.

Give your agent the following prompt.

```text
Set up a development journal that my coding agents share.
Read SETUP.md in the folder of the installed `journal` skill and follow it step by step.
Read every file it lists before you run anything. Ask me its questions first.
Never overwrite a file of mine, and show me any change to my global instruction files before you make it.
Finish with the report of step 7.
```

`npx skills` is a third-party tool. Set `DISABLE_TELEMETRY=1` to turn off anonymous usage reporting. To skip `npx`, clone the release as shown below and point the setup prompt at the clone's `skills/journal/SETUP.md`. Review the files first. A skill runs with the permissions of your agent.

## Update an existing journal

Check the installed version with `python3 "/path/to/your/journal/tools/journal.py" --version`. If you already have the latest [published release](https://github.com/MatteoVincenti/agent-journal/releases), you can keep it. For an older version, download the target tag into a new temporary directory. This keeps local edits and the path to your vault available for comparison.

```bash
work="$(mktemp -d)" &&
git clone --depth 1 --branch v1.1.0 https://github.com/MatteoVincenti/agent-journal "$work/agent-journal" &&
printf 'Use this guide: %s\n' "$work/agent-journal/skills/journal/SETUP.md"
```

Give your agent the printed path and this prompt.

```text
Update my existing journal from this clone. Read its SETUP.md and the files it lists.
Use the clone as the source for "Update it". Skip any global skill install command.
Keep my vault, notes, pending briefs and client settings. Show me the differences
and wait for approval before replacing files. Preserve my local changes.
Skip the demo. Check the installed version and run journal.py check.
Report what changed. After verification, remove the temporary clone and its empty parent directory.
```

**Version 1.2 is in development.** The [hooks](#hooks), quote checks, search retries, [review command and expiry checks](#review-the-evidence) described below require the development code. The version string `1.2.0-rc.1` identifies a test build. There is no published tag for it. See the [changelog](CHANGELOG.md#unreleased) for details.

## How it works

<p>
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="art/how-it-works.png">
    <img src="art/how-it-works.gif" alt="A session adds a brief, the keeper files it as a note, the curator drafts a rule, you approve it, and the next session finds it." width="830">
  </picture>
</p>

1. The agent runs `find` with the tools, the error and the subject. It gets single rules and notes, not whole files.
2. It opens only what applies with `read`.
3. When the work teaches something, it proposes a short brief. After you approve it, `add` puts the brief in the inbox.
4. When enough briefs wait, the keeper turns them into notes with evidence, confidence and links.
5. The curator reviews a domain when enough notes apply everywhere, a new note contradicts a rule or a source expires. Search shows changed rules as Draft until you approve them.
6. Briefs say whether advice held when someone tried it. The keeper checks the evidence and sends failed rules to the curator. The next session opens with the best-supported Approved rules whose sources are still valid.

Notes of other projects stay hidden unless the agent asks for them. Deleting a project removes its notes after a dry run that lists them. The instructions tell the agent to ask you first; the tool cannot check that it did.

## What do you want to do?

| You want to | Use |
| --- | --- |
| Look something up before a task | `journal.py find WORDS`, then `read ID` |
| Have every session start with the best rules | the hooks for Claude Code, Codex and Copilot CLI (step 5 of [SETUP.md](skills/journal/SETUP.md)), or `journal.py context` |
| Record what a session taught | "Close a session" in the skill: at most three briefs, recorded after your yes; the stop hook asks for it once per long session |
| Tell the journal a rule worked or failed | an `Applied: TST-12 held` line in the next brief |
| Record one finding now | `journal.py add` |
| Turn a recurring procedure into a skill | "Evolve a skill": the agent explains the skill and asks you; nothing is generated without your yes |
| Check the journal | `journal.py check`, `stats` |
| Find missing evidence, expired advice and version differences | [`journal.py review`](#review-the-evidence) (unreleased) |

Only the rules that matter reach the start of a session, under a fixed size: a journal that floods the context costs more than the mistakes it prevents.

Use `find --retry` only for a second, more specific search. `stats` separates retries from first searches and reports local timings and approximate output tokens. A search hit can still be irrelevant. The journal stores no queries or session text in its usage log.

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
| Entries and rules | Recheck expired advice, tools without a verification date and known version differences. The report names each affected rule and the sources the curator needs to review. |
| Searches | See how many first searches and retries returned nothing. Counts cover the whole vault, including with `--project`. The anonymous log cannot tie a retry to a search or a project. |

An entry can have an optional `valid_until` date in [its frontmatter](skills/journal/SCHEMA.md#frontmatter). For example, `valid_until: 2027-03-31` includes March 31 in local time. From April 1 the briefing skips the entry and any rule that cites it. A malformed deadline also keeps the advice out of the briefing. `find` and `read` still show a warning. Use `find --all-status` to see a consolidated source. Entries without a deadline stay valid regardless of age. Existing journals need no migration.

Use `--tool` once per known tool version. The command compares dotted numbers for the same tool name without running any tool named in a note. A difference calls for a compatibility check. It leaves confidence and the briefing unchanged.

## Hooks

The hooks run at session start, after a shell tool call and at session end. Setup installs them only after you agree and preserves existing settings.

| Hook | What it does | Cost |
| --- | --- | --- |
| Session start | Gives the newest verified project note priority, then shows Approved rules with the most evidence and up to two more project notes if they fit. Draft rules remain available through `find`. | At most 1,800 characters, about 400 tokens |
| After `add` | Uses the printed Brief ID to check quotes against tool output. A match alone cannot establish that the claim is true. Ambiguous results and claimed batches are skipped. | Local text matching |
| Stop | Once per session, after a long session that recorded no brief (40 lines of transcript, or `JOURNAL_RETRO_LINES`), asks the agent to propose briefs. The agent waits for your yes before it records them. | One extra turn, at most once |

Run **one `add` per shell tool call**. When one result contains two receipts, the hook skips both. Check the original IDs before retrying a write. A missing check alone is no reason to submit the brief again.

| Client | File |
| --- | --- |
| Claude Code | `~/.claude/settings.json` |
| Codex | `~/.codex/hooks.json`; approve the hook with `/hooks` |
| GitHub Copilot CLI | `~/.copilot/hooks/journal.json` |

The hooks read the current session transcript locally. When Copilot CLI supplies only a session ID after `add`, the hook checks the matching [local event log](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#session-state). Hook errors are silent. Stop can request one follow-up per long session. `JOURNAL_HOOK=off` turns them off. `journal.py context` prints the same briefing by hand.

## Files

| Path | What it is |
| --- | --- |
| `skills/journal/SETUP.md` | The guide for the setup, written for an agent |
| `skills/journal/SKILL.md` | The skill |
| `skills/journal/journal.py` | The tool |
| `skills/journal/SCHEMA.md` | The shape of the notes |
| `skills/journal/references/keeper.md`, `curator.md` | The procedures of the two agents |
| `skills/journal/instructions.md` | The lines for your global instruction file |
| `docs/obsidian-or-notion.md` | When to open the journal with Obsidian, when to use Notion, and the limits of its Free plan |
| `tests/` | Tests on an invented journal |

## Tests

```bash
python3 -m unittest discover -s tests
```

They cover search, refused credentials, parallel writers, links, simulated hooks for the three clients, expiry, project isolation, read-only review and a deletion that is interrupted at each write and then run again.

## Versions

Releases follow [Semantic Versioning](https://semver.org/), and [CHANGELOG.md](CHANGELOG.md) lists what changed. A new major version means that a command changed meaning or that existing notes need a migration. `python3 journal.py --version` prints the version of your copy. The guide has the steps to [update](skills/journal/SETUP.md#update-it) and to [remove](skills/journal/SETUP.md#remove-it) everything.

## Contributing

Contributions arrive through a pull request; only the maintainer can write to `main`. [CONTRIBUTING.md](CONTRIBUTING.md) explains the issue forms, the commit style and the checks. Everyone who takes part follows the [Code of Conduct](CODE_OF_CONDUCT.md). Report a vulnerability in private, as [SECURITY.md](SECURITY.md) says.

## Limits

- macOS and Linux only, with Python 3.9 or later and FTS5 in its SQLite.
- Search matches words, not meanings.
- The benefit for your work is not measured. A short file that you keep up to date can be enough.
- The hooks follow the documentation of each client as of December 2026. A client that changes its format may skip them without a word. The stop hook needs the client to pass the path of the session transcript; without it, it does nothing.
- The credential filter catches common shapes only. Do not record secrets.

## License

[MIT](LICENSE)
