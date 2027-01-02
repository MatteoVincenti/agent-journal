"""Build the pages of public/ from the templates, the drawings and the facts of the repository.

python3 site/source/make.py           write the files
python3 site/source/make.py --check   change nothing, and fail if a file is out of date
"""

import argparse
import datetime as dt
import json
import re
import sys
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlsplit

import plates
from leaves import ICONS, ring
from marks import MARKS, flat, sheet
from plant import BOX, SCENES, SMALL, plant, scene, small, spot

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "public"
SITE = "https://matteovincenti.github.io/agent-journal/"
CODE = "https://github.com/MatteoVincenti/agent-journal"
AUTHOR_SITE = "https://www.matteovincenti.com"
AUTHOR_PROFILE = f"{AUTHOR_SITE}/en/profile"
LOGO = ("logo.svg", "symbol.svg")
FRAMES = {
    "find": "-150 -190 300 252",
    "share": "-152 -150 300 252",
    "recheck": "-150 -178 300 252",
    "grow": "-152 -176 300 252",
    "forget": "-146 -190 300 252",
}


def drawing(name):
    return f'<svg class="raw" viewBox="{FRAMES[name]}" aria-hidden="true">{getattr(plates, name)()}</svg>'


def svg(box, body, name="raw"):
    return f'<svg class="{name}" viewBox="{" ".join(map(str, box))}" aria-hidden="true">{body}</svg>'


def facts(root):
    """Read the release, its commands and its prompts from the repository, so that the page cannot fall behind them."""
    readme = (root / "README.md").read_text(encoding="utf-8")
    changes = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    version, date = re.search(r"(?m)^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d\d-\d\d)$", changes).groups()
    day = dt.date.fromisoformat(date)
    setup = (root / "skills/journal/SETUP.md").read_text(encoding="utf-8")
    clone = re.search(r"(?m)^For Git, run `(git clone [^`]+)`", setup)[1]
    blocks = re.findall(r"(?ms)^```\w*\n(.*?)\n```$", readme)

    def text(start):
        return escape(next(block for block in blocks if block.startswith(start)), quote=False)

    return {
        "version": version,
        "day": date,
        "date": f"{day.day} {day:%B %Y}",
        "prompt": text("Set up a"),
        "update": text("I installed the new skill"),
        "clone": command(escape(clone, quote=False)),
        "install": command(text("npx skills add")),
    }


def command(line):
    """Keep an option and its value on one line. The copied text stays the same."""
    parts = re.findall(r"--?\S+(?: [^-\s]\S*)?|\S*/\S+", line)
    first = line[: line.index(parts[0])]
    spans = [
        f"<span>{part}</span>"
        if "/" not in part
        else '<span class="path"><span>' + part.replace("/", "/</span><wbr><span>") + "</span></span>"
        for part in parts
    ]
    return first + " ".join(spans)


def policy():
    """Load executable scripts only from the site."""
    files = "style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:"
    return f"default-src 'none'; script-src 'self'; {files}; base-uri 'none'; form-action 'none'"


def about(source):
    return re.search(r'<meta name="description" content="(.*?)">', source)[1]


def data(source, fact):
    """Describe the software for search engines, with the same facts as the page and nothing that it does not say."""
    name = re.search(r"<title>(.*?)</title>", source)[1]
    software, origin = {"@id": f"{SITE}#software"}, {"@id": f"{SITE}#source"}
    author = {"@id": f"{AUTHOR_SITE}/#person"}
    shared = {
        "description": about(source),
        "license": f"{CODE}/blob/main/LICENSE",
        "isAccessibleForFree": True,
        "author": author,
    }
    graph = [
        {"@type": "WebPage", "@id": SITE, "url": SITE, "name": name, "inLanguage": "en", "mainEntity": software},
        {
            "@type": "Person",
            **author,
            "name": "Matteo Vincenti",
            "url": AUTHOR_PROFILE,
            "sameAs": ["https://github.com/MatteoVincenti"],
        },
        {
            "@type": "SoftwareApplication",
            **software,
            "name": "Agent journal",
            "url": SITE,
            "image": f"{SITE}social.png",
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "macOS, Linux",
            "softwareVersion": fact["version"],
            "dateModified": fact["day"],
            "softwareRequirements": "Git, Python 3.9 or later with SQLite FTS5, Node.js for the installer",
            "releaseNotes": f"{CODE}/blob/main/CHANGELOG.md",
            "installUrl": f"{SITE}#install",
            "sameAs": CODE,
            "offers": {"@type": "Offer", "price": 0, "priceCurrency": "EUR"},
            **shared,
        },
        {
            "@type": "SoftwareSourceCode",
            **origin,
            "name": "agent-journal",
            "codeRepository": CODE,
            "programmingLanguage": "Python",
            "version": fact["version"],
            "targetProduct": software,
            **shared,
        },
    ]
    text = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


