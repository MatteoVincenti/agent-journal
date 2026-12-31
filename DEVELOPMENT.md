# Developing Agent Journal

Run the commands below from the repository root on macOS or Linux. You need Git, Bash and Python 3.9 or later with [SQLite FTS5](skills/journal/SETUP.md#requirements). The Python tests run without installing a skill, a coding client or Node.js. Only the [browser tests](#test-the-project-page) of the project page need Node.js.

## Choose the right copy

| Location | Role |
| --- | --- |
| [`skills/journal/`](skills/journal/) | Source for the distributed skill. Edit the script, templates and procedures here. |
| `~/.agents/skills/journal/` | Shared skill in a user's home directory. The installer can replace this whole directory, including files with the vault path filled in. |
| `$VAULT/tools/journal.py` | Script the configured clients run. Downloading a skill leaves this copy in place until the agent completes [the update](skills/journal/SETUP.md#update-it). |
| `$VAULT/tools/thresholds.json`, `$VAULT/tools/update.json` | Optional owner preferences. A release must leave the files in place. |

The [test suite](tests/test_journal.py) creates a temporary home and vault. It runs shell blocks from [SETUP.md](skills/journal/SETUP.md) and points the tool at invented notes. Keep those blocks in the guide when editing the surrounding text.

## Work with a coding agent

Start with [AGENTS.md](AGENTS.md). Claude Code imports the same map. Read the [architecture](docs/rules/development/architecture.md) and [code design](docs/rules/development/code-design.md) rules for Python changes.

| Task | Repository procedure |
| --- | --- |
| Change a mapped document | [write-document](.agents/skills/write-document/SKILL.md) |
| Prepare or publish a release | [publish-release](.agents/skills/publish-release/SKILL.md) |
| Draw, inspect or record an image | [prepare-image](.agents/skills/prepare-image/SKILL.md), or [design-logo](.agents/skills/design-logo/SKILL.md) for a logo |
| Review a patch | [review-change](.agents/skills/review-change/SKILL.md) and the [code reviewer](.claude/agents/code-reviewer.md) |
| Check a user-facing explanation | [Copy reviewer](.claude/agents/copy-reviewer.md) and [editorial criteria](docs/rules/content/editorial-direction.md) |
| Prepare or review a requested visual prototype | [build-page](.agents/skills/build-page/SKILL.md), [review-page](.agents/skills/review-page/SKILL.md) and the [page reviewer](.claude/agents/page-reviewer.md) |
| Change, test or publish the project page | [Page folder](site/README.md), [publish-page](.agents/skills/publish-page/SKILL.md) and the [browser test rule](docs/rules/development/test-web-pages.md) |
| Compare two versions of the search | [test-search](.agents/skills/test-search/SKILL.md) |
| Check an installation in a client | [verify-client](.agents/skills/verify-client/SKILL.md) |
| Update optional tools | [update-skills](.agents/skills/update-skills/SKILL.md) and the [source inventory](vendor/README.md) |

Claude Code links to the same contributor skills Codex reads, except for the client-specific Impeccable playbook. Each skill holds the guides, templates and examples of its task, and `docs` holds what several tasks share, as [the rule](docs/rules/skills/write-skills-agents-and-hooks.md) says. The requests that try a skill are in its `evals` folder. Optional tools use the [design guide](docs/guides/design/choose-design-tools.md) and require no change to the Python product. Review the [limits of each check](docs/caveats/what-the-checks-prove.md).

For an independent code review, give `code-reviewer` the purpose and the complete diff, including new files. The [Codex profile](.codex/agents/code-reviewer.toml) directs the reviewer to the same instructions. Verify effective tool permissions in the client. The reviewer has no authority to approve or merge. For parallel changes use [an isolated worktree](docs/rules/git/keep-worktrees-inside.md).

## Lint Python

Use a project virtual environment for [Ruff](https://docs.astral.sh/ruff/configuration/). The [configuration](ruff.toml) targets Python 3.9. It checks imports, common mistakes such as loop variables captured by a function, and unused rule suppressions.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-dev.txt
.venv/bin/python -m ruff check --no-cache .
```

Keep the environment outside the distributed skill. Inspect each suggested correction and run the affected tests.

## Check the staged files

After staging the intended files, run the same check as Linux CI from the root of a trusted checkout.

```bash
sh .githooks/pre-commit
```

The [hook](.githooks/pre-commit) checks whitespace and staged drafts, copies the Git index to a temporary directory with LFS downloads disabled, then runs Ruff, the documentation and [kit checks](.agents/skills/prepare-image/references/check-and-record.md) and the [repository tests](tests/test_repository.py). It removes its temporary directory on exit. It uses `.venv/bin/python` when available and otherwise `python3` on `PATH`. Run the [full suite](#run-the-full-suite) separately.

To opt in on every commit, first inspect `git config --get core.hooksPath` and `git rev-parse --git-path hooks/pre-commit`. In a regular clone using the default hooks directory with no existing pre-commit hook, run `ln -s ../../.githooks/pre-commit .git/hooks/pre-commit`. Remove only that link to opt out. If a hooks directory is already configured or a hook exists, run the command manually. Preserve Git LFS and any local hooks.

## Test an update

Run the ten checks for [updating a journal with a pending brief](docs/stories/update-an-existing-journal.md).

```bash
python3 -m unittest discover -s tests -v \
  -k test_the_guide_works_from_an_empty_folder \
  -k test_the_guide_checks_thresholds \
  -k test_thresholds_ \
  -k test_setup_reports_a_divergent_claude_skill \
  -k test_setup_checks_the_shared_destination \
  -k test_reinstalling_the_skill \
  -k test_update_from_a_clone
```

Look for ten test names and a final `OK`. The tests exercise initial setup, redirected skill paths, threshold precedence, validation, reset, legacy settings, reinstallation and an update from a clone. The reinstall test copies the templates twice to simulate the installer. It cannot tell which skills `npx` offers or whether a running client has loaded its hooks.

## Test evidence review

Use the [impact story](docs/stories/review-evidence-impact.md) to compare the additional view with ordinary review on the same invented inputs.

```bash
python3 -m unittest discover -s tests -p test_journal.py -k test_impact -k test_review_
```

Check exact source links separately from decisions about a tool's relevance. Confirm the standard text and JSON, search eligibility and approval state still agree with the baseline.

## Check the documentation

Before editing, run `python3 scripts/docs.py --for PATH` with one or more repository-relative paths. Read the [metadata rule](docs/rules/documentation/document-metadata.md) and follow the [map procedure](.agents/skills/write-document/references/relations-and-map.md). Run the first command when the [map](AGENTS.md#documentation-map) needs updating. The second runs offline and leaves the checkout untouched.

```bash
python3 scripts/docs.py --write
python3 scripts/docs.py --check
```

Review the change in `AGENTS.md` and commit it with the documents. CI runs `--check` once on Linux. To test the checker itself, run `python3 -m unittest discover -s tests -p test_docs.py`.

The checker verifies that a story names existing tests. Run those tests to check the behaviour. For changes to retrieval, see [Test search](.agents/skills/test-search/SKILL.md).

## Test the project page

After a change to the [page](site/README.md), build it and compare it with the repository. Both commands use the Python standard library.

```bash
python3 site/source/make.py
python3 -m scripts.check_page
```

The browser tests need Node.js 20 or later, Google Chrome and the WebKit build of Playwright. Install them once for each Playwright version. The second command downloads WebKit into the browser cache of your account.

```bash
npm ci --ignore-scripts --prefix site
(cd site && npx --no -- playwright install webkit)
```

Run them with:

```bash
(cd site && npx --no -- playwright test)
```

The last line gives the number of tests passed. Add `--project desktop --project mobile` if WebKit is not installed, and say so in the pull request. CI runs those two projects. Remove `site/node_modules` and `site/.playwright-results` when you no longer need them. Git ignores both.

The [story](docs/stories/understand-and-install-from-the-page.md) lists what each test covers and what a person still has to look at.

## Run the full suite

```bash
python3 -m unittest discover -s tests
```

This takes several minutes. To run the same tests in parts at the same time, give the number of parts, up to the cores of your computer. The last line must be `Every part passed.`

```bash
python3 -m scripts.run_tests 4
```

With `unittest`, add `-v` to see each test name. To run one test, add `-k` followed by its method name. Check the count because an unmatched filter runs zero tests.

Repeat with the oldest and newest supported interpreters you have. Put the matching `python3` first on `PATH` because the guide also invokes it from Bash. [CI](.github/workflows/test.yml) runs both versions on Linux and macOS, each in two parts.

Run as a regular user with a writable temporary directory that permits execution. One test expects a write to fail in a read-only directory. Another runs a temporary script. If you have personal `JOURNAL_*` overrides, use a clean shell for the default tests.

## Test the OpenCode plugin

The [event tests](tests/test_opencode.py) run in the ordinary Python suite. Use the
[CLI test](tests/opencode_live.py) to check which suggestions actually reach a
model request. Run it from the repository root in a disposable Linux environment
with Python 3.9 or later with SQLite FTS5, Bash, Git and the official OpenCode CLI
2.7.0 or 1.19.6 for that platform. For 1.19.6 put ripgrep on `PATH` so the
client can load the skill offline. Run as a regular user with a writable
temporary directory and loopback.
Leave credentials and personal folders outside. External network access can be
disabled once the executable is available.

Set `OPENCODE_BIN` to the absolute path of that executable, for example
`/lab/opencode` in the test container.

```bash
OPENCODE_BIN=/lab/opencode python3 tests/opencode_live.py
```

The test prepares an invented vault, installs the plugin in a temporary home and
starts a provider on loopback. Run it once per version. OpenCode 2 uses
`--standalone` to keep the server inside that run. The test loads the shared
skill before installing the plugin, then checks the outgoing context with and without
the plugin, repeated questions, project isolation, the stored quote count,
the reminder and a change to shared work. Look for `OpenCode plugin checks passed with a scripted loopback model.`
The provider prescribes shell calls. A real model's decision to use a suggestion
needs a separate observation. See the [OpenCode story](docs/stories/use-opencode.md).

For the [adapter checks](tests/opencode_plugin.mjs), run `node --test tests/opencode_plugin.mjs`
with Node 22.17 or later in the same environment. They substitute a temporary
Python module to test the deadline, malformed replies, session isolation and
limits on tool output. OpenCode itself loads the plugin without a separate Node installation.

## Check the installer or a live client

When a change affects what the installer finds or how a client loads the skill, use a disposable account or an isolated test environment with its own home, client settings and invented vault. Keep personal notes and credentials out of it.

- For the installer, follow the [README](README.md#set-it-up-with-your-agent) with a published tag. Record the tag and installer version. Check that the installer offers only `journal` and compare the files with that tag before filling in paths.
- Before a release, run `npx skills add /absolute/path/to/checkout --list` in the isolated account with `INSTALL_INTERNAL_SKILLS` unset. Expect only `journal`. Run the README command twice with that checkout path in place of the tagged source. Each time compare every file with `skills/journal/` and check the client links. A local test cannot confirm that a remote tag resolves.
- To test a pushed branch in the isolated account, replace the tagged source with `'MatteoVincenti/agent-journal#fix/example'` using your branch name. With skills CLI 1.12.2, `@fix/example` can select the default branch even when installation succeeds. Before filling paths, compare `skills.journal.ref` and `skills.journal.commit` in `~/.agents/.skill-lock.json` with the branch name and `git rev-parse HEAD` of your pushed checkout. Run `diff -ru skills/journal "$HOME/.agents/skills/journal"` from that checkout. Expect no differences. Stop on any mismatch and keep the active installation untouched.
- For an update, use the [story's manual checks](docs/stories/update-an-existing-journal.md#manual-checks). Keep the first installation demo out of an existing vault.
- For a client, follow the [hook checks](skills/journal/SETUP.md#hooks-the-loop-without-relying-on-memory) in a fresh session. Record which clients you actually ran.

The suite removes its temporary home on completion. Remove only the test files and environments you created for manual checks. Review `git status --short` before submitting the change.
