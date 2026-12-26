"""Check on an invented suite that the parts together run every test once and that no failure is lost."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = """import unittest
class First(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ready = True
    def test_a(self): self.assertTrue(self.ready)
    def test_b(self): self.assertTrue(self.ready)
    def test_c(self): self.assertTrue(self.ready)
class Second(unittest.TestCase):
    def test_d(self): self.assertEqual(1, {value})
"""


class RunTestsTest(unittest.TestCase):
    def run_suite(self, *args, **files):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "tests").mkdir()
            for name, text in files.items():
                (Path(folder) / f"tests/{name}.py").write_text(text, encoding="utf-8")
            env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONDONTWRITEBYTECODE": "1"}
            return subprocess.run([sys.executable, "-m", "scripts.run_tests", *args], cwd=folder, env=env, capture_output=True, text=True, timeout=60)

    def test_the_parts_run_every_test_once(self):
        for parts in ("1", "2", "3"):
            with self.subTest(parts=parts):
                result = self.run_suite(parts, test_one=SUITE.format(value=1), test_two=SUITE.format(value=1))
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                names = re.findall(r"(?m)^\d/\d (test_\w) \((\w+)\.(\w+)", result.stdout)
                self.assertEqual((8, 8), (len(names), len(set(names))), result.stdout)
                self.assertTrue(result.stdout.endswith("Every part passed.\n"))

    def test_one_failure_in_any_part_fails_the_run(self):
        for files in (dict(test_one=SUITE.format(value=2)), dict(test_one=SUITE.format(value=1), test_two="import missing_module\n")):
            with self.subTest(files=files):
                result = self.run_suite("2", **files)
                self.assertEqual(1, result.returncode, result.stdout)
                self.assertRegex(result.stdout, r"Failed parts: \d/2\.")

    def test_a_part_without_tests_fails(self):
        self.assertEqual(1, self.run_suite("2").returncode)
        self.assertEqual(1, self.run_suite("9", test_one=SUITE.format(value=1)).returncode)
        for args in (("0",), ("2", "--part", "3"), ("2", "--part", "0")):
            self.assertEqual(2, self.run_suite(*args).returncode)


if __name__ == "__main__":
    unittest.main()
