"""Check the staged design kit in a clean checkout, without downloading LFS objects."""

import datetime as dt
import hashlib
import math
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 1024 * 1024
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
RECORD = re.compile(
    rf"- (Source|Export) \[[^]]+\]\(((?:\.\./\.\./\.\./assets/)?{SLUG}\.[a-z0-9]+)\)"
    r"(?: (\d+)x(\d+))? `([0-9a-f]{64})`"
)
LFS = re.compile(rb"version https://git-lfs.github.com/spec/v1\noid sha256:([a-f0-9]{64})\nsize [1-9]\d*\n?")


def read_small(path):
    if path.stat().st_size > LIMIT:
        raise ValueError(f"{path} exceeds 1 MiB. Use LFS for editable sources or reduce the export.")
    return path.read_bytes()


def dimensions(extension, data):
    """Check the format header and canvas. A reviewer still needs to open the image."""
    if extension == ".png" and data[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if extension == ".gif" and data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        return struct.unpack("<HH", data[6:10])
    if extension == ".svg":
        element = ET.fromstring(data)
        if element.tag == "{http://www.w3.org/2000/svg}svg":
            x, y, width, height = map(float, element.get("viewBox", "").replace(",", " ").split())
            if all(map(math.isfinite, (x, y, width, height))):
                return round(width), round(height)
    raise ValueError(f"unknown or mismatched image format {extension}")


def check_record(card, files, claimed):
    lines = read_small(card).decode("utf-8").splitlines()
    dates = [line for line in lines if line.startswith("Approved on ")]
    if len(dates) != 1 or not re.fullmatch(r"Approved on \d{4}-\d\d-\d\d", dates[0]):
        raise ValueError(f"{card} needs one approval date")
    if dt.date.fromisoformat(dates[0][-10:]) > dt.date.today():
        raise ValueError(f"{card} has a future approval date")
    kinds = set()
    for line in lines:
        if not line.startswith(("- Source ", "- Export ")):
            continue
        match = RECORD.fullmatch(line)
        if not match:
            raise ValueError(f"{card} has an invalid source or export record")
        kind, link, width, height, digest = match.groups()
        export = kind == "Export"
        if export != link.startswith("../../../assets/") or export != bool(width):
            raise ValueError(f"{card} has an invalid path or dimensions for {link}")
        path = (card.parent / link).resolve()
        if path not in files or path in claimed:
            raise ValueError(f"{card} has a missing or repeated file {link}")
        data = read_small(path)
        pointer = LFS.fullmatch(data)
        if not data or (data.startswith(b"version https://git-lfs") and not pointer):
            raise ValueError(f"{link} is empty or has a malformed LFS pointer")
        actual = pointer[1].decode() if pointer else hashlib.sha256(data).hexdigest()
        if actual != digest:
            raise ValueError(f"{link} differs from its recorded SHA-256")
        if export:
            size = int(width), int(height)
            if min(size) < 1 or dimensions(path.suffix, data) != size:
                raise ValueError(f"{link} does not match the recorded canvas")
        claimed.add(path)
        kinds.add(kind)
    if kinds != {"Source", "Export"}:
        raise ValueError(f"{card} needs a source and an export")


def check(root):
    kit = root / "design-kit"
    files = set()
    for folder in (kit, root / "assets"):
        for path in (folder, *folder.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"{path} must not be a symlink")
            if path.is_file():
                files.add(path)
    claimed = {kit / "README.md"}
    for card in sorted(kit.glob("*/*/README.md")):
        if not re.fullmatch(rf"(shared|repository|readme)/{SLUG}", card.parent.relative_to(kit).as_posix()):
            raise ValueError(f"{card} needs a valid purpose and name")
        claimed.add(card)
        check_record(card, files, claimed)
    if files - claimed:
        raise ValueError(f"unlisted file {min(files - claimed)}")
    if claimed - files:
        raise ValueError("missing design-kit/README.md")
    return len(files) - 1


if __name__ == "__main__":
    try:
        print(f"{check(ROOT)} design files checked.")
    except (ValueError, OSError, ET.ParseError) as error:
        sys.exit(f"design: {error}")
