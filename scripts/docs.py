"""Build the documentation map and check repository links without importing the product."""

import argparse
import ast
import datetime as dt
import graphlib
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BEGIN = "<!-- BEGIN:docs-map -->"
END = "<!-- END:docs-map -->"
TYPES = {"rule", "guide", "reference", "research", "caveat", "decision", "story"}
STATUSES = {"draft", "stable", "deprecated"}
RELATIONS = ("requires", "related", "replaces")
FIELDS = {"type", "status", "read_when", "description", "tags", "applies_to", "verified", "stale_after", *RELATIONS}
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^#{1,6}\s+(.+)$", re.M)
LINK = re.compile(r'\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)|'
                  r'^\s*\[[^]\n]+\]:\s*<?([^\s>]+)>?|'
                  r'<(?:img|source|a)\b[^>]*?\s(?:href|src|srcset)=["\']([^"\']+)["\']', re.M | re.I)


def metadata(text):
    """Read the single-line fields defined in docs/rules/documentation/document-metadata.md."""
    if not text.startswith("---\n"):
        raise ValueError("missing front matter")
    header, separator, body = text[4:].partition("\n---\n")
    if not separator:
        raise ValueError("missing closing ---")
    data = {}
    for line in header.splitlines():
        key, colon, value = line.partition(": ")
        if not colon or key not in FIELDS or key in data or not value.strip():
            raise ValueError(f"unknown, empty or repeated field: {line}")
        data[key] = value.strip()
    if data.get("type") not in TYPES or data.get("status") not in STATUSES:
        raise ValueError("missing or invalid type or status")
    if not data.get("read_when") or any(token in data["read_when"] for token in ("|", BEGIN, END)):
        raise ValueError("give read_when a task without table separators or map markers")
    for field in (*RELATIONS, "applies_to", "tags"):
        value = data.get(field, "[]")
        if not (value.startswith("[") and value.endswith("]")):
            raise ValueError(f"{field} needs a list in brackets")
        paths = [part.strip() for part in value[1:-1].split(",")] if value != "[]" else []
        if len(set(paths)) != len(paths) or any(
                not re.fullmatch(r"[\w./*-]+", path) or path.startswith("/") or ".." in path.split("/")
                for path in paths):
            raise ValueError(f"invalid or repeated path in {field}")
        if field == "tags" and any(not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", tag) for tag in paths):
            raise ValueError("use lowercase tags")
        data[field] = paths
    if "verified" in data or "stale_after" in data:
        for field in ("verified", "stale_after"):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data.get(field, "")):
                raise ValueError("give both verified and stale_after as YYYY-MM-DD")
            data[field] = dt.date.fromisoformat(data[field])
        if data["verified"] >= data["stale_after"]:
            raise ValueError("stale_after must follow verified")
        if not re.search(r"\]\(https?://", body):
            raise ValueError("link the dated claim to its source")
    return data


def prose(text):
    """Ignore examples, including fences nested inside a longer fence."""
    fence = None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
        elif match := FENCE.match(line):
            fence = match[1]
        else:
            yield line


def headings(text):
    result = set()
    for title in HEADING.findall(text):
        base = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        slug, suffix = base, 0
        while slug in result:
            suffix += 1
            slug = f"{base}-{suffix}"
        result.add(slug)
    return result


def local_links(text):
    """Yield each link to a file or a heading of the repository, with the text as written. Skip inline code."""
    for match in LINK.finditer(re.sub(r"(`+).+?\1", "", text)):
        raw = next(group for group in match.groups() if group)
        url = urlsplit(raw)
        if not (url.scheme or url.netloc):
            yield raw, url


def check_links(root, pages):
    anchors = {name: headings(text) for name, text in pages.items()}
    for name, text in pages.items():
        for raw, url in local_links(text):
            path = root / name
            if url.path:
                path = (path.parent / unquote(url.path)).resolve()
            if (path != root and root not in path.parents) or not path.exists():
                raise ValueError(f"{name}: broken local link {raw}")
            target = path.relative_to(root).as_posix()
            if url.fragment and target in anchors and unquote(url.fragment) not in anchors[target]:
                raise ValueError(f"{name}: missing heading {raw}")


