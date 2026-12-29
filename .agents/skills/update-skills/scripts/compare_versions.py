"""Compare the pinned contributor skills with the latest version of their sources. Needs gh and changes nothing."""

import json
import re
import subprocess
import sys
from pathlib import Path

PINS = Path(__file__).resolve().parents[4] / "vendor/skills/sources.json"


def pinned(pin):
    """A source on main is pinned to a commit, any other to a release."""
    return pin["commit"] if pin.get("ref") == "main" else pin.get("ref") or "skill-v" + pin["version"]


def newest(releases, current):
    """Return the first stable tag of the same series: one repository can release several products."""
    series = re.match(r"\D*", current)[0]
    return next((item["tag_name"] for item in releases
                 if not item["prerelease"] and not item["draft"] and re.match(re.escape(series) + r"\d", item["tag_name"])), None)


def ask(path):
    done = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=30)
    if done.returncode:
        raise ValueError(done.stderr.strip().splitlines()[-1] if done.stderr.strip() else "no answer")
    return json.loads(done.stdout)


def main():
    pins = json.loads(PINS.read_text(encoding="utf-8")).values()
    unchecked = False
    for source, current in sorted({(pin["source"], pinned(pin)) for pin in pins}):
        try:
            repo = ask(f"repos/{source}")
            is_commit = re.fullmatch(r"[0-9a-f]{40}", current)
            latest = ask(f"repos/{source}/commits/HEAD")["sha"] if is_commit else newest(ask(f"repos/{source}/releases"), current)
            if not latest:
                raise ValueError("no stable release with this kind of tag")
        except (ValueError, KeyError, OSError, subprocess.TimeoutExpired) as error:
            unchecked = True
            print(f"{source}: UNCHECKED, {error}")
            continue
        state = "current" if latest == current else f"BEHIND, latest {latest}"
        print(f"{source}: pinned {current}, {state}, archived {str(repo['archived']).lower()}, last push {repo['pushed_at'][:10]}")
    return 1 if unchecked else 0


if __name__ == "__main__":
    sys.exit(main())
