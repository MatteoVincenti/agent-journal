"""Check the shape and the scripts of the contributor skills written for this repository."""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
VENDORED = set(json.loads((ROOT / "vendor/skills/sources.json").read_text(encoding="utf-8")))
OWN = sorted(path.parent for path in SKILLS.glob("*/SKILL.md") if path.parent.name not in VENDORED)


def script(name):
    spec = importlib.util.spec_from_file_location(Path(name).stem, SKILLS / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SkillsTest(unittest.TestCase):
    def test_each_skill_has_requests_that_start_it_and_requests_that_do_not(self):
        self.assertTrue(OWN)
        for folder in OWN:
            with self.subTest(skill=folder.name):
                cases = json.loads((folder / "evals/triggers.json").read_text(encoding="utf-8"))
                self.assertEqual(len(cases), len({case["query"] for case in cases}))
                for expected in (True, False):
                    self.assertGreaterEqual(sum(case["should_trigger"] is expected for case in cases), 3)
                for case in cases:
                    self.assertNotIn(folder.name, case["query"], "A request must not name the skill.")

    def test_codex_shows_a_name_and_a_first_request_for_each_skill(self):
        for folder in OWN:
            with self.subTest(skill=folder.name):
                text = (folder / "agents/openai.yaml").read_text(encoding="utf-8")
                for field in ("display_name", "short_description", "default_prompt"):
                    self.assertRegex(text, rf'(?m)^  {field}: ".+"$')
                self.assertIn(f"${folder.name} ", text)

    def test_the_latest_version_of_a_source_is_a_stable_release_of_the_same_product(self):
        compare = script("update-skills/scripts/compare_versions.py")
        releases = [dict(tag_name=tag, prerelease=early, draft=False) for tag, early in (
            ("v3.0.0", False), ("skill-v5.0.0-beta", True), ("skill-v4.2.0", False), ("skill-v4.1.0", False))]
        self.assertEqual("skill-v4.2.0", compare.newest(releases, "skill-v4.1.0"))
        self.assertEqual("v3.0.0", compare.newest(releases, "v2.9.1"))
        self.assertIsNone(compare.newest(releases, "cli-v1.0.0"))
        self.assertEqual("a" * 40, compare.pinned(dict(commit="a" * 40, ref="main")))
        self.assertEqual("v1.2.0", compare.pinned(dict(commit="a" * 40, ref="v1.2.0")))
        self.assertEqual("skill-v4.1.0", compare.pinned(dict(version="4.1.0")))


if __name__ == "__main__":
    unittest.main()