def check_skills(root, pages):
    """Every file of a contributor skill needs a link that says when to open it."""
    for skill in sorted(root.glob(".agents/skills/*/SKILL.md")):
        folder = skill.parent
        owned = [path for path in sorted(folder.rglob("*")) if path.is_file() and folder in path.resolve().parents
                 and path.relative_to(folder).parts[0] in ("references", "examples", "assets", "scripts")
                 and path.name != ".DS_Store" and "__pycache__" not in path.parts]
        linked = set()
        for page in [skill, *(path for path in owned if path.suffix == ".md")]:
            text = pages.get(page.relative_to(root).as_posix(), "")
            linked.update((page.parent / unquote(url.path)).resolve() for _, url in local_links(text))
        for path in owned:
            if path.resolve() not in linked:
                raise ValueError(f"{path.relative_to(root).as_posix()}: no page of the skill links to it")


def test_names(root):
    # Inspect the test class without running fixtures or importing a user's environment.
    tree = ast.parse((root / "tests/test_journal.py").read_text(encoding="utf-8"))
    names = {method.name for cls in tree.body if isinstance(cls, ast.ClassDef) and cls.name == "JournalTest"
             for method in cls.body if isinstance(method, ast.FunctionDef) and method.name.startswith("test_")}
    # The title of a browser test is the result that it checks. A skipped test does not count.
    for path in sorted(root.glob("site/tests/*.spec.js")):
        names.update(re.findall(r'^\s*test\("([^"`\\]+)",', path.read_text(encoding="utf-8"), re.M))
    return names


def check_story(text, names):
    section = text.partition("## Automated checks\n")[2].split("\n## ", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("|")]
    if len(rows) < 3 or rows[:2] != ["| Expected result | Test |", "| --- | --- |"]:
        raise ValueError("missing automated checks table")
    for row in rows[2:]:
        match = re.fullmatch(r"\|\s*(\S.*?)\s*\|\s*`([^`]+)`\s*\|", row)
        if not match or match[2] not in names:
            raise ValueError(f"expected a JournalTest method or the title of a test in site/tests in {row}")


def read_docs(root, pages):
    docs = {}
    names = test_names(root)
    for path, text in pages.items():
        if not path.startswith("docs/"):
            continue
        name = path.removeprefix("docs/")
        try:
            if not re.fullmatch(r"[\w./-]+\.md", name):
                raise ValueError("use a path with letters, digits, dots, underscores or hyphens")
            data = metadata(text)
            for pattern in data["applies_to"]:
                target = root / pattern.removesuffix("/**")
                if not (target.is_dir() if pattern.endswith("/**") else target.is_file()):
                    raise ValueError(f"unknown applies_to path {pattern}")
            if (data["type"] == "story") != name.startswith("stories/"):
                raise ValueError("only stories belong in docs/stories")
            if data["type"] == "story":
                check_story(text, names)
            if "stale_after" in data and dt.date.today() >= data["stale_after"]:
                print(f"warning: recheck the sources in docs/{name} ({data['stale_after']})", file=sys.stderr)
            docs[name] = data
        except ValueError as exc:
            raise ValueError(f"docs/{name}: {exc}") from exc
    return docs


def check_relations(docs):
    successors = {}
    for name, data in docs.items():
        seen = {name}
        for field in RELATIONS:
            for other in data[field]:
                if other not in docs:
                    raise ValueError(f"docs/{name} {field} missing docs/{other}")
                if other in seen:
                    raise ValueError(f"docs/{name} has a self or conflicting relation to docs/{other}")
                seen.add(other)
                if field == "replaces":
                    if docs[other]["status"] != "deprecated" or data["status"] != "stable" or other in successors:
                        raise ValueError(f"docs/{other} needs a single stable replacement for a deprecated page")
                    successors[other] = name
                if field == "requires" and docs[other]["status"] == "deprecated":
                    raise ValueError(f"docs/{name} requires deprecated docs/{other}")
    graph = {name: sorted(docs[name]["requires"]) for name in sorted(docs)}
    try:
        order = list(graphlib.TopologicalSorter(graph).static_order())
    except graphlib.CycleError as exc:
        raise ValueError("requires cycle: " + " -> ".join(exc.args[1])) from exc
    return order, successors


