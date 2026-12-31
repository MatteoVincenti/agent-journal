# Set up a development journal for coding agents

This guide is written for a coding agent that sets the journal up for its user. A person can follow it too.

The journal is a folder of Markdown notes outside every repository. Agents search it before they work and record what they learn. One Python script does the mechanical work: search, numbering, links, checks, deletion. There is no server, no database file and no embedding. Obsidian can open the folder, and it is optional.

| File | What it is |
| --- | --- |
| `journal.py` | The tool. Python standard library only. |
| `opencode.js` | The optional [OpenCode plugin](#opencode). Read it before enabling it. |
| `SCHEMA.md` | The shape of the notes and the rules that keep them consistent. |
| `SKILL.md` | The skill that tells an agent how to search and record, and which file to open in each other case. |
| `instructions.md` | The few lines for the global instruction file. |
| `references/keeper.md` | The procedure of the agent that turns waiting briefs into notes. |
| `references/curator.md` | The procedure of the agent that proposes rules from many notes. |
| Other files in `references/` | One case each: a correction, work that several sessions share, an import, a release, the evidence, a translation, a new skill, a project that goes away. |

## Rules for the agent that runs this

1. Read every file listed above before you run or install anything, `journal.py` included. Tell the user if something in it is not what this guide says.
2. Ask the questions in step 1 in one message. Do not choose for the owner.
3. Never overwrite a file of the user. If a target exists, show the difference and ask. During an update, one yes to the version can cover files without local edits, as [Update it](#update-it) says. The only files that step 5 fills in are those of the installed skill that still hold the placeholder.
4. Show the exact text before you change a global instruction file, and wait for a yes.
5. If a check fails, stop and report the command with its output. Do not go on and do not repair it silently.

## Requirements

- macOS or Linux. The lock uses `fcntl`, which Windows does not have; WSL is untested.
- Python 3.9 or later, with FTS5 in its SQLite. This command must print `ok`:

```bash
python3 -c "import sqlite3; sqlite3.connect(':memory:').execute('create virtual table t using fts5(x)'); print('ok')"
```

## Step 1. Choose the vault, clients and languages

Check the existing client instructions and the folder they name before suggesting a new path. Look for an existing journal in any language, including earlier headings such as `# Dev journal`. Keep the current path unless the owner requests a move. Classify the folder first.

- A folder with `tools/journal.py` and `wiki/index.md` is installed. Go to "Update it".
- A folder with `Index.md`, `Schema.md`, `entries/` and individual files in `inbox/` is a legacy journal. Follow "Upgrade a legacy journal".
- For any other existing folder, inspect the contents with the owner before changing anything. Use step 3 only for a new folder.

Also look for a line `## Development journal` in `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md` and `~/.config/opencode/AGENTS.md`. If present, show the user the path, check its layout as above and reuse the answers already given.

1. **Where does the journal live?** Any absolute path the user chooses outside every project repository, for example `~/Journal` or a folder that Obsidian opens. Avoid a folder that a service synchronises, such as iCloud Drive: two machines must not write to it at the same time. It will hold private notes about the user's work.
2. **Which agents use it?** Claude Code, Codex, GitHub Copilot CLI, [OpenCode](#opencode) or [another client](#another-client).
3. **Is there already a journal, a memory folder or a notes section in the instruction files?** If so, agree with the user on what happens to it before you continue.
4. **Which languages do you use for questions?** English is included. For any others, agree on the short ISO 639 codes to put in the vault's `synonyms.md`. Leave the default when the user has no preference.
5. **When should imports and consolidation run?** Offer the defaults of 40 waiting briefs or 72 hours and 20 shared entries per domain. For a new vault, save any requested changes after step 3 using [the threshold command](#check-the-active-thresholds). For an existing vault, keep saved preferences without asking again.
6. **May the journal ask GitHub once a day whether a newer release exists?** Say that this is on by default, that an agent proposes a release and installs it only after a yes, and that GitHub receives the network address of the computer and nothing about the journal. If the answer is no, run `JOURNAL_VAULT="$VAULT" python3 "$SRC/journal.py" update --check off` right after step 3, before any search. The owner can change the choice at any time with `update --check on` or `update --check off`.

## Upgrade a legacy journal

This is a supervised conversion. There is no automatic conversion for arbitrary Markdown formats. Never run the demo or claim the existing inbox. Agree on the client list, project aliases and the status of each type of note. Keep the existing path and the user's import and approval rules.

1. Pause journal writers. Back up the entire folder, including hidden files, and the affected client files outside the vault. Compare the copy against the source. Record counts of pending and imported briefs, entries by status, rules and directed links. Stop if a source is missing or a status has no mapping.
2. Follow steps 2 and 3 in a **new temporary sibling** with no clients attached. Use the original folder only for reading. For each existing entry, use `new` with its original source, author, finding date, evidence, scope and confidence. Keep a map of old filenames to new IDs. Recreate related links and hubs. Keep step 4 templates outside the copy until the final path is ready. Keep approval history, superseded entries and the original log. Never promote a project-specific note during conversion. Mark expired states Unverified until retested.
3. Convert only pending sources with `add --date` using their original finding date. Preserve the old filename and any additional project names in the body. The header records the conversion time and one primary project. Reconcile one source at a time. Stop on refused input or an ambiguous mapping.
4. Run `links --write`, `check`, `stats`, and sample `find` and `read` from matching and unrelated projects in the copy. Reconcile every source and link against the original. Check the original again for concurrent edits. Show the differences to the owner.
5. After approval, move the previous journal files into the backup and put the converted files at the original path. Preserve the editor settings. Regenerate step 4 with the final path, including the schema path, before connecting clients. Follow step 5 and repeat the checks. On failure, restore the previous files and client settings from the backup. Retain the backup and filename map. A second setup should now detect an installed journal.

## Step 2. Get the files

For the [OpenCode plugin](#opencode), use a checkout containing `skills/journal/opencode.js`. Set `SRC` to that checkout's `skills/journal` folder. Use its guide, plugin and vault script together. Skip the release download below.

For both installation and updates, use `~/.agents/skills/journal` after `npx skills add`. The installer replaces the distributed files in this folder on each update. Steps 4 and 5 put the vault path back into the skill and the two procedures. Keep notes and journal settings in the vault.

If you prefer Git, run `git clone --depth 1 --branch v1.12.0 https://github.com/MatteoVincenti/agent-journal` in a new temporary folder. Use the guide and files from the same [published tag](https://github.com/MatteoVincenti/agent-journal/releases). Set `SRC` to the folder containing that guide and `VAULT` to the answer to question 1. Write both paths in full because `~` does not expand inside quotes. An agent's shell may forget variables between calls, so put these lines before every block below.

```bash
SRC="/absolute/path/of/the/folder/with/this/guide"
VAULT="/absolute/path/of/the/journal"
```

Use a shell without a `JOURNAL_VAULT` override for setup and testing. An override can direct commands to another journal. Keep the two paths local to this setup.

## Step 3. Create the journal

```bash
(
set -eu
case "$VAULT" in /*) ;; *) echo "STOP: VAULT must be an absolute path"; exit 1 ;; esac
if [ -e "$VAULT" ] || [ -L "$VAULT" ]; then
  if [ -f "$VAULT/tools/journal.py" ] && [ -f "$VAULT/wiki/index.md" ]; then
    echo "STOP: installed journal, go to 'Update it'."
  elif [ -f "$VAULT/Index.md" ] && [ -f "$VAULT/Schema.md" ] && [ -d "$VAULT/entries" ] && [ -d "$VAULT/inbox" ]; then
    echo "STOP: legacy journal, go to 'Upgrade a legacy journal'."
  else
    echo "STOP: existing folder or link. Inspect it with the owner."
  fi
  exit 1
fi
mkdir -p "$VAULT/tools" "$VAULT/inbox" "$VAULT/raw/entries"
for d in entries guidelines domains topics projects; do mkdir -p "$VAULT/wiki/$d"; done
chmod 700 "$VAULT"
cp "$SRC/journal.py" "$VAULT/tools/journal.py"
printf '# Inbox\n\nBriefs that wait for an import. Add one with `journal.py add`.\n' > "$VAULT/inbox/inbox.md"
printf '# Log\n\nOne line for each import, consolidation and check.\n' > "$VAULT/wiki/log.md"
printf '# Synonyms\n\nWords that mean the same in a search, one group per line, such as:\n\n- package manager: npm, pnpm, yarn\n' > "$VAULT/synonyms.md"
cat > "$VAULT/wiki/index.md" <<'INDEX'
# Development journal

[[inbox/inbox|Waiting briefs]] · [[SCHEMA|Schema]] · [[wiki/log|Log]]

Agents use `tools/journal.py find` and do not read this catalog.

## Guidelines

## Entries

## Domains

## Topics

## Projects
INDEX
JOURNAL_VAULT="$VAULT" python3 "$VAULT/tools/journal.py" check
)
```

The last line must print `0 entries, 0 rules: all checks passed.`

For the additional languages chosen in step 1, add a single line such as `Languages: it, ja` below the heading in `$VAULT/synonyms.md`. Use the owner's codes. With no line, English is the default. Run `python3 "$VAULT/tools/journal.py" synonyms --languages` to check the list. Never use the machine locale as a substitute for the owner's choice.

## Step 4. Fill in the paths

The other files hold the placeholder `{{VAULT}}`. This block writes the finished files to `$VAULT/setup`. It also writes the two agents and the hooks for Claude Code, Codex and Copilot CLI. Their agent files point to the shared procedures. They name no model. Claude Code and Codex use the one of the session, and Copilot its default. OpenCode uses the procedures directly.

```bash
(
set -eu
: "${VAULT:?}" "${SRC:?}"
[ ! -e "$VAULT/setup" ] || { echo "STOP: $VAULT/setup is left from an earlier run. Remove it with the last block of step 5, then repeat."; exit 1; }
mkdir "$VAULT/setup"
python3 - "$SRC" "$VAULT" <<'FILL'
import json, re, sys
from pathlib import Path
source, vault = map(Path, sys.argv[1:])
skill = Path.home() / ".agents" / "skills" / "journal"
(vault / "setup" / "references").mkdir()
for name in ("SCHEMA.md", "SKILL.md", "instructions.md", *(f"references/{path.name}" for path in sorted((source / "references").glob("*.md")))):
    text = (source / name).read_text(encoding="utf-8")
    text = re.sub(r"If this file still holds .*\n\n", "", text)
    text = re.sub(r'(?m)^J="/.*/tools/journal\.py"$', 'J="{{VAULT}}/tools/journal.py"', text)  # A skill filled in for another journal.
    text = text.replace("{{VAULT}}", str(vault))
    (vault / "setup" / name).write_text(text, encoding="utf-8")
AGENTS = {
    "keeper": ("Imports a claimed batch of development journal briefs into the journal as entries. Launch it in the background with the path that `journal.py claim` printed. "
               "It reports contradictions and rules with expired sources to the curator through CONSOLIDATE."),
    "curator": ("Consolidates the entries of one development journal domain into rules of its guideline, or reviews that guideline. Launch it in the background for each domain that journal-keeper reports, "
                "with the domain and any contradictions or source reviews named beside it. It checks the evidence and leaves changed rules in Draft."),
}
# Python compiles a script again at each start but keeps the compiled copy of an imported module. The prompt hook starts for every question.
load = "import sys; sys.path.append(sys.argv.pop(1)); import journal; journal.main()"
run = lambda event, client: f"python3 -I -S -c '{load}' \"{vault / 'tools'}\" hook {event} --client {client}"
HOOKS = {
    "claude": {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": run("prompt", "claude"), "timeout": 3}]}],
                         "PostToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": run("post-tool", "claude"), "timeout": 10}]}],
                         "Stop": [{"hooks": [{"type": "command", "command": run("stop", "claude"), "timeout": 10}]}]}},
    "codex": {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": run("prompt", "codex"), "timeout": 3}]}],
                        "PostToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": run("post-tool", "codex"), "timeout": 10}]}],
                        "Stop": [{"hooks": [{"type": "command", "command": run("stop", "codex"), "timeout": 10}]}]}},
    "copilot": {"version": 1, "hooks": {"postToolUse": [{"matcher": "bash|powershell", "type": "command", "bash": run("post-tool", "copilot"), "timeoutSec": 10}],
                                        "agentStop": [{"type": "command", "bash": run("stop", "copilot"), "timeoutSec": 10}]}},
}
(vault / "setup" / "hooks").mkdir()
for client, content in HOOKS.items():
    (vault / "setup" / "hooks" / f"{client}.json").write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")
for role, description in AGENTS.items():
    name, text = f"journal-{role}", f"Read {skill / 'references' / role}.md and follow it exactly.\n"
    head = f"---\nname: {name}\ndescription: {json.dumps(description)}\n"
    files = {
        f"claude/{name}.md": f"{head}model: inherit\nomitClaudeMd: true\n---\n\n{text}",
        f"codex/{name}.toml": f'name = "{name}"\ndescription = {json.dumps(description)}\ndeveloper_instructions = """\n{text}"""\n',
        f"copilot/{name}.agent.md": f"{head}---\n\n{text}",
    }
    for path, content in files.items():
        (vault / "setup" / path).parent.mkdir(exist_ok=True)
        (vault / "setup" / path).write_text(content, encoding="utf-8")
FILL
if [ ! -e "$VAULT/SCHEMA.md" ]; then cp "$VAULT/setup/SCHEMA.md" "$VAULT/SCHEMA.md"
else cmp -s "$VAULT/setup/SCHEMA.md" "$VAULT/SCHEMA.md" || echo "EXISTS, not changed: $VAULT/SCHEMA.md"; fi
if grep -rn '{{' "$VAULT/setup"; then echo "STOP: a placeholder is left"; exit 1; fi
ls "$VAULT/setup"
)
```

Then show the user the table "Domains and topics" in `$VAULT/SCHEMA.md` and adapt the rows to their work. Keep the section heading and column names. The keeper can register missing domains during imports.

## Step 5. Connect the agents

For [OpenCode](#opencode) alone, set all three switches to `no` in each block. The first block still installs the shared skill.

Set `CLAUDE`, `CODEX` and `COPILOT` to `yes` or `no` from the answer to question 2. The block creates missing files only, and fills in the files of the skill that `npx skills add` leaves with their placeholder. It prints `EXISTS` for a file that differs and that it did not touch: show the user the difference and ask. The procedures stay in `~/.agents/skills/journal`, which Codex and Copilot read directly and Claude Code reads through a link.

```bash
(
set -eu
CLAUDE=yes
CODEX=yes
COPILOT=yes
S="${VAULT:?}/setup"
put() {
  if [ -f "$2" ] && [ ! -L "$2" ] && grep -q '^J="{{VAULT}}/tools/journal.py"$' "$2" &&
     cmp -s "$2" "${SRC:?}/${1#"$S"/}"; then cp "$1" "$2"; echo "filled in: $2"
  elif [ -e "$2" ] || [ -L "$2" ]; then cmp -s "$1" "$2" && echo "already right: $2" || echo "EXISTS, not changed: $2"
  else mkdir -p "$(dirname "$2")"; cp "$1" "$2"; echo "created: $2"; fi
}
shared="$HOME/.agents/skills/journal"
for dir in "$HOME/.agents" "$HOME/.agents/skills" "$shared" "$shared/references"; do
  if [ -L "$dir" ]; then echo "CHECK shared skill directory: $dir"; exit 1; fi
done
put "$S/SKILL.md" "$shared/SKILL.md"
for file in "$S"/references/*.md; do put "$file" "$shared/references/${file##*/}"; done
for name in keeper curator; do
  [ "$CLAUDE" != yes ] || put "$S/claude/journal-$name.md" "$HOME/.claude/agents/journal-$name.md"
  [ "$CODEX" != yes ] || put "$S/codex/journal-$name.toml" "$HOME/.codex/agents/journal-$name.toml"
  [ "$COPILOT" != yes ] || put "$S/copilot/journal-$name.agent.md" "$HOME/.copilot/agents/journal-$name.agent.md"
done
if [ "$CLAUDE" = yes ]; then
  alias_path="$HOME/.claude/skills/journal"
  if [ -L "$alias_path" ] && [ "$alias_path" -ef "$shared" ]; then
    echo "already right: $alias_path"
  elif [ -L "$alias_path" ] || [ -e "$alias_path" ]; then
    echo "CHECK Claude skill link: $alias_path"
  else
    mkdir -p "$HOME/.claude/skills"
    ln -s "$shared" "$alias_path"
    [ "$alias_path" -ef "$shared" ] || { echo "CHECK Claude skill link: $alias_path"; exit 1; }
    echo "linked: $alias_path"
  fi
fi
)
```

For `CHECK shared skill directory`, a directory in the shared path is a link. The block stops before copying files. Confirm the intended destination with the owner and compare the prepared files there manually. Keep a deliberate layout intact.

For `CHECK Claude skill link`, pause the Claude setup. The path may be a separate copy, a broken link or a link to another directory. The block leaves existing destinations alone. Confirm the intended destination with the owner before inspecting that copy, replacing a link or moving anything. Keep any local edits and repeat the check after an approved repair. Treat Claude as unverified until the link resolves to the shared skill.

Show the user `$VAULT/setup/instructions.md`. After a yes, this block adds it at the end of the global instruction files. It prints `EXISTS` for a file that already has the section, also when the text is the same: compare the two and ask only if they differ.

```bash
(
set -eu
CLAUDE=yes
CODEX=yes
COPILOT=yes
section() {
  if [ -f "$1" ] && grep -q '^## Development journal' "$1"; then echo "EXISTS, not changed: $1"; return; fi
  mkdir -p "$(dirname "$1")"
  [ ! -s "$1" ] || { [ -z "$(tail -c 1 "$1")" ] || echo; echo; } >> "$1"
  cat "$VAULT/setup/instructions.md" >> "$1"; echo "added to: $1"
}
[ "$CLAUDE" != yes ] || section "$HOME/.claude/CLAUDE.md"
[ "$CODEX" != yes ] || section "$HOME/.codex/AGENTS.md"
[ "$COPILOT" != yes ] || section "$HOME/.copilot/copilot-instructions.md"
)
```

### Hooks: the loop without relying on memory

The journal waits for a question. Setup registers no startup hook. Claude Code and Codex support the three optional hooks below. GitHub Copilot CLI uses `find` before non-trivial tasks and supports the quote check and stop reminder. Its [file-based prompt hook](https://docs.github.com/en/copilot/reference/hooks-reference#userpromptsubmitted--userpromptsubmit) discards the output.

- At `UserPromptSubmit`, `journal.py hook prompt` reads each question locally from standard input. It skips common greetings and acknowledgements, possible credentials and prompts over 8,192 characters. It first compares the question with the examples that the keeper wrote for each item. For an item without examples it looks for two distinct concepts together, an exact diagnostic or an unambiguous compound keyword. Advice specific to a recorded tool needs that tool's name in the question. General notes remain available. The [schema](SCHEMA.md#operations) explains the scope checks. No extra hook or service is required. The hook returns up to two references within 480 characters, drawn from Approved rules and visible Current, Verified entries with valid dates. If these give nothing, it can suggest one unverified correction of the owner in its own project, marked as such. A miss adds no context. Keep the three-second client timeout. The hook stops the search after two seconds. Check `stats` for `prompt_budget` if a slow search returns nothing.
- `hook prompt` also names a change to a piece of work that this session follows, once and before any suggestion, inside the same 480 characters. It does so after a short message too. Without work that two sessions share it adds nothing.
- After `work open`, `read`, `update` or `close`, Claude Code, Codex and the [OpenCode plugin](#opencode) record the version seen, so later prompts can report changes.
- After a successful shell `add`, all four clients need the command and one Brief ID in the result. Claude Code, Codex and Copilot CLI check quotes against tool results in a readable transcript. OpenCode uses earlier results still in context. Missing or ambiguous receipts and claimed batches are skipped. A match can come from echoed text. Review the source before trusting it.
- At stop, Claude Code, Codex and Copilot CLI need a transcript to ask the agent to propose briefs. The reminder runs once after 40 lines without a saved brief, or the number in `JOURNAL_RETRO_LINES`. OpenCode counts messages in the current context and can remind the agent with the next model request. The agent waits for the owner's approval before saving a brief.

Hook errors are silent. `JOURNAL_HOOK=off` in the environment turns the hooks off. Ask the user which hooks they want for each client. The block below covers Claude Code, Codex and Copilot CLI. Remove unselected events from the generated files in `$VAULT/setup/hooks/` before running the block. Set a client to `no` here if it should have no hooks. The block creates missing files only.

```bash
(
set -eu
CLAUDE=yes
CODEX=yes
COPILOT=yes
H="${VAULT:?}/setup/hooks"
add_hooks() {
  if [ ! -e "$2" ]; then mkdir -p "$(dirname "$2")"; cp "$1" "$2"; echo "created: $2"
  elif cmp -s "$1" "$2"; then echo "already right: $2"
  else echo "MERGE by hand, not changed: $1 into $2"; fi
}
[ "$CLAUDE" != yes ] || add_hooks "$H/claude.json" "$HOME/.claude/settings.json"
[ "$CODEX" != yes ] || add_hooks "$H/codex.json" "$HOME/.codex/hooks.json"
[ "$COPILOT" != yes ] || add_hooks "$H/copilot.json" "$HOME/.copilot/hooks/journal.json"
)
```

For each `MERGE` line, show the user both files. After a yes, add only missing journal commands under each event and keep every other hook and setting. If a journal command for the same event changed, replace it once after review. The form `python3 "$VAULT/tools/journal.py" hook EVENT --client CLIENT` from earlier releases still works. It compiles the script again for each question, so it starts more slowly. Codex runs a new hook only after the user approves it with `/hooks`. Check the status of `UserPromptSubmit` separately. Claude Code and Copilot read the change in a new session.

To check prompt matching, start a fresh session in a project folder and send a greeting. Neither step should add journal context. Ask about two distinctive words from a verified entry title and check the ID in the hook output. Ask about a different entry, then repeat the first question. The new topic should surface its own ID and the repeat should add nothing. `python3 "$VAULT/tools/journal.py" stats` shows aggregate `prompt` calls and output characters. Greetings skipped before search leave no row.

### Another client

A client that reads `~/.agents/skills` finds the skill without more work. For one that does not, link `~/.agents/skills/journal` into its own skill folder. Add the section of `instructions.md` to its global instruction file, if it has one. It needs no agent files: the skill tells a session to give the procedure to a general agent or to follow it itself.

### OpenCode

OpenCode CLI 2.7.0 and 1.19.6 [find the shared skill](https://opencode.ai/docs/skills/#discovery) in `~/.agents/skills/journal`. Follow the [procedure for another client](#another-client) for the keeper and curator. Show the owner `$VAULT/setup/instructions.md` and ask before adding its section once to `~/.config/opencode/AGENTS.md`. Creating that file can [replace the fallback to Claude's global instructions](https://opencode.ai/docs/instructions/#claudemd-fallback). Review any instructions the owner wants to keep.

The optional [plugin](opencode.js) can put note IDs, titles, conditions and changes to shared work in requests to the configured model. It checks quotes after a successful `add` through `shell` in OpenCode 2 or `bash` in OpenCode 1. When the current context reaches 40 messages (`JOURNAL_RETRO_LINES`) with no successful `add` visible, the plugin can send one reminder with the next model request. It does not start another turn. The owner still approves each brief.

1. Use the [source files from step 2](#step-2-get-the-files). Confirm that the vault script comes from the same revision, allowing for reviewed edits the owner approved. Run `python3 "$VAULT/tools/journal.py" hook --help` and look for `opencode` among the client choices. If it is missing, leave the plugin disabled and [update the script](#update-it) with the owner's approval. The published `v1.12.0` script lacks this option.
2. Check the path in the installed skill's `J=` line. The plugin uses that absolute script path unless OpenCode inherits `JOURNAL_VAULT`, which must name the intended vault by its absolute path.
3. Show the owner the script path, plugin and destination. After approval, copy `$SRC/opencode.js` to `~/.config/opencode/plugins/agent-journal.js`, creating the directory if needed. If the file exists, compare it and ask before replacing a different copy. Keep a single copy in the [plugin directories](https://opencode.ai/docs/plugins/#discover). Both versions use the same file. Check it again after updates.
4. Restart OpenCode in a project with a verified note. For OpenCode 2, try `opencode run --standalone` with the question as an argument to start a fresh server. Use two distinctive terms from its title in a question and ask the agent to name any suggested ID before using tools. Compare the ID with the note. If no ID appears, check the script path, client version and plugin loading. A rise in the `prompt` count in `stats` proves that a search ran. Delivery to the model needs a separate check.

To pause the hooks, start OpenCode with `JOURNAL_HOOK=off` in the server’s environment. In OpenCode 2, `JOURNAL_HOOK=off opencode run --standalone` with a question pauses the plugin for that run. To uninstall the plugin, remove only the approved plugin copy and restart OpenCode. The shared skill and journal stay available.

### Remove the working folder

When nothing is left to compare:

```bash
rm -r "${VAULT:?}/setup"
```

## Step 6. Prove that it works

Run this demo only on a new journal. On an existing journal, `claim --force` would also claim pending briefs. The temporary project and process overrides make the output predictable even with an import limit of one. The demo leaves saved thresholds intact.

```bash
(
set -u
J="${VAULT:?}/tools/journal.py"
export JOURNAL_VAULT="$VAULT"
export JOURNAL_IMPORT_BRIEFS=40 JOURNAL_IMPORT_HOURS=72
[ ! -d "$VAULT/setup" ] || { echo "STOP: finish step 5 before testing"; exit 1; }
DEMO="$(mktemp -d)/journal-demo"; mkdir "$DEMO"; cd "$DEMO"
brief() { printf 'What happened: %s\nWhat to do next time: Run the quokka linter before the build.\nEvidence: quokka 1.2.3 printed E42.\n' "$1"; }
fails() { if out="$("$@" 2>&1)"; then echo "WRONG: accepted"; else echo "$out" | head -1; fi; }

echo "1. a complete brief is added";      brief "The quokka linter failed after the build." | python3 "$J" add --author Owner --project journal-demo --type Lesson
echo "2. a brief without evidence";       printf 'What happened: x\nWhat to do next time: y\n' | fails python3 "$J" add --author Owner --project journal-demo
echo "3. a brief with a fake credential"; brief "The password=Example12345678 was rejected." | fails python3 "$J" add --author Owner --project journal-demo
echo "4. this folder finds its brief";    python3 "$J" find quokka linter | grep -c 'Waiting in'
echo "5. other projects do not see it";   python3 "$J" find quokka linter --project another-project | head -1
echo "6. the import is claimed";          python3 "$J" claim --force
cd / && rmdir "$DEMO" "$(dirname "$DEMO")"
)
```

Expected:

1. `Added. 1 briefs waiting, oldest 0 h.` followed by `Brief ID:` and the receipt.
2. `Brief refused: missing 'Evidence:'.`
3. `Brief refused: it holds text that looks like a credential. Describe it without the value.`
4. `1`
5. `No recorded note matches.`
6. `claimed` and a path.

Now test the import with the real agent: launch `journal-keeper` with that path. In Claude Code a new agent file can need a new session. If no agent can be launched, follow `~/.agents/skills/journal/references/keeper.md` yourself. Do this once in each client of question 2 that you can start, or say in the report which one you did not test. When the import ends, run:

```bash
(
set -u
J="${VAULT:?}/tools/journal.py"
python3 "$J" find quokka linter --project journal-demo
python3 "$J" read JRN-1
python3 "$J" check
python3 "$J" purge --project journal-demo
)
```

`find` must show `JRN-1`, `read` must show what to do, and `check` must end with `all checks passed`. A `no-domain` line is a notice. The last command is a dry run: it deletes nothing and ends with a code. Show the list to the user. After a yes, run it again with `--confirm` and the code. It must print `Verified: no file in the vault names it`. If the keeper also marked the note for all projects, the dry run asks to choose: add `--drop JRN-1`. If the dry run prints `BLOCKED`, a line still names the project: remove the name there and run it again. Never edit `journal.py`, `SCHEMA.md` or a note of another project to clear such a line: when the name is also a common word, stop and ask the owner. The topic and domain pages of the demo stay, empty, and the next note is `JRN-2`, because a number is never given twice.

## Step 7. Report

Tell the user, in a few lines: the path of the journal, every file you created or changed outside it, the result of each check of step 6, and what you did not test.

## Daily use

- Before a non-trivial task the agent runs `find` with the tools, the error and the subject, in English. It does the same for a short question about a tool, an error, a behaviour or a setting, even when it thinks it knows the answer.
- The keeper generates synonyms, phrases and inflections during import, even without pending suggestions. If an English search recovers a useful match missed in another language, the agent follows the skill's `read --suggest` guidance.
- The prompt hook compares a question with the examples that the keeper wrote for each item. Earlier reviews keep working. No reimport or new hook configuration is needed. The hook command written by step 4 starts faster than the one from earlier releases, which still works. A broader manual search still uses `find`.
- The prompt hook can reuse eligible note fields in `tools/.prompt-cache` inside the vault. This owner-only file contains private text. A second file, `tools/.prompt-weights`, holds numbers calculated from the examples. Keep both out of Git and public backups. They are safe to remove. Set `JOURNAL_PROMPT_CACHE=off` in the client environment to disable them. The hook still reads vocabulary and checks project scope on every search. Python keeps a compiled copy of the script in `tools/__pycache__`. It holds no notes, and Python replaces it after an update.
- To correct a review that matches unrelated requests, ask the keeper for “Vocabulary only, revise existing vocabulary” with specific IDs. Add “preview only” to inspect the proposed changes before saving them.
- If a suggestion seems unrelated, check the item's conditions and title with `read`. The hook checks applicable tool names in the conditions first. Test a second task on the same tool as well as a question that should match.
- For a project briefing on request, run `python3 "$VAULT/tools/journal.py" context`. It fits the latest verified project entries and the best-supported Approved rules into 1,800 characters. It also reports pending imports and date checks. `find` and `add` continue to report when an import is due.
- When a briefing or search warns about a date, run `review`. If you know the version in use, include `--tool "NAME=VERSION"`. Inspect the evidence before applying flagged advice.
- After approval, run one `add` per shell tool call. Use `review --project NAME --receipt ID` before the next write. Use the optional `Command:` line before `Evidence:` for commands and quote only actual output in the evidence. To inspect missing quotes, add `--transcript /path/to/session.jsonl` to the receipt review if the original log is available. Never repeat a successful write to retry a quote check.
- When the owner corrects the agent, it fixes the work and proposes one brief, following "Record a correction" of the skill. After a yes it runs `add --correction` and `claim --receipt ID` and launches the keeper for that brief alone.
- When a session ends, or the stop hook asks, the agent follows "Close a session" of the skill: at most three briefs, recorded after the owner says yes.
- In a brief, an `Applied:` line says whether a rule or note held. The keeper confirms what holds and sends what fails to the curator.
- When the tool prints "Import due", it runs `claim` and launches the keeper.
- When a search prints `Update available:`, the agent finishes the task, says what the release changes and asks the owner, following "A new release" of the skill.
- When the keeper prints `CONSOLIDATE:` with a domain, launch the curator for that domain with any contradictions and source reviews. A suspended rule needs review even below the consolidation threshold. The curator preserves approved versions before editing. Only the owner selects which new or changed rules to approve. Follow [Review a rule change](references/import.md#review-a-rule-change) through the keeper's vocabulary check. Each successful approval prints the selected batches. A manual shell command leaves those batches for the agent to process.

## Check the active thresholds

Use the trusted script in the vault. The command with no options is read-only, even for a due inbox. A new vault uses 40 waiting briefs or 72 hours since the oldest brief, whichever comes first. The default consolidation limit is 20 Current entries shared across projects in one domain.

```bash
JOURNAL_VAULT="${VAULT:?}" python3 "$VAULT/tools/journal.py" thresholds
```

To save a preference, specify only the options the owner selected. For example, `JOURNAL_VAULT="${VAULT:?}" python3 "$VAULT/tools/journal.py" thresholds --briefs 20 --hours 24 --entries-per-domain 20` sets all three. Expect `Effective: briefs=20 hours=24 entries_per_domain=20` unless a process override applies. No restart is required. `thresholds --reset` clears all stored choices. Use it only on request. No threshold command claims a batch.

The optional `tools/thresholds.json` belongs to the vault. Leave it in place during updates. It is a UTF-8 JSON object up to 4096 bytes with optional keys `briefs`, `hours` and `entries_per_domain`. Use each key once with an integer from 1 to 999999999. If the file is invalid, keep it and inspect the problem with the owner. Correct the data before retrying. Do not follow links or replace an unreadable file.

Use `thresholds --json` to compare `saved` and `effective`. The `environment` list names any of `JOURNAL_IMPORT_BRIEFS`, `JOURNAL_IMPORT_HOURS` and `JOURNAL_CONSOLIDATE_ENTRIES` present in that process. Numeric overrides take priority, with values below one raised to one. An invalid integer falls back to the saved value or distribution default. The command never copies overrides into the file. Check the client environment if two clients disagree.

### Upgrading from a script without the thresholds command

Run this only for an older trusted script, before replacing it. The first line shows the current process values. The second isolates the defaults in that copy, excluding any environment overrides.

```bash
python3 -B - "${VAULT:?}/tools/journal.py" <<'PY'
import os, runpy, sys

for label in ("effective", "script"):
    if label == "script":
        for key in ("JOURNAL_IMPORT_BRIEFS", "JOURNAL_IMPORT_HOURS", "JOURNAL_CONSOLIDATE_ENTRIES"):
            os.environ.pop(key, None)
    j = runpy.run_path(sys.argv[1])
    print(f"{label} briefs={j['CLAIM_COUNT']} hours={j['CLAIM_HOURS']} entries_per_domain={j['CONSOLIDATE_COUNT']}")
PY
```

If a comparison with the matching tag confirms local edits to those defaults, use the new trusted script to store only the edited numbers **before** replacing the old script. If a preference file already exists, preserve it and resolve any disagreement with the owner. Keep client overrides separate. Unmodified older scripts require no conversion.

For example, use the following command only when the old script had all three custom defaults shown here. Substitute the owner's numbers and omit options for unchanged defaults. Verify the saved values before installing the unmodified script.

```bash
JOURNAL_VAULT="${VAULT:?}" python3 "${SRC:?}/journal.py" thresholds --briefs 20 --hours 24 --entries-per-domain 8
```

## Update it

1. Recover `VAULT` and the selected clients from the existing global instructions. Skip step 3 and the demo in step 6. The demo would claim pending briefs. Run `python3 "$VAULT/tools/journal.py" --version` and `python3 "$VAULT/tools/journal.py" check`. [Check the active thresholds](#check-the-active-thresholds) in each available client. For versions before 1.6, use the [older script check](#upgrading-from-a-script-without-the-thresholds-command) instead.
2. Compare `$VAULT/tools/journal.py` with `skills/journal/journal.py` from the **tag matching the vault version**. A freshly downloaded skill may already be newer. [Find local edits](#find-local-edits) does it for the script and the skill. Record what it shows. Environment settings still apply after an update if the client keeps passing them. If you still need to run `npx`, save custom edits to the skill outside its installation folder first.
3. Use the target release already downloaded with `npx` or Git. If you still need it, choose a [published tag](https://github.com/MatteoVincenti/agent-journal/releases) with the owner and run the README install command with that tag. For the [OpenCode plugin](#opencode), use the agreed checkout instead. Set `SRC` as in [Get the files](#step-2-get-the-files). Read the new guide and the files it lists. Compare `python3 "$SRC/journal.py" --version` with the vault version. Confirm any downgrade with the owner.
4. [Fill in the paths](#step-4-fill-in-the-paths) even if the versions match. The installer may have restored the placeholders. Reapply any agreed skill edits to the prepared files in `$VAULT/setup`. Compare them with their destinations. A file is without local edits when it matches the version of the installed release with the same paths filled in.
   - If the owner has already said yes to this version, for example after an `Update available:` line, that yes covers the script and the skill files without local edits. Replace those and list them in the report.
   - In every other case, show the differences and ask before replacing. Always do so for a file with local edits, for the owner's global instruction files, for client settings and for `SCHEMA.md`.
5. Compare the new script with the installed copy. If they differ, use the result of the comparison in item 2. Resolve any uncertainty about local edits with the owner before replacing the script.
   - **No local edits.** Show the diff and wait for approval, unless the yes to this version covers it as in item 4. Then run `cp "$SRC/journal.py" "$VAULT/tools/journal.py"`.
   - **Local edits.** Move legacy threshold edits into vault preferences as described above. Keep `tools/thresholds.json` outside the update. For any other approved edits run `cp "$SRC/journal.py" "$VAULT/setup/journal.py"` and reapply only those other edits to that copy. Show the differences against the release and the installed script. After approval install the reviewed copy. If only thresholds changed, install the unmodified release script.
   - **From a version before 1.11.** Before you replace the script, tell the owner that the new one asks GitHub once a day for the number of the latest release, as question 6 of [step 1](#step-1-choose-the-vault-clients-and-languages) describes. If they do not want it, run `JOURNAL_VAULT="$VAULT" python3 "$SRC/journal.py" update --check off` first. A later update keeps the choice.
6. [Connect the selected clients](#step-5-connect-the-agents). Resolve each `EXISTS` or `MERGE` with the agreed changes. Keep the vault's domain table, notes, pending briefs and synonyms. Preserve unrelated instructions and hooks. Leave the working folder in place until verification passes.
7. Verify that `SKILL.md`, `references/keeper.md` and `references/curator.md` name `$VAULT/tools/journal.py`, that every file that `SKILL.md` links exists, the client profiles point to the installed procedures and any enabled hooks use the vault script. Run `python3 "$VAULT/tools/journal.py" --version` and `python3 "$VAULT/tools/journal.py" check`. Repeat the threshold check in each client and compare with the recorded values. Report the installed version, results and any client you could not check. Resolve unexpected differences before you [remove the working folder](#remove-the-working-folder) and any temporary clone.

For an earlier test build, remove only the approved `python3 "$VAULT/tools/journal.py" hook session-start --client CLIENT` command from `SessionStart` or Copilot's `sessionStart`. Keep other commands in the same group. Drop a group or event only if it becomes empty. The updated script silently accepts any remaining legacy startup calls.

Update the keeper procedure and the vault script together. Preserve `synonyms.md`, including any `Languages:`, `Operation`, `Cue`, `Examples` and `Everyday` lines, and all pending suggestions. Check the vocabulary section of the vault schema against the new one. Run `python3 "$VAULT/tools/journal.py" synonyms --languages` and `python3 "$VAULT/tools/journal.py" vocabulary --limit 1`. The second command reports the outstanding count and at most one item for this project. Both checks are read-only.

No migration or forced import is required. Each regular import reviews up to 20 earlier eligible entries or Approved rules after new work. Items reviewed by a release before 1.6.1 keep their expressions and count as pending until the keeper writes examples for them. The keeper can review specific IDs between imports or work through a backlog on request with “Vocabulary only, catch up”. Confirm progress with `vocabulary --all-projects --coverage`. Keep the instructions for review and the owner's import thresholds intact.

When upgrading from a version before 1.3, check that the vault's `SCHEMA.md` still has the heading `## Domains and topics` and the columns `Domain`, `Rule ID prefix`, `Scope` and `Topics` in that order. Keep the owner's rows. Show any proposed heading changes to the owner before editing. Existing entries need no migration.

When upgrading from 1.1 to 1.2 or later, expect step 5 to print `EXISTS` for the agent files and for the section in each global instruction file. The profiles now allow web search and MCP tools for limited evidence checks. The global instructions are shorter. Show each difference to the owner and replace files only after approval. Offer the optional hooks described in step 5. Existing entries and briefs stay valid without migration. The fields `confirmed`, `models`, `valid_until` and `Grounding:` are optional.

From 1.0 to 1.1 the procedures move from `~/.claude/agents` to the skill, and the agent files become short pointers without a model. Step 5 prints `EXISTS` for the old profiles. Replace them after the user agrees. Entries and briefs stay valid.

### Find local edits

`npx` replaces the whole skill folder. Run this block before it. It downloads the installed release into a temporary folder, compares it with the vault script and the skill, shows each difference and changes nothing.

```bash
(
set -eu
: "${VAULT:?}"
CLEAN="$(mktemp -d)"; trap 'rm -rf "$CLEAN"' EXIT
RELEASE="v$(python3 "$VAULT/tools/journal.py" --version | cut -d' ' -f2)"
git -c advice.detachedHead=false clone -q --depth 1 --branch "$RELEASE" https://github.com/MatteoVincenti/agent-journal "$CLEAN/release"
python3 - "$CLEAN/release/skills/journal" "$VAULT" "$RELEASE" <<'EDITS'
import difflib, re, sys
from pathlib import Path
release, vault, tag = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
skill, claude = (Path.home() / folder / "skills" / "journal" for folder in (".agents", ".claude"))
installed = [skill] + [claude] * (claude.is_dir() and claude.resolve() != skill.resolve())  # Claude Code can have a copy of its own.
def lines(path):
    text = re.sub(r"If this file still holds .*\n\n", "", path.read_text(encoding="utf-8"))
    return text.replace("{{VAULT}}", str(vault)).splitlines()
def files(folder):
    return {str(path.relative_to(folder)) for path in folder.rglob("*") if path.is_file() and "__pycache__" not in path.parts}
pairs = [(vault / "tools/journal.py", release / "journal.py")] + [(folder / name, release / name) for folder in installed for name in sorted(files(release))]
edits = 0
for mine, clean in pairs:
    if not mine.is_file():
        print(f"MISSING: {mine}")
    elif lines(mine) != lines(clean):
        edits += 1
        print(f"EDITED: {mine}", *difflib.unified_diff(lines(clean), lines(mine), tag, "installed", n=1, lineterm=""), sep="\n")
for path in (folder / name for folder in installed for name in sorted(files(folder) - files(release))):
    edits += 1
    print(f"ADDED: {path}")
print(f"{edits} local edits since {tag}.")
EDITS
)
```

If the installer has already replaced the skill, only the line about the vault script counts. A `MISSING` line is normal for a client that does not use the shared folder.

### Diagnose an incomplete update

Compare only files and clients the owner selected. Start with the first uncertain step. Inspect untrusted files as data. Never run a script to establish whether it can be trusted.

| Observation | Next check |
| --- | --- |
| The shared skill matches the new release. The vault script still matches the old release. | The download succeeded. Compare the active script with both trusted tags and return to step 5 of [Update it](#update-it) for approval. |
| The installed skill, the keeper or the curator procedure still has a path placeholder. | Compare the three prepared files with the installed copies. Preserve local changes before filling paths. |
| Claude reports `CHECK Claude skill link`. | Confirm the intended shared directory before inspecting any other target. A matching filename is insufficient. |
| A profile points to the right procedure but a requested hook names an old vault. | Compare the specific client, event and command. Review only the relevant differences with the owner. Confirm trust and execution separately after any approved correction. |
| A clone installed only `SKILL.md` and `references/`, or Copilot lacks a prompt hook. | These are supported configurations. Check only the chosen clients and events. |
| Clients disagree on thresholds. | Compare [saved and effective values](#check-the-active-thresholds). Check the named environment overrides and confirm the vault path before changing anything. |
| A hook is configured but a question produced no suggestion. | A terminal setting cannot prove what a client inherited. Check trust, invocation, delivery and the question's relevance separately. Record unobserved stages as unknown. |
| The original tag is unavailable or settings are unreadable. | Record what differs, keep the files and request the missing evidence. Do not infer the cause or remove a file. |

Report the last verified step and the next check. A successful vault `check` does not establish that a client loaded the intended files.

### Check for leftover files

Compare the installed skill with a clean copy of the target tag. Allow for the vault path filled into `SKILL.md`, `references/keeper.md` and `references/curator.md`. If Claude Code is enabled, verify that its link resolves to the shared skill. For each selected client among Claude Code, Codex and Copilot CLI, check for one keeper, one curator and one journal command per enabled hook event. Keep unrelated commands.

OpenCode uses the shared procedures without separate agent profiles. If the owner enabled the [plugin](#opencode), compare the single installed copy with `$SRC/opencode.js` and check its vault path again.

If an extra file appears, compare its path and contents with the previous release before treating it as obsolete. Preserve unknown files and local edits. Remove only confirmed obsolete journal files approved for removal. Keep the active skill, the installer’s lock file and the vault. Clearing the global npm cache is unnecessary.

## What the tool touches

`journal.py` keeps notes and usage counts in the journal folder. The counts include the IDs of the notes that agents receive or open. `stats --notes --log off` stops recording them. It runs `git` in the current folder to recognise the project and, for a piece of work, to note the folder, the branch, the commit and the number of files not committed. `projects --refresh` also runs `gh`, which asks GitHub for the current name of a repository. `find` asks GitHub for the number of the latest release at most once a day, and `update` asks at once. `update --check off` stops the daily request. The request holds no project, note, path or installed version. GitHub receives the network address of the computer, as for any visit. Nothing else uses the network. The variable `JOURNAL_VAULT` points the tool to another journal.

Prompt matching reads no transcript and saves no prompt text. When the client supplies a session ID, the prompt hook keeps up to 256 hashes of client, session and delivered note ID in a private `journal-seen-*` file per vault in the system temporary directory. Repeats are possible if the file is unavailable, removed or full. It is safe to remove. A similar file, `journal-work-*`, holds what a session has seen of each piece of work that it opened, read or changed: a hash of client and session, the ID, a code and the number of decisions. The post-tool hook writes it and the prompt hook uses it to name a change by another session. It keeps the latest 256 rows. Without its row a session hears about no change until it reads the work again.

The keeper saves generic vocabulary from eligible entries in `synonyms.md`. The optional `Languages:` line holds the owner's preferences. Only `read` with `--suggest` queues generic term pairs in `inbox/synonym-candidates.md`. Optional `--language` records a short code. Codes of accepted suggestions apply to that import only. The queue file disappears after the last review. To opt out of suggestions from questions, tell the agent to omit `--suggest`. No new hook or service is required.

For Claude Code, Codex and GitHub Copilot CLI, the post-tool and stop hooks read the session transcript locally. The [Copilot CLI post-tool event](https://docs.github.com/en/copilot/reference/hooks-reference) can omit the transcript path. After a successful `add`, the hook then checks [`session-state/<sessionId>/events.jsonl`](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#session-state) under `COPILOT_HOME` or `~/.copilot`. It skips a missing log, a link or a mismatched session header.

Copilot CLI can start a hook while earlier results still wait to be written. Before counting a quote as missing or prompting the agent, the hook waits up to one second for its matching event in the log. If the event never appears, the hook stays silent. The stop hook creates an empty marker in the system temporary directory to avoid asking twice.

The [OpenCode plugin](#opencode) passes earlier successful tool results from the current model context to the local script in memory. In OpenCode 2 the plugin checks the session’s directory through the client API and only counts results it saw complete during this turn. It never requests session history. Compaction can remove evidence or a previous `add` from view. The plugin skips comparison if the results exceed 1,024 outputs or 2 MiB. Check the original evidence if a comparison is missing or incomplete. Never resubmit the brief.

## Remove it

Remove the journal commands from the three hook configurations first. If installed, remove the [OpenCode plugin](#opencode). Keep other hooks and settings. Check for local adapters and remove only the entries that the owner chose to uninstall. Restart the affected clients.

1. In `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md` and `~/.config/opencode/AGENTS.md`, delete the section from the line `## Development journal` to the line before the next `## ` heading, or to the end of the file.
2. Remove the skill with `npx skills remove journal -g`. If it was installed from a clone, delete `~/.agents/skills/journal` and the link `~/.claude/skills/journal`.
3. Delete `journal-keeper.md` and `journal-curator.md` in `~/.claude/agents`, the two `.toml` files with the same names in `~/.codex/agents`, and the two `.agent.md` files in `~/.copilot/agents`.
4. Delete the journal folder, after the user has said that its notes can go.

Folders that the setup created, such as `~/.codex/agents`, and a `~/.codex/AGENTS.md` that held nothing else can be left empty. The hooks can also leave small files named `journal-seen-*`, `journal-work-*` and `journal-retro-*` in the system temporary directory. They are safe to delete. Nothing else was written.

## Limits

- The notes are only as good as what the agents record. A rule needs a reader before it becomes Approved.
- Search matches words, not meanings. Record notes in one language and use the exact names of tools and errors.
- The credential filter catches common shapes. It does not replace care.
- `purge` cannot reach backups, synchronised copies or the session histories of the agents.
- With the agent files of version 1.1, a full import was run in Claude Code only. Codex lists both agents. The files for GitHub Copilot CLI follow its documentation and have not run an import yet.
- Nobody has measured how many errors the journal prevents.
