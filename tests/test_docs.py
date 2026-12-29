"""Exercise the documentation commands in a checkout with no installed journal."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAP = "Manual text\n<!-- BEGIN:docs-map -->\nold table\n<!-- END:docs-map -->\nMore manual text\n"
GUIDE = "---\ntype: guide\nstatus: stable\nread_when: Checking a change\n"


class DocsTest(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.script = self.root / "scripts/docs.py"
        self.script.parent.mkdir()
        shutil.copyfile(Path(__file__).resolve().parents[1] / "scripts/docs.py", self.script)
        self.agents = self.put("AGENTS.md", MAP)
        self.put("CLAUDE.md", "@AGENTS.md\n")
        self.put("tests/test_journal.py", "class JournalTest:\n    def test_inbox(self): pass\n")
        self.put("docs/a.md", GUIDE + "---\n# A\n")

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def command(self, *args, error=None):
        before = self.agents.read_bytes()
        result = subprocess.run([sys.executable, "-B", str(self.script), *args], cwd=self.root / "docs",
                                capture_output=True, text=True)
        if error is None:
            self.assertEqual(0, result.returncode, result.stderr)
        else:
            self.assertNotEqual(0, result.returncode)
            self.assertIn(error, result.stderr)
        if error or "--check" in args:
            self.assertEqual(before, self.agents.read_bytes())
        return result

    def test_check_is_read_only_and_write_updates_only_the_map_once(self):
        self.put("docs/b.md", GUIDE.replace("stable", "draft") + "requires: [a.md]\n---\n# B\n")
        self.agents.write_bytes(MAP.replace("\n", "\r\n").encode())
        self.command("--check", error="out of date")
        self.command("--write")
        first = self.agents.read_bytes()
        self.assertTrue(first.startswith(b"Manual text\r\n<!-- BEGIN:docs-map -->\r\n"))
        self.assertTrue(first.endswith(b"<!-- END:docs-map -->\r\nMore manual text\r\n"))
        self.assertLess(first.index(b"docs/a.md"), first.index(b"docs/b.md"))
        self.assertIn(b"guide (draft) | Checking a change | [a.md](docs/a.md)", first)
        self.command("--check")
        self.command("--write")
        self.assertEqual(first, self.agents.read_bytes())

    def test_development_instructions_and_kit_links_are_checked(self):
        self.command("--write")
        for name in (".agents/skills/task/SKILL.md", ".claude/skills/impeccable/SKILL.md",
                     ".claude/agents/reviewer.md", "design-kit/README.md", "vendor/README.md"):
            with self.subTest(page=name):
                page = self.put(name, "[Missing](gone.md)\n")
                self.command("--check", error=f"{name}: broken local link")
                page.unlink()

    def test_a_file_of_a_skill_needs_a_link_that_opens_it(self):
        self.command("--write")
        guide = ".agents/skills/task/references/guide.md"
        self.put(guide, "# Guide\n")
        self.put(".agents/skills/task/SKILL.md", "`[Guide](references/guide.md)`\n")
        self.command("--check", error=f"{guide}: no page of the skill links to it")
        self.put(".agents/skills/task/SKILL.md", "[Guide](references/guide.md)\n")
        self.command("--check")
        # A guide can open its own template. Evaluation cases and third-party folders need no link.
        self.put(".agents/skills/task/assets/note.md", "# Template\n")
        self.command("--check", error="assets/note.md: no page of the skill links to it")
        self.put(guide, "[Template](../assets/note.md#template)\n")
        self.put(".agents/skills/task/evals/evals.json", "{}\n")
        self.put("vendor/skills/task/data/list.md", "# List\n")
        (self.root / ".agents/skills/task/scripts").symlink_to(self.root / "vendor/skills/task/data")
        self.command("--check")

    def test_rename_replaces_old_links_in_the_generated_block(self):
        self.command("--write")
        (self.root / "docs/a.md").rename(self.root / "docs/moved.md")
        self.command("--write")
        self.assertNotIn("docs/a.md", self.agents.read_text(encoding="utf-8"))
        self.command("--check")

    def test_invalid_markers_and_missing_claude_import_prevent_writes(self):
        for text in ("", MAP + MAP, "<!-- END:docs-map -->\n<!-- BEGIN:docs-map -->\n"):
            self.put("AGENTS.md", text)
            self.command("--write", error="markers")
        self.put("AGENTS.md", MAP)
        self.put("CLAUDE.md", "```\n@AGENTS.md\n```\n")
        self.command("--write", error="@AGENTS.md")

    def test_invalid_metadata_and_paths(self):
        for header, error in [
            ("", "front matter"),
            (GUIDE.replace("type: guide", "type: unknown"), "invalid type"),
            (GUIDE.replace("stable", "unknown"), "status"),
            (GUIDE + "status: draft\n", "repeated field"),
            (GUIDE + "requires: [absent.md]\n", "requires missing"),
            (GUIDE + "applies_to: [missing/**]\n", "applies_to"),
            (GUIDE + "requires: [../README.md]\n", "invalid or repeated path"),
            (GUIDE + "verified: 2020-01-01\n", "stale_after"),
        ]:
            with self.subTest(header=header):
                self.put("docs/b.md", (header + "---\n" if header else "") + "# Example\n")
                self.command("--write", error=error)

    def test_indirect_prerequisite_cycle(self):
        for name, other in (("a", "b"), ("b", "c"), ("c", "a")):
            self.put(f"docs/{name}.md", GUIDE + f"requires: [{other}.md]\n---\n# Example\n")
        self.command("--write", error="requires cycle")

    def test_select_documents_before_editing_without_opening_the_requested_file(self):
        self.put("scripts/example.py", "raise SystemExit(1)")
        self.put("docs/b.md", GUIDE + "requires: [a.md]\nrelated: [c.md]\n---\n# B\n")
        self.put("docs/c.md", GUIDE + "tags: [read-only, design]\n---\n# C\n")
        self.put("docs/d.md", GUIDE + "requires: [b.md]\napplies_to: [scripts/**, CLAUDE.md]\n---\n# D\n")
        self.command("--write")
        before = self.agents.read_bytes()
        rows = self.command("--for", "scripts/new.py", "./CLAUDE.md").stdout.splitlines()
        self.assertEqual(["docs/a.md [stable]", "docs/b.md [stable]", "docs/d.md [stable]"], rows)
        self.assertEqual("", self.command("--for", "scripts-copy/new.py").stdout)
        self.command("--for", "../outside", error="repository-relative")
        self.command("--for", "/outside", error="repository-relative")
        self.assertEqual(before, self.agents.read_bytes())

    def test_replacements_are_unambiguous_and_related_pages_are_optional(self):
        self.put("docs/b.md", GUIDE + "replaces: [a.md]\n---\n# B\n")
        self.command("--write", error="deprecated")
        self.put("docs/a.md", GUIDE.replace("stable", "deprecated") + "---\n# A\n")
        self.command("--write")
        self.assertIn("[replaced by b.md](docs/b.md)", self.agents.read_text(encoding="utf-8"))
        for field, error in [
            ("replaces: [a.md]", "single stable replacement"),
            ("related: [missing.md]", "related missing"),
            ("requires: [a.md]", "requires deprecated"),
            ("related: [b.md]\nrequires: [b.md]", "conflicting relation"),
            ("related: [c.md]", "self"),
            ("tags: [Invalid]", "lowercase tags"),
        ]:
            with self.subTest(field=field):
                self.put("docs/c.md", GUIDE + field + "\n---\n# C\n")
                self.command("--write", error=error)

    def test_past_review_date_warns_without_blocking(self):
        self.put("docs/a.md", GUIDE + "verified: 2000-01-01\nstale_after: 2000-01-02\n---\n"
                 "[Price](https://example.invalid/price)\n")
        self.command("--write")
        self.assertIn("warning: recheck the sources in docs/a.md", self.command("--check").stderr)

    def test_links_include_images_and_headings_but_skip_code(self):
        self.put("README.md", "[A](docs/a.md#a)\n`[missing](a.md)`\n"
                 "````md\n```\n[missing](other.md)\n```\n````\n")
        self.command("--write")
        for text in ("[missing](docs/absent.md)", "![example](missing.png)", '<img src="absent.svg">',
                     "[missing](docs/a.md#absent)", "[outside](../absent)"):
            with self.subTest(text=text):
                self.put("README.md", text)
                self.command("--check", error="README.md")

    def test_story_uses_real_method_names_and_stays_out_of_the_map(self):
        story = (GUIDE.replace("type: guide", "type: story") + "---\n# The inbox\n## Automated checks\n\n"
                 "| Expected result | Test |\n| --- | --- |\n| Brief stays | `test_inbox` |\n")
        self.put("docs/stories/update.md", story)
        self.command("--write")
        self.assertNotIn(b"update.md", self.agents.read_bytes())
        self.put("tests/test_journal.py", "class Other:\n    def test_inbox(self): pass\n")
        self.command("--check", error="test_inbox")
        self.put("docs/stories/update.md", story.split("## Automated checks")[0])
        self.command("--check", error="automated checks table")

    def test_story_accepts_the_titles_of_browser_tests_that_run(self):
        self.put("docs/stories/page.md", GUIDE.replace("type: guide", "type: story") + "---\n# Page\n"
                 "## Automated checks\n\n| Expected result | Test |\n| --- | --- |\n| It says so | `the page says so` |\n")
        self.command("--check", error="the page says so")
        browser = self.put("site/tests/page.spec.js", '  test("the page says so", async ({ page }) => {});\n')
        self.command("--write")
        self.command("--check")
        browser.write_text('test.skip("the page says so", async ({ page }) => {});\n', encoding="utf-8")
        self.command("--check", error="the page says so")
