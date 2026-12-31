"""Guard the boundary between the public skill and the development checkout."""

import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/journal"
TOOL = SKILL / "journal.py"


class RepositoryTest(unittest.TestCase):
    def test_only_the_journal_is_distributed(self):
        expected = {"SKILL.md", "SETUP.md", "SCHEMA.md", "instructions.md", "journal.py", "opencode.js",
                    "references/corrections.md", "references/curator.md", "references/evidence.md", "references/evolve.md",
                    "references/import.md", "references/keeper.md", "references/projects.md", "references/release.md",
                    "references/translations.md", "references/work.md"}
        self.assertEqual([SKILL], list((ROOT / "skills").iterdir()))
        actual = set()
        for path in SKILL.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file() and "__pycache__" not in path.parts:
                actual.add(path.relative_to(SKILL).as_posix())
        self.assertEqual(expected, actual)
        self.assertIn("\nname: journal\n", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertRegex((ROOT / "README.md").read_text(encoding="utf-8"), r"npx skills add .* --skill journal ")

    def test_the_journal_skill_stays_short_and_opens_every_case(self):
        """Clients load SKILL.md again after each summary of a conversation. A rare case belongs in references."""
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertLess(len(text), 10_000)
        cases = {path.name for path in (SKILL / "references").glob("*.md")} - {"keeper.md", "curator.md"}
        rows = re.findall(r"(?m)^\| (.+) \| \[(.+)\]\(references/(.+)\) \|$", text)
        self.assertEqual(cases, {name for _, _, name in rows})
        self.assertEqual(len(cases), len(rows))
        for _, title, name in rows:
            case = (SKILL / "references" / name).read_text(encoding="utf-8")
            self.assertTrue(case.startswith(f"# {title}\n"), name)
            # The path of the vault is filled in once. A second copy could point somewhere else.
            self.assertIn("`$J` is the path at the start of [SKILL.md](../SKILL.md).", case)
            self.assertNotIn("{{VAULT}}", case)
        named = "".join((SKILL / name).read_text(encoding="utf-8") for name in ("journal.py", "instructions.md"))
        for title in set(re.findall(r'ollow \\?"([A-Z][a-z ]+)\\?" in the `?journal`? skill', named)):
            self.assertIn(title, text)

    def test_vault_tool_runs_on_its_own(self):
        tree = ast.parse(TOOL.read_text(encoding="utf-8"))
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0, "relative import in the distributed script")
                modules.add(node.module.split(".")[0])
        if hasattr(sys, "stdlib_module_names"):
            self.assertFalse(modules - sys.stdlib_module_names, modules - sys.stdlib_module_names)
        with tempfile.TemporaryDirectory() as folder:
            copy = shutil.copyfile(TOOL, Path(folder) / TOOL.name)
            result = subprocess.run([sys.executable, "-I", "-S", str(copy), "--version"], cwd=folder,
                                    env={"HOME": folder, "JOURNAL_VAULT": folder}, capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertRegex(result.stdout, r"\d+\.\d+\.\d+")

    def test_prompt_decisions_stay_independent_of_clients_and_vault_files(self):
        tree = ast.parse(TOOL.read_text(encoding="utf-8"))
        definitions = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        # Follow calls to named helpers. Ranking may use an in-memory SQLite connection.
        pending = {"prompt_eligible", "prompt_matches"}
        seen = set()
        boundaries = {"open", "print", "sys", "os", "subprocess", "Path", "tempfile", "VAULT", "WIKI", "locked"}
        while pending:
            name = pending.pop()
            seen.add(name)
            uses = {node.id for node in ast.walk(definitions[name]) if isinstance(node, ast.Name)}
            self.assertFalse(uses & boundaries, f"{name} uses {uses & boundaries}")
            for call in (node for node in ast.walk(definitions[name]) if isinstance(node, ast.Call)):
                if isinstance(call.func, ast.Name) and call.func.id in definitions and call.func.id not in seen:
                    pending.add(call.func.id)
                if isinstance(call.func, ast.Attribute) and call.func.attr == "connect":
                    self.assertTrue(call.args and isinstance(call.args[0], ast.Constant))
                    self.assertEqual(call.args[0].value, ":memory:", name)

    def test_internal_skills_have_one_home_and_evaluation_cases(self):
        skills = ROOT / ".agents/skills"
        names = {path.name for path in skills.iterdir() if path.is_dir()}
        self.assertEqual(names, {path.name for path in (ROOT / ".claude/skills").iterdir() if path.is_dir()})
        self.assertTrue(names)
        for name in sorted(names):
            with self.subTest(skill=name):
                folder = skills / name
                claude = ROOT / ".claude/skills" / name
                if name == "impeccable":
                    self.assertIn("vendor/skills/impeccable-claude/UPSTREAM.md",
                                  (claude / "SKILL.md").read_text(encoding="utf-8"))
                    self.assertIn('internal: "true"', (claude / "SKILL.md").read_text(encoding="utf-8"))
                    self.assertEqual((folder / "scripts").resolve(strict=True), (claude / "scripts").resolve(strict=True))
                else:
                    self.assertEqual(folder, claude.resolve(strict=True))
                header, body = (folder / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 1)
                self.assertIn(f"\nname: {name}\n", header)
                self.assertRegex(header, r"(?m)^description: .{1,1024}$")
                self.assertIn('metadata:\n  internal: "true"', header)
                self.assertLess(len(body.split()), 500)
                cases = json.loads((folder / "evals/evals.json").read_text(encoding="utf-8"))
                self.assertEqual(name, cases["skill_name"])
                self.assertGreaterEqual(len(cases["evals"]), 3)
                for case in cases["evals"]:
                    self.assertTrue(case["prompt"] and case["expected_output"] and case["assertions"])

    def test_optional_skill_sources_and_client_bindings(self):
        base = ROOT / "vendor/skills"
        pins = json.loads((base / "sources.json").read_text(encoding="utf-8"))
        self.assertEqual(set(pins), {path.name for path in base.iterdir() if path.is_dir()})
        for name, pin in pins.items():
            with self.subTest(source=name):
                folder = base / name
                digest = hashlib.sha256()
                for path in sorted(folder.rglob("*")):
                    self.assertFalse(path.is_symlink())
                    self.assertNotEqual(path.name, "SKILL.md", "The installer must never discover an upstream copy")
                    if path.name == ".DS_Store" or "__pycache__" in path.parts:
                        continue
                    if path.is_file():
                        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
                        digest.update(hashlib.sha256(path.read_bytes()).digest())
                self.assertEqual(pin["sha256"], digest.hexdigest())
                wrapper = (ROOT / ".claude/skills/impeccable" if name == "impeccable-claude"
                           else ROOT / ".agents/skills" / name)
                self.assertIn(f"vendor/skills/{name}/UPSTREAM.md", (wrapper / "SKILL.md").read_text(encoding="utf-8"))
                for path in folder.iterdir():
                    if path.is_dir() and path.name != "evals" and (name, path.name) != ("impeccable-claude", "agents"):
                        self.assertEqual(path, (wrapper / path.name).resolve(strict=True))
        for client, variant, ext in (("codex", "impeccable", "toml"), ("claude", "impeccable-claude", "md")):
            roles = sorted((base / variant / "agents").glob(f"*.{ext}"))
            self.assertEqual(5, len(roles))
            for path in roles:
                self.assertEqual(path, (ROOT / f".{client}/agents" / path.name).resolve(strict=True))

    def test_skill_updates_preserve_the_local_adaptations(self):
        source = ROOT / "vendor/skills"
        for kind in ("icon", "logo", "cip"):
            path = source / "design/scripts" / kind / "generate.py"
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant):
                    self.assertNotEqual(".env", node.value, path)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotEqual("load_env", node.func.id, path)

    def test_reviewers_use_the_same_procedure(self):
        for name in ("code-reviewer", "page-reviewer", "copy-reviewer"):
            with self.subTest(role=name):
                role = f".claude/agents/{name}.md"
                text = (ROOT / role).read_text(encoding="utf-8")
                self.assertIn(f"\nname: {name}\n", text)
                self.assertIn("tools: Read, Grep, Glob\n", text)
                config = (ROOT / f".codex/agents/{name}.toml").read_text(encoding="utf-8")
                self.assertIn(role, config)
                if sys.version_info >= (3, 11):
                    import tomllib

                    profile = tomllib.loads(config)
                    self.assertEqual(name, profile["name"])
                    self.assertIn("read-only", profile["developer_instructions"])
