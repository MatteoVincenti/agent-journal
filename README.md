# Agent journal

A shared memory for coding agents, kept in plain Markdown. Agents search it before they work and record what they learn, so that the next session does not repeat a mistake or rebuild what exists.

- One folder of notes outside your repositories. You can open it with Obsidian or any editor.
- One Python script, standard library only. No server, no database file, no embeddings.
- One skill that Claude Code and Codex both read, and two agents: the keeper imports notes, the curator proposes rules.

## Set it up with your agent

Install the skill:

```bash
npx skills add MatteoVincenti/agent-journal -g -a claude-code -a codex
```

Then give your agent this prompt:

```text
Set up a development journal that my coding agents share.
Read SETUP.md in the folder of the installed `journal` skill and follow it step by step.
Read every file it lists before you run anything. Ask me its questions first.
Never overwrite a file of mine, and show me any change to my global instruction files before you make it.
Finish with the report of step 7.
```

`npx skills` is a tool of another publisher and sends anonymous usage data; set `DISABLE_TELEMETRY=1` to turn it off, or clone this repository instead. The skill alone does nothing until the setup has created the journal. Read the files before you install them: a skill runs with the permissions of your agent.

## How it works

1. The agent runs `find` with the tools, the error and the subject. It gets single rules and notes, not whole files.
2. It opens only what applies with `read`.
3. When the work teaches something, it records a short brief with `add`. The brief waits in an inbox.
4. When enough briefs wait, the keeper turns them into notes with evidence, confidence and links.
5. When enough notes apply everywhere, the curator writes a Draft of the rules. The search shows them marked as Draft until you approve them.

Notes of other projects stay hidden unless the agent asks for them. Deleting a project removes its notes after a dry run that lists them. The instructions tell the agent to ask you first; the tool cannot check that it did.

## Files

| Path | What it is |
| --- | --- |
| `skills/journal/SETUP.md` | The guide for the setup, written for an agent |
| `skills/journal/SKILL.md` | The skill |
| `skills/journal/journal.py` | The tool |
| `skills/journal/SCHEMA.md` | The shape of the notes |
| `skills/journal/journal-keeper.md`, `journal-curator.md` | The two agents |
| `skills/journal/instructions.md` | The lines for your global instruction file |
| `tests/` | Tests on an invented journal |

## Tests

```bash
python3 -m unittest discover -s tests
```

They cover search, refused credentials, parallel writers, links, and a deletion that is interrupted at each write and then run again.

## Contributing

Open a pull request against `main`. Write each commit subject as `type(scope): subject`, for example `fix(purge): keep the briefs of other projects`. The checks run on Linux and macOS with the oldest and the newest supported Python.

## Limits

- macOS and Linux only, with Python 3.9 or later and FTS5 in its SQLite.
- Search matches words, not meanings.
- The benefit for your work is not measured. A short file that you keep up to date can be enough.
- The credential filter catches common shapes only. Do not record secrets.

## License

[MIT](LICENSE)
