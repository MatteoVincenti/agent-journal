"""Compare the facts on the project page with the repository: python3 -m scripts.check_page [FILE]"""

import datetime as dt
import functools
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from scripts.docs import headings

ROOT = Path(__file__).resolve().parents[1]
PAGE = Path("site/public/index.html")
TOOL = Path("skills/journal/journal.py")
SETUP = Path("skills/journal/SETUP.md")
REPOSITORY = "/MatteoVincenti/agent-journal/"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    """Collect the marked facts, the links, the visible text and what the head tells other sites."""

    def __init__(self, source):
        super().__init__()
        self.open, self.facts, self.links, self.text = [], [], [], ""
        self.meta, self.data = {}, ""
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links.append(attrs.get("href") or "")
        if tag == "meta":
            self.meta[attrs.get("property") or attrs.get("name")] = attrs.get("content") or ""
        if tag == "link" and attrs.get("rel") == "canonical":
            self.meta["canonical"] = attrs.get("href") or ""
        if tag == "br":
            self.text += "\n"
        if tag in VOID:
            return
        fact = None
        if "data-fact" in attrs:
            fact = {"name": attrs["data-fact"], "value": attrs.get("value"), "text": ""}
            self.facts.append(fact)
        self.open.append(("json" if attrs.get("type") == "application/ld+json" else tag, fact))

    def handle_endtag(self, tag):
        if tag == "script" and self.open and self.open[-1][0] == "json":
            tag = "json"
        if tag not in [name for name, _ in self.open]:
            return
        while self.open.pop()[0] != tag:
            pass
        if tag not in {"span", "b", "strong", "em"}:
            self.text += "\n"

    def handle_data(self, data):
        if self.open and self.open[-1][0] in {"json", "script", "style"}:
            self.data += data if self.open[-1][0] == "json" else ""
            return
        self.text += data
        for _, fact in self.open:
            if fact:
                fact["text"] += data


def expected(root):
    """Read each fact from the file that owns it."""
    changes = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    version, date = re.search(r"(?m)^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d\d-\d\d)$", changes).groups()
    day = dt.date.fromisoformat(date)
    readme = (root / "README.md").read_text(encoding="utf-8")
    blocks = [block.split() for block in re.findall(r"(?ms)^```\w*\n(.*?)\n```$", readme)]
    guide = re.findall(r"(?ms)^```\w*\n(.*?)\n```$", (root / SETUP).read_text(encoding="utf-8"))
    limits = dict(re.findall(r'"(briefs|hours|entries)(?:_per_domain)?": \("\w+", (\d+)\)', (root / TOOL).read_text(encoding="utf-8")))
    return {
        "version": [[version]],
        "release-date": [f"{day.day} {day:%B %Y}".split()],
        "release-day": [[date]],
        "changes": [[version]],  # Written by hand on the page: it says for which release someone read the list again.
        "install": [block for block in blocks if block[:3] == ["npx", "skills", "add"]],
        "prompt": [block for block in blocks if block[:3] == ["Set", "up", "a"]],
        "python": [block.split() for block in guide if block.startswith("python3 -c")],
        "briefs": [[limits["briefs"]]],
        "hours": [[limits["hours"]]],
        "entries": [[limits["entries"]]],
    }


@functools.cache
def options(tool, name):
    """Ask the tool itself for the options of a command. None means that the command does not exist."""
    result = subprocess.run([sys.executable, "-B", str(tool), name, "--help"], capture_output=True, text=True, timeout=30)
    return None if result.returncode else frozenset(re.findall(r"--[a-z][a-z-]*", result.stdout))


def check_command(root, line):
    name, *rest = line.split()
    known = options(root / TOOL, name)
    if known is None:
        return [f"journal.py has no command `{name}`"]
    used = {option for word in rest for option in re.findall(r"^--[a-z][a-z-]*", word)}
    return [f"`{name}` has no option `{option}`" for option in sorted(used - known)]


def check_link(root, link, version):
    parts = urlsplit(link)
    if parts.netloc != "github.com" or not parts.path.startswith(REPOSITORY):
        return []
    match = re.fullmatch(r"(?:blob|tree)/([^/]+)/(.+)", unquote(parts.path[len(REPOSITORY) :]))
    if not match:
        return []
    revision, name = match.groups()
    if revision not in {"main", f"v{version}"}:
        return [f"{link} opens {revision}"]
    path = root / name
    if not path.exists():
        return [f"{link} names a missing file"]
    if parts.fragment and path.suffix == ".md" and parts.fragment not in headings(path.read_text(encoding="utf-8")):
        return [f"{link} names a missing heading"]
    return []


def check_head(page, version, day):
    """Compare what search engines and shared links receive with the release and with the address of the page."""
    home, problems = page.meta.get("canonical"), []
    if home and page.meta.get("og:url", home) != home:
        problems.append(f"og:url and the canonical address differ: {page.meta['og:url']}")
    if home and not page.meta.get("og:image", home).startswith(home):
        problems.append(f"og:image is not a complete address under {home}")
    try:
        nodes = json.loads(page.data or "{}")
    except ValueError as error:
        return [*problems, f"the structured data is not valid JSON: {error}"]
    for node in nodes.get("@graph", [nodes]):
        for key, right in (("softwareVersion", version), ("version", version), ("dateModified", day)):
            if node.get(key, right) != right:
                problems.append(f'structured data: {key} is "{node[key]}", the repository says "{right}"')
    return problems


def check(source, root=ROOT):
    """Return one line for each fact that no longer matches."""
    page, facts = Page(source), expected(root)
    version = facts["version"][0][0]
    problems = check_head(page, version, facts.pop("release-day")[0][0])
    for name in sorted(set(facts) - {fact["name"] for fact in page.facts}):
        problems.append(f'no element has data-fact="{name}"')
    commands = re.findall(r'journal\.py"? ([a-z][^\n]*)', page.text)
    for fact in page.facts:
        shown = (fact["value"] or fact["text"]).split()
        if fact["name"] == "command":
            commands.append(" ".join(shown))
        elif fact["name"] not in facts:
            problems.append(f'unknown data-fact="{fact["name"]}"')
        elif shown not in facts[fact["name"]]:
            right = " or ".join(" ".join(words) for words in facts[fact["name"]])
            problems.append(f'{fact["name"]}: the page says "{" ".join(shown)}", the repository says "{right}"')
    for other in sorted(set(re.findall(r"\bv(\d+\.\d+\.\d+)\b", "\n".join([page.text, *page.links]))) - {version}):
        problems.append(f"the page names v{other}, the latest release is v{version}")
    for line in sorted(set(commands)):
        problems += check_command(root, line)
    for link in sorted(set(page.links)):
        problems += check_link(root, link, version)
    return problems


def main(names):
    pages = [Path(name) for name in names] or [ROOT / PAGE]
    if not names and not pages[0].exists():
        print(f"{PAGE} does not exist yet. Pass the path of a draft to check it.")
        return 0
    failed = False
    for path in pages:
        problems = check(path.read_text(encoding="utf-8"))
        failed |= bool(problems)
        print("\n".join(f"{path}: {problem}" for problem in problems) or f"{path}: every marked fact matches.")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
