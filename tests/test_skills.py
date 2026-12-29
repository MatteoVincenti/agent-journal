"""Check the scripts of the contributor skills written for this repository."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"


def script(name):
    spec = importlib.util.spec_from_file_location(Path(name).stem, SKILLS / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SkillsTest(unittest.TestCase):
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