def summary(source, fact):
    """A short text for an agent that is given the address of the page."""

    def plain(text):
        return unescape(re.sub(r"<[^>]+>", "", text))

    tag = f"https://raw.githubusercontent.com/MatteoVincenti/agent-journal/v{fact['version']}"
    setup = f"https://github.com/MatteoVincenti/agent-journal/blob/v{fact['version']}/skills/journal/SETUP.md"
    limits = [plain(item).strip() for item in re.findall(r'<li data-try="\w+">\{\{[\w-]+\}\}<p>(.*?)</p></li>', source)]
    asked = re.search(r'<section class="faq".*?</section>', source, re.S)[0].replace("{{version}}", fact["version"])
    asked = re.sub(r'<a href="(.*?)">(.*?)</a>', r"[\2](\1)", asked)
    answers = [f"### {plain(title)}\n\n{plain(text)}" for title, text in re.findall(r"<h3>(.*?)</h3></summary><div>(.*?)</div>", asked)]
    return f"""# Agent journal

> {unescape(about(source))}

Release {fact["version"]}, {fact["date"]}. MIT license. Runs on macOS and Linux. Requires Git and Python 3.9 or later with SQLite FTS5. No server and no database to run. Made by [Matteo Vincenti]({AUTHOR_PROFILE}).

## Install

For OpenCode alone, [clone the release]({setup}#step-2-get-the-files) and follow [OpenCode setup]({setup}#opencode). This route does not need Node.js.

For Claude Code, Codex or GitHub Copilot CLI, install Node.js for npx. OpenCode can also read the shared skill.

If you already have the journal, follow the [update guide]({setup}#update-it). The installer replaces the whole folder `~/.agents/skills/journal`. Save any local edits and extra files elsewhere first.

For a new installation, run this command, then give the prompt to the agent.

```bash
{plain(fact["install"])}
```

```text
{plain(fact["prompt"])}
```

## Limits

{chr(10).join(f"- {limit}" for limit in limits)}

## Questions

{(chr(10) * 2).join(answers)}

## Documentation

- [User guide]({tag}/README.md): what it does, setup, hooks and updates
- [Setup]({tag}/skills/journal/SETUP.md): the steps an agent follows, and how to remove it
- [Procedures]({tag}/skills/journal/SKILL.md): how agents search and record, and which file to open in each other case
- [Format]({tag}/skills/journal/SCHEMA.md): notes, rules and thresholds
- [Changes]({tag}/CHANGELOG.md): what each release changed
"""


def pieces(known, source):
    """Everything that a template can name between double braces."""
    parts = {
        **ICONS,
        **known,
        "site": SITE,
        "author": AUTHOR_PROFILE,
        "home": urlsplit(SITE).path,
        "csp": policy(),
        "data": data(source, known),
    }
    parts.update({name: drawing(name) for name in FRAMES})
    parts.update({f"scene{i}": svg(box, scene(i)) for i, box in SCENES.items()})
    parts.update({f"at{i}": spot(i) for i in range(1, 6)})
    parts.update({f"at{i}s": spot(f"{i}s", SMALL) for i in range(1, 6)})
    for kind in ("sheet", "note", "draft", "closed"):
        parts[f"small-{kind}"] = svg((-58, -62, 116, 110), plates.small(kind), "raw piece")
    for kind in ("gain", "meaning", "secrets", "sync", "voice"):
        parts[f"no-{kind}"] = svg((-76, -72, 152, 132), plates.missing(kind), "raw piece")
    for kind in ("file", "journal"):
        parts[f"beside-{kind}"] = svg((-152, -150, 300, 252), plates.beside(kind))
    parts["marks"] = sheet()
    parts.update({f"mark-{name}": flat(name) for name in MARKS})
    parts["mark-opencode"] = flat("opencode")
    parts["line"] = svg((-372, -304, 850, 580), plates.line())
    parts["small"] = svg(SMALL, small())
    parts["plant"] = svg(BOX, plant(), "raw plant")
    parts["ring"] = svg((-432, -354, 864, 612), ring())
    parts["layers"] = svg((-206, -620, 412, 760), "".join(plates.layers()))
    return parts


def build(root):
    """Return the text of each generated file by name. The same repository always gives the same text."""
    known, source = facts(root), (HERE / "page.html").read_text(encoding="utf-8")
    parts = pieces(known, source)

    def fill(name):
        return re.sub(r"\{\{([\w-]+)\}\}", lambda match: parts[match[1]], (HERE / name).read_text(encoding="utf-8"))

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE}</loc><lastmod>{known['day']}</lastmod></url>\n</urlset>\n"
    )
    return {
        "index.html": fill("page.html"),
        "404.html": fill("missing.html"),
        "card.html": fill("card.html"),
        "llms.txt": summary(source, known),
        "icon.svg": (root / "assets/symbol-16.svg").read_text(encoding="utf-8"),
        "sitemap.xml": sitemap,
        # Search Console can refuse the usual name on GitHub Pages. See .agents/skills/publish-page/references/search-engines.md.
        "sitemap-agent-journal.xml": sitemap,
        **{name: (root / "assets" / name).read_text(encoding="utf-8") for name in LOGO},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare the files with the sources and write nothing")
    mode.add_argument("--card", action="store_true", help="print the page that social.mjs photographs")
    parser.add_argument("--root", type=Path, default=HERE.parents[1], help="the repository that holds the facts")
    args = parser.parse_args()
    files = build(args.root)
    card = files.pop("card.html")
    if args.card:
        print(card)
        return 0
    if args.check:
        stale = [name for name, text in files.items() if not same(PUBLIC / name, text)]
        for name in stale:
            print(f"site/public/{name} is out of date. Run python3 site/source/make.py")
        return int(bool(stale))
    for name, text in files.items():
        (PUBLIC / name).write_text(text, encoding="utf-8")
    print(f"{len(files)} files written, release {facts(args.root)['version']}.")
    return 0


def same(path, text):
    return path.is_file() and path.read_text(encoding="utf-8") == text


if __name__ == "__main__":
    sys.exit(main())