def reading_order(docs, paths, order):
    """Follow explicit prerequisites only. A path is a selector, never an input file to open."""
    selected = set()
    for raw in paths:
        path = Path(raw)
        if path.is_absolute() or ".." in path.parts or not path.parts:
            raise ValueError("use a repository-relative file path")
        for name, data in docs.items():
            if data["status"] == "deprecated":
                continue
            for target in data["applies_to"]:
                if (Path(target[:-3]) in path.parents if target.endswith("/**") else path == Path(target)):
                    selected.add(name)
    for name in reversed(order):
        if name in selected:
            selected.update(docs[name]["requires"])
    return [name for name in order if name in selected]


def render(docs, successors):
    rows = ["| Document | Type | Read when | Read first |", "| --- | --- | --- | --- |"]
    for name, data in sorted(docs.items()):
        if data["type"] == "story":
            continue
        kind = data["type"]
        if data["status"] != "stable":
            kind += f" ({data['status']})"
        if name in successors:
            new = successors[name]
            kind += f" · [replaced by {new}](docs/{new})"
        requires = ", ".join(f"[{other}](docs/{other})" for other in sorted(data["requires"]))
        rows.append(f"| [{name}](docs/{name}) | {kind} | {data['read_when']} | {requires or '—'} |")
    return "\n".join(rows)


def run(root, write, paths=None):
    agents = root / "AGENTS.md"
    if agents.is_symlink():
        raise ValueError("AGENTS.md must be a regular file")
    original = agents.read_bytes().decode("utf-8")
    if original.count(BEGIN) != 1 or original.count(END) != 1 or original.index(BEGIN) > original.index(END):
        raise ValueError("AGENTS.md needs one ordered pair of docs-map markers")
    before, _, rest = original.partition(BEGIN)
    after = rest.partition(END)[2]
    pages = {}
    for pattern in ("*.md", "docs/**/*.md", "skills/journal/**/*.md", ".agents/skills/**/*.md", "vendor/README.md",
                    ".claude/skills/impeccable/SKILL.md", ".claude/agents/*.md", "design-kit/**/*.md", "site/README.md"):
        for path in sorted(root.glob(pattern)):
            name = path.relative_to(root).as_posix()
            if root not in path.resolve().parents:
                raise ValueError(f"{name} points outside the repository")
            text = path.read_text(encoding="utf-8")
            pages[name] = "\n".join(prose(text))
    if "@AGENTS.md" not in pages.get("CLAUDE.md", "").splitlines():
        raise ValueError("CLAUDE.md must import @AGENTS.md")
    docs = read_docs(root, pages)
    order, successors = check_relations(docs)
    if paths:
        for name in reading_order(docs, paths, order):
            print(f"docs/{name} [{docs[name]['status']}]")
        return
    block = "\n\n" + render(docs, successors) + "\n\n"
    if len(block.encode("utf-8")) > 8192:
        print("warning: documentation map exceeds 8 KB", file=sys.stderr)
    newline = "\r\n" if "\r\n" in original else "\n"
    updated = before + BEGIN + block.replace("\n", newline) + END + after
    # A renamed document may still be linked in the old map. Validate its replacement.
    pages["AGENTS.md"] = "\n".join(prose(updated))
    check_links(root, pages)
    check_skills(root, pages)
    if updated != original:
        if not write:
            raise ValueError("AGENTS.md map is out of date. Run python3 scripts/docs.py --write")
        agents.write_bytes(updated.encode("utf-8"))
    print(f"{len(docs)} documents checked. AGENTS.md map {'updated' if updated != original else 'current'}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="validate without writing")
    mode.add_argument("--write", action="store_true", help="validate and regenerate the map in AGENTS.md")
    mode.add_argument("--for", dest="paths", nargs="+", metavar="PATH", help="list applicable docs in reading order")
    try:
        args = parser.parse_args()
        run(ROOT, args.write, args.paths)
    except (OSError, ValueError, SyntaxError) as error:
        sys.exit(f"docs: {error}")
