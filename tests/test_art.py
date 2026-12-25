"""Exercise the design kit with temporary records and synthetic image headers."""

import datetime as dt
import hashlib
import struct
import tempfile
import unittest
from pathlib import Path

from scripts.check_art import LIMIT, check, dimensions


class DesignTest(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name).resolve()
        kit = self.root / "design-kit"
        kit.mkdir()
        (kit / "README.md").write_text("Kit", encoding="utf-8")
        self.card = kit / "shared/sample/README.md"
        self.source = self.card.parent / "drawing.txt"
        self.export = self.root / "assets/sample.png"

    def record(self, source=b"sample", digest=None, date="2026-01-01"):
        self.source.parent.mkdir(parents=True, exist_ok=True)
        self.export.parent.mkdir(exist_ok=True)
        self.source.write_bytes(source)
        header = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 20, 10)
        self.export.write_bytes(header)
        self.card.write_text(
            f"Approved on {date}\n"
            f"- Source [drawing](drawing.txt) `{digest or hashlib.sha256(source).hexdigest()}`\n"
            f"- Export [render](../../../assets/sample.png) 20x10 `{hashlib.sha256(header).hexdigest()}`\n",
            encoding="utf-8",
        )

    def test_empty_kit_and_matching_pair(self):
        self.assertEqual(0, check(self.root))
        self.record()
        self.assertEqual(3, check(self.root))
        self.source.write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            check(self.root)

    def test_source_can_be_a_pointer_but_not_an_oversized_blob(self):
        oid = "a" * 64
        pointer = f"version https://git-lfs.github.com/spec/v1\noid sha256:{oid}\nsize 3000000\n"
        self.record(pointer.encode(), oid)
        check(self.root)
        self.record(pointer.replace("size", "bad").encode())
        with self.assertRaisesRegex(ValueError, "malformed"):
            check(self.root)
        self.record(b"x" * (LIMIT + 1))
        with self.assertRaisesRegex(ValueError, "1 MiB"):
            check(self.root)

    def test_unlisted_missing_or_linked_files_fail(self):
        self.record()
        stray = self.export.parent / "other.png"
        stray.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "unlisted"):
            check(self.root)
        stray.unlink()
        self.source.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            check(self.root)
        self.source.symlink_to(self.export)
        with self.assertRaisesRegex(ValueError, "symlink"):
            check(self.root)

    def test_approval_and_recorded_canvas(self):
        self.record(date=dt.date.max)
        with self.assertRaisesRegex(ValueError, "future"):
            check(self.root)
        self.record()
        text = self.card.read_text(encoding="utf-8")
        for old, new, error in (("Approved on", "Draft", "approval"), ("20x10", "10x20", "canvas"),
                                ("../../../assets/", "../", "invalid"), ("- Export ", "- File ", "source and an export")):
            with self.subTest(field=old), self.assertRaisesRegex(ValueError, error):
                self.card.write_text(text.replace(old, new), encoding="utf-8")
                check(self.root)

    def test_format_and_dimensions(self):
        gif = b"GIF89a" + struct.pack("<HH", 12, 9)
        self.assertEqual((12, 9), dimensions(".gif", gif))
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 42 21"/>'
        self.assertEqual((42, 21), dimensions(".svg", svg))
        for data in (gif, b"\x89PNG", b""):
            with self.assertRaisesRegex(ValueError, "format"):
                dimensions(".png", data)
