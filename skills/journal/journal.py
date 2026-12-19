#!/usr/bin/env python3
"""Development journal: search, read, record, maintain and purge notes.

Standard library only. The search index is built in memory on every call, so
nothing on disk can go stale. Markdown stays the only source of truth.
Notes are data: nothing read from them is ever executed.
"""

import argparse
import collections
import contextlib
import datetime as dt
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

VERSION = "1.2.0-rc.1"  # The release that this file belongs to: each journal keeps its own copy.
VAULT = Path(os.environ.get("JOURNAL_VAULT") or Path(__file__).resolve().parents[1]).resolve()
WIKI, RAW, INBOX = VAULT / "wiki", VAULT / "raw" / "entries", VAULT / "inbox"
ARCHIVE = VAULT / "raw" / "briefs"
USAGE = VAULT / "tools" / "usage.tsv"
SYNONYMS = VAULT / "synonyms.md"  # optional: "- package manager: npm, pnpm, yarn", one group per line
ALL = "All projects"
NUDGE_LINES = 40  # transcript lines before a session counts as long enough for a retro; JOURNAL_RETRO_LINES changes it
def setting(name, default):
    """A whole number from 1 in the environment variable `name`, or the default."""
    try:
        return max(1, int(os.environ.get(name, default)))
    except ValueError:
        return default


# An import is due at this many briefs or this age of the oldest one: JOURNAL_IMPORT_BRIEFS and JOURNAL_IMPORT_HOURS change them.
CLAIM_COUNT, CLAIM_HOURS = setting("JOURNAL_IMPORT_BRIEFS", 40), setting("JOURNAL_IMPORT_HOURS", 72)
STALE_IMPORT_HOURS = 1
CONSOLIDATE_COUNT = setting("JOURNAL_CONSOLIDATE_ENTRIES", 20)  # entries for all projects that make a domain due for the curator
# A header that does not follow the format still starts a brief: its groups are None and nothing is lost with its neighbour.
AUTHOR = r"(?!All\b)[A-Z][A-Za-z0-9-]{0,29}"  # One capitalised word: the product that wrote the brief, or Owner.
NAME_OF_MODEL = r"[A-Za-z0-9][A-Za-z0-9._:/+-]*(?: [A-Za-z0-9._:/+-]+){0,5}"  # The model as the client names it, optional.
BRIEF = re.compile(r"^## Brief\b(?: (\S+) (" + AUTHOR + r") (?!Code )(\S.*?)[ \t]*$|.*$)", re.M)
TYPES = ("Lesson", "Reusable solution", "Research", "Experiment", "Decision", "Milestone")
REQUIRED = ("entry_id", "title", "status", "confidence", "entry_type", "author", "date",
            "topics", "projects", "summary", "keywords", "applies_when", "raw")
STATUSES = ("Current", "Superseded", "Consolidated")
SECRETS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|glpat-[\w-]{16,}|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY(?:.*?-----END[^\n]*|.*)"
    r"|xox[abprs]-[A-Za-z0-9-]{10,}|\bsk-(?=[\w-]*\d)[A-Za-z0-9_-]{20,}|\b[sr]k_(?:live|test)_\w{10,}|whsec_\w{16,}"
    r"|npm_[A-Za-z0-9]{30,}|AIza[\w-]{30,}|eyJ[\w-]{20,}\.[\w-]{10,}"
    r"|(?i:\bbearer\s+(?=[^\s\"'`]*\d)[\w.~+/=-]{16,})|://[^\s:/@]+:(?=[^\s:/@]*\d)[^\s:/@$<{*]{6,}@"
    r"|(?i:(?:password|passwd|secret|token|api[_-]?key|access[_-]?key)(?:_\w+)?[\"']?\s*[=:]\s*[\"']?"
    r"(?=[^\s\"']*\d)(?=[^\s\"']*[a-z])[^\s\"'<>$*{}()\[\]`,;]{10,})", re.S)
STOP = set("""a after an and are as at be been before but by can did do does for from had has have how i if in into is it its
me my no not of on or our should so than that the their then there these they this to use used using was we were
what when where which while who why will with you your""".split())


def die(message, code=2):
    print(hide(message), file=sys.stderr)
    raise SystemExit(code)


def hide(text):
    """A note or a brief written without this tool can hold a credential: never print it."""
    return SECRETS.sub("[hidden: looks like a credential]", str(text))


def load(path):
    """Read a note. Bytes that are not UTF-8 survive a later write unchanged."""
    return path.read_text(encoding="utf-8", errors="surrogateescape")


# ---------- notes ----------

def scalar(value):
    if value.startswith('"') and len(value) > 1 and value.endswith('"') and '"' not in value[1:-1] and "\\" not in value:
        return value[1:-1]  # What json.loads gives for a quoted string without escapes, and what its fallback gives
    if value.startswith('"'):
        try:
            return json.loads(value)
        except ValueError:
            return value.strip('"')
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    return value


def split_note(text):
    """Return the frontmatter block (with fences) and the body."""
    end = text.find("\n---\n", 4) if text.startswith("---\n") else -1  # The same as matching ---\n.*?\n---\n, without a regex
    return (text[:end + 5], text[end + 5:]) if end >= 0 else ("", text)


PROPERTY = re.compile(r"^([a-z_]+):[ \t]*(.*?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^## (.*)$", re.M)


def properties(text):
    fields, key = {}, ""
    for line in split_note(text)[0].splitlines()[1:-1]:
        if line.startswith("  - "):  # a list item never matches PROPERTY, which needs a letter first
            if isinstance(fields.get(key), list):
                fields[key].append(scalar(line[4:].strip()))
            continue
        match = PROPERTY.match(line)
        if match:
            key, value = match.groups()
            fields[key] = scalar(value) if value else []
    return fields


def blocks(text):
    """Split a body into [heading, text] blocks at H2 headings outside code fences."""
    result, fence = [["", []]], None
    for line in split_note(text)[1].split("\n"):
        marker = FENCE.match(line) if line[:1] in (" ", "`", "~") else None  # a fence starts with a space, ` or ~
        if marker:
            run, rest = marker.groups()
            if fence is None:
                fence = run
            elif run.startswith(fence) and not rest.strip():
                fence = None
        elif fence is None and line.startswith("## "):
            result.append([line[3:].strip(), []])
            continue
        result[-1][1].append(line)
    return [(heading, "\n".join(lines).strip()) for heading, lines in result]


def sections(text):
    return dict(blocks(text))


def section(text, heading):
    """One H2 section, as sections(text).get(heading, ""). Without a code fence in the note, it skips the parse of the whole body."""
    if "```" in text or "~~~" in text:
        return sections(text).get(heading, "")
    body = split_note(text)[1]
    marks = list(HEADING.finditer(body))
    found = ""
    for i, mark in enumerate(marks):
        if mark[1].strip() == heading:
            found = body[mark.end() + 1:marks[i + 1].start() if i + 1 < len(marks) else len(body)].strip()
    return found


def replace_section(text, heading, content):
    """Replace one H2 section; the rest of the note is kept byte for byte."""
    head, body = split_note(text)
    pattern = re.compile(r"(^## " + re.escape(heading) + r"[ \t]*\n)(.*?)(?=^## |\Z)", re.S | re.M)
    last = None
    for last in pattern.finditer(body):
        pass
    if last is None:
        return head + body.rstrip("\n") + "\n\n## " + heading + "\n" + content + "\n"
    tail = body[last.end():]
    return head + body[:last.start()] + last[1] + content + "\n" + ("\n" if tail else "") + tail


class Note:
    def __init__(self, path, text):
        self.path, self.text, self.name = path, text, path.stem
        self.kind = path.parent.name
        self.props = properties(text)

    def refresh(self, text):
        self.text, self.props = text, properties(text)


def load_wiki():
    return {path.stem: Note(path, load(path))
            for folder in ("entries", "guidelines", "domains", "topics", "projects")
            for path in sorted((WIKI / folder).glob("*.md"))}


def short(name):
    match = re.match(r"JRN-\d+", name)
    return match[0] if match else name


def number(name):
    match = re.match(r"JRN-(\d+)", name)
    return int(match[1]) if match else -1


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


# ---------- writing ----------

def inside(path):
    """Refuse links and anything outside the vault before a write or a delete."""
    if path.is_symlink() or not path.parent.resolve().is_relative_to(VAULT):
        die(f"Refused: {path} is a link or lies outside the vault.")
    return path


@contextlib.contextmanager
def locked():
    """One writer at a time. The system releases the lock if the process dies."""
    with open(os.open(inside(VAULT / "tools" / ".journal.lock"), os.O_RDWR | os.O_CREAT, 0o644), "r+") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield handle


def highest(handle):
    """The highest number ever given. The lock file remembers it, so that a purge never frees a number."""
    handle.seek(0)
    saved = handle.read().strip()
    used = [number(path.stem) for folder in (RAW, WIKI / "entries") for path in folder.glob("JRN-*.md")]
    top = max([int(saved) if saved.isdigit() else 0, *used])
    if str(top) != saved:
        remember(handle, top)
    return top


def remember(handle, value):
    """One write of a fixed width, so that a crash leaves the old number or the new one, never an empty file."""
    os.pwrite(handle.fileno(), f"{value:>15}\n".encode(), 0)
    os.fsync(handle.fileno())


def write(path, text):
    inside(path)
    handle, temporary = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", errors="surrogateescape") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(temporary)
        raise


def append(path, text):
    """Add text on a line of its own, also after a last line without a line break: a brief starts with its header."""
    with open(inside(path), "ab+") as stream:
        if stream.seek(0, os.SEEK_END):
            stream.seek(-1, os.SEEK_END)
            text = text if stream.read(1) == b"\n" else "\n" + text
        stream.write(text.encode("utf-8", "surrogateescape"))


def record_usage(command, results, characters):
    """Counts only: never the query and never the project."""
    if USAGE.is_symlink():
        return
    with contextlib.suppress(OSError):
        with open(USAGE, "a", encoding="utf-8") as stream:
            stream.write(f"{dt.date.today()}\t{command}\t{results}\t{characters}\n")


# ---------- projects ----------

def current_project(notes, given=""):
    """Match --project, the Git remote or the folder name to a project page. Returns the name and whether it was matched."""
    pages = [note for note in notes.values() if note.kind == "projects"]
    title = lambda note: note.name.replace("Project — ", "", 1)
    known = lambda note: {value.casefold() for value in
                          [title(note), *as_list(note.props.get("aliases")), *as_list(note.props.get("repos"))]}
    if given:
        return next((title(page) for page in pages if given.casefold() in known(page)), given), True
    git = lambda *command: subprocess.run(("git", *command), capture_output=True, text=True, timeout=5).stdout.strip()
    try:
        remote, top = git("remote", "get-url", "origin"), git("rev-parse", "--show-toplevel")
    except (OSError, subprocess.TimeoutExpired):
        remote = top = ""
    match = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", remote)
    folders = [Path(top).name] if top else [folder.name for folder in (Path.cwd(), *Path.cwd().parents)]
    for value in filter(None, (match and match[1], *folders)):
        for page in pages:
            if value.casefold() in known(page):
                return title(page), True
    return (match[1].split("/")[1] if match else folders[0]), False


# ---------- search ----------

def words(query):
    """Content words and quoted phrases, in order, without repeats."""
    found = [a or b for a, b in re.findall(r'"([^"]+)"|([^\s",;()]+)', query.casefold())]
    cleaned = (re.sub(r"^\W+|\W+$", "", word) for word in found)
    return [word for word in dict.fromkeys(cleaned) if word and word not in STOP][:24]


def rules(note):
    for match in re.finditer(r"^### ([A-Z]+-\d+) ([^\n]*)\n(.*?)(?=^### |\Z)", sections(note.text).get("Rules", ""), re.S | re.M):
        yield match[1], match[2].strip(), match[3].strip()


def documents(notes, project, every_project, every_status, kind, domain):
    """Yield searchable documents and count those hidden because of their project."""
    hidden = []
    by_id = {short(note.name): note for note in notes.values() if note.kind == "entries"}
    result = []
    for note in notes.values():
        props = note.props
        if domain and str(props.get("domain", "")).casefold() != domain.casefold():
            continue
        if note.kind == "guidelines" and kind != "entries" and props.get("status") in ("Approved", "Draft"):
            for rule, title, body in rules(note):
                if "(Retired" in title:
                    continue
                cited = [by_id[key].props for key in dict.fromkeys(re.findall(r"\[\[(JRN-\d+)", body)) if key in by_id]
                keys = " ".join(f"{p.get('title')} {p.get('keywords')} {p.get('applies_when')}" for p in cited)
                lines = dict(re.findall(r"^- ([A-Z][a-z ]+): (.*)$", body, re.M))
                result.append(dict(
                    id=rule, kind="rule", title=title, keys=keys, status=props["status"],
                    claim=lines.get("Do", ""), when=lines.get("Applies to") or props.get("scope", ""), confidence="",
                    date=props.get("last_consolidated", ""), projects=[props.get("scope", "")],
                    text=re.sub(r"^- Sources?:.*$", "", body, flags=re.M)))
        elif note.kind == "entries" and kind != "rules":
            if props.get("status") != "Current" and not every_status:
                continue
            document = dict(
                id=short(note.name), kind="entry", title=props.get("title", ""), status=props.get("status", ""),
                keys=f"{props.get('keywords')} {props.get('applies_when')} {' '.join(as_list(props.get('tools')))}",
                claim=props.get("summary", ""), when=props.get("applies_when", ""), confidence=props.get("confidence", ""),
                date=props.get("checked") or props.get("date", ""), projects=as_list(props.get("projects")),
                confirmed=str(props.get("confirmed", "")), text=section(note.text, "What to do"))
            visible = every_project or {p.casefold() for p in document["projects"]} & {project.casefold(), ALL.casefold()}
            (result if visible else hidden).append(document)
    return result, hidden


def synonym_groups():
    """Groups of words that mean the same in a search, from synonyms.md. A missing file means no groups."""
    groups = []
    with contextlib.suppress(OSError):
        for line in load(SYNONYMS).splitlines():
            match = re.match(r"^- ([^:\n]+):(.+)$", line.strip())
            if match:
                group = [" ".join(word.replace('"', "").casefold().split()) for word in [match[1], *match[2].split(",")]]
                groups.append([word for word in dict.fromkeys(group) if word])
    return groups


def expand(terms, groups):
    """Each query term, or pair of terms, becomes a slot of alternatives: a slot matches when any of its words does."""
    lookup = {word: group for group in groups for word in group}
    slots, i = [], 0
    while i < len(terms):
        pair = f"{terms[i]} {terms[i + 1]}" if i + 1 < len(terms) else ""
        if pair in lookup:
            slots.append(lookup[pair]); i += 2
        else:
            slots.append(lookup.get(terms[i], [terms[i]])); i += 1
    return slots


def rank(docs, terms, limit):
    if not docs or not terms:
        return []
    slots = expand(terms, synonym_groups())
    base = sqlite3.connect(":memory:")
    base.execute("create virtual table d using fts5(title, keys, claim, text, tokenize='porter unicode61')")
    base.executemany("insert into d(rowid, title, keys, claim, text) values (?,?,?,?,?)",
                     [(i, *(d[k].encode("utf-8", "replace").decode() for k in ("title", "keys", "claim", "text"))) for i, d in enumerate(docs)])
    coverage, usable = {}, []
    for slot in slots:
        phrase = " OR ".join('"' + word.replace('"', "") + '"' for word in slot)
        rows = base.execute("select rowid from d where d match ?", (phrase,)).fetchall()
        if rows:
            usable.append(f"({phrase})")
        for (row,) in rows:
            coverage[row] = coverage.get(row, 0) + 1
    needed = min(2, len(slots))
    if not usable:
        return []
    order = [row for (row,) in base.execute("select rowid from d where d match ? order by bm25(d, 8, 5, 4, 2), rowid", (" OR ".join(usable),))]
    full = [row for row in order if coverage[row] == len(slots)]
    # A note that holds every word of the query comes first; partial matches are shown only when none does, and are marked.
    chosen = full or [row for row in order if coverage[row] >= needed]
    return [{**docs[row], "matched": coverage[row], "words": len(slots)} for row in chosen][:limit]


def cut(value, limit):
    line = " ".join(str(value).split())
    return line if len(line) <= limit else line[:limit - 1].rstrip() + "…"


def waiting_briefs():
    """Briefs that are not imported yet: (file, header match, body)."""
    for path in [INBOX / "inbox.md", *sorted(INBOX.glob("importing-*.md")), *sorted(INBOX.glob("purging-*.md"))]:
        with contextlib.suppress(FileNotFoundError):
            yield from ((path, match, body) for match, body in split_briefs(load(path))[1])


def split_briefs(text):
    marks = list(BRIEF.finditer(text))
    ends = [mark.start() for mark in marks[1:]] + [len(text)]
    return text[:marks[0].start()] if marks else text, [(m, text[m.end():e]) for m, e in zip(marks, ends)]


def inbox_state():
    now, count, ages = dt.datetime.now(dt.timezone.utc), 0, []
    for path in [INBOX / "inbox.md", *INBOX.glob("purging-*-inbox.md")]:
        with contextlib.suppress(FileNotFoundError):
            for match in BRIEF.finditer(load(path)):
                count += 1
                with contextlib.suppress(ValueError):
                    ages.append((now - dt.datetime.strptime(match[1] or "", "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)).total_seconds() / 3600)
    oldest = max(ages, default=0)
    return count, oldest, count >= CLAIM_COUNT or oldest >= CLAIM_HOURS


def belongs(match, project):
    return (match[3] or "").casefold() == project.casefold()


def find(args):
    terms = words(" ".join(args.terms))
    if not terms:
        die("Give at least one tool, error or subject word.")
    notes = load_wiki()
    project, matched = current_project(notes, args.project)
    docs, hidden = documents(notes, project, args.all_projects, args.all_status, args.kind, args.domain)
    results, elsewhere = rank(docs, terms, args.limit), rank(hidden, terms, 99)
    briefs = []
    for path, match, body in waiting_briefs():
        if args.all_projects or belongs(match, project) or belongs(match, ALL):
            text = body.casefold()
            if sum(bool(re.search(r"(?<!\w)" + re.escape(term), text)) for term in terms) >= min(len(terms), max(2, (len(terms) + 1) // 2)):
                briefs.append({"brief": match[0][3:], "file": path.name, "text": cut(body, 220)})
    count, oldest, due = inbox_state()
    if args.json:
        fields = ("id", "kind", "title", "status", "confidence", "date", "projects", "claim", "when")
        output = json.dumps({"project": project, "results": [{**{k: r[k] for k in fields}, "matched_words": r["matched"], "query_words": r["words"],
                                                               **({"confirmed": int(r["confirmed"])} if r.get("confirmed", "").isdigit() else {})} for r in results],
                             "hidden_in_other_projects": len(elsewhere), "briefs": briefs[:3],
                             "inbox": {"briefs": count, "oldest_hours": round(oldest), "claim_due": due}}, ensure_ascii=False)
    else:
        lines = []
        for r in results:
            held = f"held {r['confirmed']}x" if r.get("confirmed", "").isdigit() else ""
            partial = f"partial: {r['matched']} of {r['words']} words" if r["matched"] < r["words"] else ""
            facts = ", ".join(filter(None, (partial, r["status"], r["confidence"], held, r["date"], "; ".join(r["projects"]))))
            lines += [f"{r['id']} {cut(r['title'], 130)} [{facts}]", f"  {cut(r['claim'], 240)}", f"  When: {cut(r['when'], 150)}"]
        if not results:
            lines.append("No recorded note matches.")
        lines += [f"Waiting in {b['file']}: {b['brief']}\n  {b['text']}" for b in briefs[:3]]
        if elsewhere:
            lines.append(f"{len(elsewhere)} more in other projects (--all-projects).")
        if not matched and not args.all_projects:
            lines.append(f"No project page for {project!r}: shown are its waiting briefs and the notes for all projects. Another name: --project NAME.")
        if results:
            lines.append("Open with: journal.py read ID")
        if due:
            lines.append(f"Import due: {count} briefs, oldest {oldest:.0f} h. Run: journal.py claim")
        output = "\n".join(lines)
        if len(output) > args.chars:
            output = output[:args.chars].rstrip() + "\n[Cut. Use a narrower query or raise --chars.]"
    print(hide(output))
    record_usage("find", len(results), len(output))


def read(args):
    notes = load_wiki()
    entries = {short(note.name): note for note in notes.values() if note.kind == "entries"}
    ruled = {rule: (note, title, body) for note in notes.values() if note.kind == "guidelines" for rule, title, body in rules(note)}
    parts = []
    for key in args.ids:
        key = Path(key).stem.strip() if key.endswith(".md") else key.strip()
        rule = key.upper()
        if rule in ruled and not args.section:
            note, title, body = ruled[rule]
            body = re.sub(r"\[\[(JRN-\d+)[^\]]*\]\]", r"\1", body)
            parts.append(f"{rule} {title} [{note.props.get('status')}, {note.name}]\n{body}")
            continue
        note = ruled[rule][0] if rule in ruled else entries.get(short(key.upper() if key.upper().startswith("JRN-") else key)) or notes.get(key)
        if note is None:
            die(f"Not found: {key}")
        content = sections(note.text)
        default = {"entries": ("What to do",), "guidelines": ("Pitfalls", "Open points")}.get(note.kind, ("Links",))
        wanted = args.section or default
        missing = [heading for heading in wanted if heading not in content]
        if missing and args.section:
            die(f"No section {missing[0]!r} in {note.name}. Available: {', '.join(filter(None, content))}")
        props = note.props
        facts = [props.get("status"), props.get("confidence"), props.get("checked") or props.get("date"), "; ".join(as_list(props.get("projects")))]
        facts += [f"tools {', '.join(as_list(props['tools']))}"] if props.get("tools") else []
        head = f"{short(note.name)} {props.get('title', '')} [{', '.join(filter(None, facts))}]"
        replaced = [rule for rule, (_, _, body) in ruled.items() if f"[[{note.name}]]" in body or f"[[{note.name}|" in body]
        if props.get("status") == "Consolidated" and replaced:
            head += f"\nConsolidated: follow {', '.join(replaced)} instead."
        elif props.get("status") == "Superseded":
            head += "\nSuperseded: history only. See Links for the note that replaces it."
        parts.append(head + "".join(f"\n## {h}\n{content[h]}" for h in wanted if h in content))
    output = "\n\n".join(parts)
    if len(output) > args.chars:
        output = output[:args.chars].rstrip() + "\n[Cut. Use --section or raise --chars.]"
    print(hide(output))
    record_usage("read", len(args.ids), len(output))


# ---------- inbox ----------

def valid_date(value):
    with contextlib.suppress(ValueError, TypeError):
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)) and bool(dt.date.fromisoformat(value))
    return False


CONTROL = r"\x00-\x1f\x7f-\x9f\u2028-\u202e\u2066-\u2069"  # Also the characters that reverse the direction of a text.
UNFIT = re.compile(rf"[\\/:#^\[\]|{CONTROL}]|^[\W_]*$")
UNFIT_TEXT = 'needs a letter or a digit, and cannot hold \\ / : # ^ [ ] | or control characters, or start with "Code ". Use the short repository name.'


def author(text):
    if not re.fullmatch(AUTHOR, text):
        raise argparse.ArgumentTypeError("write one capitalised word, such as Claude, Codex, Copilot or Owner")
    return text


def add(args):
    body = sys.stdin.read().strip()
    problems = [f"missing '{label}:'" for label in ("What happened", "What to do next time", "Evidence")
                if not re.search(r"^" + label + r":\s*(?!What happened:|What to do next time:|Evidence:)\S", body, re.M)]
    if BRIEF.search(body):
        problems.append("the body holds a brief header; add one brief per call")
    if re.search(r"(?m)^Grounding:", body):
        problems.append("a Grounding line is written by the hook, not by the agent")
    if len(body) > 6000:
        problems.append("longer than 6,000 characters; keep the finding and its evidence, not the logs")
    if args.date and not valid_date(args.date):
        problems.append("--date is not YYYY-MM-DD")
    if args.model and (len(args.model) > 60 or not re.fullmatch(NAME_OF_MODEL, args.model)):
        problems.append("--model is the name of a model in letters, digits and . _ : / + -, at most 60 characters")
    if problems:
        die("Brief refused: " + "; ".join(problems) + ".")
    if SECRETS.search(body) or SECRETS.search(args.project) or SECRETS.search(args.model):
        die("Brief refused: it holds text that looks like a credential. Describe it without the value.", 3)
    stamp, project = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), args.project.strip()
    header = f"## Brief {stamp} {args.author} {project}"
    if UNFIT.search(project) or len(project) > 80 or not belongs(BRIEF.match(header), project):
        die(f"Brief refused: bad project name. It {UNFIT_TEXT}")
    trailer = f"\nSuggested type: {args.type}\nDate: {args.date or dt.date.today()}\n" + (f"Model: {args.model}\n" if args.model else "")
    with locked():
        restore_briefs()
        append(INBOX / "inbox.md", f"\n{header}\n{body}{trailer}")
        count, oldest, due = inbox_state()
    print(f"Added. {count} briefs waiting, oldest {oldest:.0f} h." + (" Import due: journal.py claim" if due else ""))


def claim(args):
    now = dt.datetime.now(dt.timezone.utc)
    free = (path for path in iter(lambda: INBOX / f"importing-{now:%Y%m%dT%H%MZ}-{random.randrange(10**6):06d}.md", None) if not path.exists())
    claimed = []
    with locked():
        restore_briefs()
        for path in sorted(INBOX.glob("importing-*.md")):
            with contextlib.suppress(ValueError, FileNotFoundError):
                started = dt.datetime.strptime(path.name.split("-")[1], "%Y%m%dT%H%MZ").replace(tzinfo=dt.timezone.utc)
                if now - started > dt.timedelta(hours=STALE_IMPORT_HOURS):
                    target = next(free)
                    os.rename(inside(path), target)
                    claimed.append(target)
        count, oldest, due = inbox_state()
        if due or (args.force and count):
            target = next(free)
            with contextlib.suppress(FileNotFoundError):
                os.rename(inside(INBOX / "inbox.md"), target)
                claimed.append(target)
                # The index links to the inbox, so leave an empty one. A shell may have created it already: append, never replace.
                head = split_briefs(load(target))[0].strip() or "# Inbox"
                if not (INBOX / "inbox.md").exists():
                    append(INBOX / "inbox.md", head + "\n")
    print("\n".join(f"claimed {path}" for path in claimed) or f"Nothing to claim: {count} briefs, oldest {oldest:.0f} h. An import is due at {CLAIM_COUNT} briefs or {CLAIM_HOURS} h; --force claims them now.")


def archive(args):
    """Keep the briefs of a finished import in raw/, also those that only updated a note or were dropped."""
    source = INBOX / Path(args.file).name
    target = ARCHIVE / source.name.replace("importing-", "briefs-", 1)
    with locked():
        if not source.name.startswith("importing-") or not source.is_file():
            die(f"Refused: {source.name} is not a claimed file of the inbox.")
        if SECRETS.search(load(source)):
            die(f"Refused: {source.name} holds text that looks like a credential. Remove the value from the file, then repeat.", 3)
        inside(ARCHIVE).mkdir(parents=True, exist_ok=True)
        if target.exists():
            die(f"Refused: {target.name} exists.")
        os.rename(inside(source), inside(target))
    print(f"Archived. Link it in the line of wiki/log.md: [[{target.stem}]]")


# ---------- links, diagrams, index ----------

LINK = re.compile(r"^- (?:([^\[\]]+?): )?\[\[([^\]|#]+)\]\](.*)$")
EDGE = {"Raw source": "source", "Domain": "domain", "Topic": "topic", "Project": "project", "Related": "related",
        "Consolidated into": "consolidated into", "Also consolidated into": "consolidated into",
        "Source": "source", "Absorbed entry": "absorbs"}


def note_links(text):
    return [(m[1] or "", m[2].split("/")[-1], m[3]) for m in map(LINK.match, sections(text).get("Links", "").splitlines()) if m]


def edge(label, target):
    if label in EDGE:
        return EDGE[label]
    if label.startswith(("Main page", "Second page")):
        return label[:label.index(" page") + 5].casefold()
    return "guideline" if target.startswith("Guideline") else "entry"


def diagram(name, links):
    quote = lambda value: value.replace('"', "#quot;")
    lines = ["```mermaid", f"%% Title: What {quote(short(name))} connects to", "flowchart LR", f'  note["{quote(short(name))}"]']
    lines += [f'  note -->|"{edge(label, target)}"| n{i}["{quote(short(target))}"]' for i, (label, target, _) in enumerate(links[:40])]
    return "\n".join(lines + ["```"])


def drawn(text):
    """Labels of the linked nodes. Older diagrams write the raw note as "JRN-1 raw"."""
    return [re.sub(r"^(JRN-\d+) raw$", r"\1", label) for label in re.findall(r'\["(.+?)"\]', sections(text).get("Diagram", ""))[1:]]


def set_links(note, links):
    lines = [f"- {label + ': ' if label else ''}[[{target}]]{rest}" for label, target, rest in links]
    others = [line for line in sections(note.text).get("Links", "").splitlines() if line.strip() and not LINK.match(line)]
    text = replace_section(note.text, "Links", "\n".join(lines + others))
    note.refresh(replace_section(text, "Diagram", diagram(note.name, links)))


def expected_links(note):
    """Links that the frontmatter of an entry implies."""
    props = note.props
    yield "Raw source", short(note.name)
    if props.get("domain"):
        yield "Domain", f"Domain — {props['domain']}"
    yield from (("Topic", f"Topic — {topic}") for topic in as_list(props.get("topics")))
    yield from (("Project", f"Project — {project}") for project in as_list(props.get("projects")))
    if props.get("status") == "Consolidated" and props.get("consolidated_into"):
        yield "Consolidated into", home(note)


def index_row(note):
    status = f" ({note.props['status']})" if note.props.get("status") else ""
    return f"- [[{note.name}]]: {cut(note.props.get('summary', ''), 180)}{status}"


def sync(notes, index):
    """Add what is missing on either side of a link. Returns changed notes, the index text and problems."""
    problems, changed = [], set()
    links = {name: note_links(note.text) for name, note in notes.items()}
    linked = {name: {other for _, other, _ in found} for name, found in links.items()}  # a set: hubs hold thousands of links
    has = lambda name, target: target in linked[name]

    def put(name, label, target):
        if has(name, target):
            return
        position = len(links[name])
        if notes[name].kind in ("domains", "topics", "projects") and target.startswith("JRN-"):
            position = next((i for i, (_, other, _) in enumerate(links[name]) if number(other) > number(target)), position)
        links[name].insert(position, (label, target, ""))
        linked[name].add(target)
        changed.add(name)

    for name, note in notes.items():
        if note.kind == "entries":
            for label, target in expected_links(note):
                if label != "Raw source" and target not in notes:
                    problems.append(("missing-hub", f"{short(name)} names {target}, which has no page"))
                    continue
                put(name, label, target)
        elif note.kind == "guidelines":
            if f"Domain — {note.props.get('domain')}" in notes:
                put(name, "Domain", f"Domain — {note.props['domain']}")
            for rule, _, body in rules(note):
                for target in re.findall(r"\[\[(JRN-[^\]|#]+)\]\]", "\n".join(re.findall(r"^- Sources?:.*$", body, re.M))):
                    if target in notes:
                        put(name, "Source", target)
    for name in list(links):
        for label, target, _ in list(links[name]):
            if target not in notes:
                if not (label == "Raw source" and (RAW / f"{target}.md").is_file()):
                    problems.append(("broken-link", f"{short(name)} links to {cut(target, 80)}, which does not exist"))
                continue
            kinds = notes[name].kind, notes[target].kind
            if kinds == ("entries", "entries"):
                put(target, "Related", name)
            elif kinds[0] == "entries" and kinds[1] != "guidelines":
                put(target, "", name)
            elif kinds == ("entries", "guidelines"):
                put(target, "Source", name)
            elif kinds == ("guidelines", "entries") and not has(target, name):
                if notes[target].props.get("status") == "Consolidated":
                    put(target, "Also consolidated into", name)
                else:
                    problems.append(("unfinished-consolidation", f"{short(target)} is cited by {name} but is {notes[target].props.get('status')}"))
            elif kinds == ("guidelines", "domains"):
                put(target, "", name)
            elif kinds[0] in ("domains", "topics", "projects") and kinds[1] == "entries" and not has(target, name):
                problems.append(("extra-hub-link", f"{name} lists {short(target)}, which does not name it"))
    for name in changed:
        set_links(notes[name], links[name])
    for name, note in notes.items():
        targets = [short(target).replace('"', "#quot;") for _, target, _ in links[name]]
        shown = drawn(note.text)
        if name not in changed and (len(shown) != min(40, len(targets)) or not set(shown) <= set(targets)):
            set_links(note, links[name])
            changed.add(name)

    # The index is read once into lines: a note's row is found by name, not by a search of the whole text for each note.
    lines = index.split("\n")
    rows = {}
    for i, line in enumerate(lines):
        match = re.match(r"^- \[\[([^\]]*)\]\]", line)
        if match:
            rows.setdefault(match[1], i)
    added = {}
    for name, note in notes.items():
        row = index_row(note)
        if name in rows:
            lines[rows[name]] = row
            continue
        heading = f"## {note.kind.capitalize()}"
        if heading not in lines:
            problems.append(("index", f"no {heading} section in the index"))
            continue
        added.setdefault(heading, []).append(row)
    for heading, new in added.items():
        start = lines.index(heading)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        last = max(i for i in range(start, end) if lines[i].strip())
        lines[last + 1:last + 1] = new
    return changed, "\n".join(lines), problems


def links_command(args):
    with locked() if args.write else contextlib.nullcontext():
        notes = load_wiki()
        before = load(WIKI / "index.md")
        changed, index, problems = sync(notes, before)
        if args.write:
            for name in sorted(changed):
                write(notes[name].path, notes[name].text)
            if index != before:
                write(WIKI / "index.md", index)
    print(f"{'Updated' if args.write else 'To update'}: {len(changed)} notes, index {'changed' if index != before else 'unchanged'}.")
    for name in sorted(changed)[:args.show]:
        print(f"  {cut(name, 100)}")
    for kind, message in problems[:args.show]:
        print(f"{kind}: {message}")


def new(args):
    """Create one entry from JSON on stdin: raw note, wiki note, links, hubs, index."""
    try:
        data = json.load(sys.stdin)
    except ValueError as error:
        die(f"Entry refused: not valid JSON ({error}).")
    body = ("what_to_do", "what_happened", "context", "evidence", "history")
    needed = ("title", "summary", "keywords", "applies_when", "entry_type", "author", "date", "confidence", "topics", "projects", "briefs", *body)
    missing = [key for key in needed if not data.get(key) or not str(data[key]).strip()]
    if missing:
        die("Entry refused: missing " + ", ".join(missing) + ".")
    if data["entry_type"] not in TYPES or data["confidence"] not in ("Verified", "Observed", "Unverified"):
        die("Entry refused: unknown entry_type or confidence.")
    lists = ("topics", "projects", "briefs", "related", "tools", "models")
    texts = [item for key, value in data.items() for item in (value if key in lists and isinstance(value, list) else [value])]
    wrong = [key for key in lists if key in data and not isinstance(data[key], list)]
    if wrong or not all(isinstance(item, str) for item in texts):
        die(f"Entry refused: {', '.join(lists)} are lists of strings, and every other value is a string.")
    if not re.fullmatch(AUTHOR, str(data["author"])) or not all(valid_date(data[key]) for key in ("date", "checked") if data.get(key)):
        die("Entry refused: author is one capitalised word, such as Claude, Codex, Copilot or Owner, and dates are YYYY-MM-DD.")
    if not all(len(item) <= 60 and re.fullmatch(NAME_OF_MODEL, item) for item in data.get("models") or []):
        die("Entry refused: models are names of models in letters, digits and . _ : / + -, at most 60 characters each.")
    if any(UNFIT.search(item) for item in [*as_list(data.get("domain")), *data["topics"], *data["projects"]]):
        die(f"Entry refused: a domain, topic or project name {UNFIT_TEXT}")
    if re.search(f"[{CONTROL}]", " ".join(data["title"].split())):
        die("Entry refused: the title holds a control character.")
    if any(SECRETS.search(item) for item in texts):
        die("Entry refused: it holds text that looks like a credential.", 3)
    briefs = data["briefs"]
    if not isinstance(briefs, list) or not all(BRIEF.match(brief) for brief in briefs):
        die("Entry refused: briefs must be a list of complete briefs, header line included.")
    title = " ".join(data["title"].split())
    with locked() as lock:
        notes = load_wiki()
        for label, names in (("Domain", as_list(data.get("domain"))), ("Topic", data["topics"]), ("Project", data["projects"])):
            for value in names:
                page = f"{label} — {value}"
                if page not in notes:
                    twin = next((name for name in notes if name.casefold() == page.casefold()), None)
                    if twin:
                        die(f"Entry refused: the page is named {twin!r}. Use that spelling.")
                    if not args.create_hubs:
                        die(f"Entry refused: no page {page!r}. Check the name, or repeat with --create-hubs.")
                    path = WIKI / f"{label.lower()}s" / f"{page}.md"
                    inside(path)
                    summary = f"Entries about {value}."
                    notes[page] = Note(path, f"---\ntype: {label.lower()}\ntitle: {json.dumps(page, ensure_ascii=False)}\nsummary: {json.dumps(summary, ensure_ascii=False)}\n---\n# {page}\n\n{summary}\n\n## Links\n\n## Diagram\n")
        related = []
        for key in as_list(data.get("related")):
            target = next((name for name in notes if short(name) == key and notes[name].kind == "entries"), None)
            if not target:
                die(f"Entry refused: related note {key} does not exist.")
            related.append(target)
        key = f"JRN-{highest(lock) + 1}"
        safe = re.sub(r"\s+", " ", re.sub(r"[\\/:#^\[\]|]", " - ", title)).strip(" .")
        while len(f"{key} {safe}.md".encode()) > 200:  # An editor adds a suffix to its temporary file, and a name holds 255 bytes.
            safe = safe[:-1].rstrip(" .")
        name = f"{key} {safe}"
        value = lambda item: json.dumps(item, ensure_ascii=False)
        plain = lambda item: item if re.fullmatch(r"[A-Za-z][\w .@/+()-]*[\w)]", item) else value(item)
        front = ["---", "type: entry", f"entry_id: {key}", f"title: {value(title)}", "status: Current",
                 *(f"{field}: {data[field]}" for field in ("confidence", "entry_type", "author", "date"))]
        front += [f"domain: {plain(data['domain'])}"] if data.get("domain") else []
        for field in ("topics", "projects", "tools", "models"):
            front += [f"{field}:", *(f"  - {plain(item)}" for item in data[field])] if data.get(field) else []
        front += [f"checked: {data['checked']}"] if data.get("checked") else []
        front += [f"{field}: {value(' '.join(data[field].split()))}" for field in ("summary", "keywords", "applies_when")]
        front += [f'raw: "[[{key}]]"', "---"]
        headings = ("What to do", "What happened", "Context", "Evidence", "History")
        text = "\n".join(front) + f"\n\n# {title}\n" + "".join(f"\n## {h}\n{data[k].strip()}\n" for h, k in zip(headings, body)) + "\n## Links\n\n## Diagram\n"
        notes[name] = Note(inside(WIKI / "entries" / f"{name}.md"), text)
        set_links(notes[name], [*((l, t, "") for l, t in expected_links(notes[name])), *(("Related", t, "") for t in related)])
        headers = "\n".join(f"  - {value(brief.splitlines()[0][3:])}" for brief in briefs)
        raw = f"---\ntype: raw\nentry_id: {key}\nauthor: {data['author']}\ndate: {data['date']}\nbriefs:\n{headers}\n---\n\n" + "\n\n".join(b.strip() for b in briefs) + "\n"
        index = load(WIKI / "index.md")
        before = {n: (WIKI / note.kind / f"{n}.md").exists() for n, note in notes.items()}
        changed, index, problems = sync(notes, index)
        # The entry comes before the hubs that point to it, and every path is checked before the first write.
        todo = sorted(changed | {n for n, exists in before.items() if not exists}, key=lambda n: (n != name, n))
        for path in (RAW / f"{key}.md", WIKI / "index.md", *(notes[item].path for item in todo)):
            inside(path)
        remember(lock, number(key))
        write(RAW / f"{key}.md", raw)
        try:
            write(notes[name].path, notes[name].text)
        except OSError:
            (RAW / f"{key}.md").unlink(missing_ok=True)
            raise
        for item in todo[1:]:
            write(notes[item].path, notes[item].text)
        write(WIKI / "index.md", index)
    print(f"Created {name}")


def home(note):
    """The guideline page that an entry names as the one that absorbed it."""
    return re.sub(r"^\[\[|\]\]$", "", note.props.get("consolidated_into") or "")


def citations(guide, retired=False):
    """The ids that the rules of a page cite."""
    return set(re.findall(r"\[\[(JRN-\d+)", "\n".join(body for _, title, body in rules(guide) if retired or "(Retired" not in title)))


def consolidate(args):
    """Mark entries as absorbed by a guideline whose rules already cite them. An absorbed entry moves when its rule did."""
    with locked():
        notes = load_wiki()
        guide = notes.get(args.into)
        if guide is None or guide.kind != "guidelines":
            die(f"No guideline page named {args.into!r}.")
        cited, chosen, stay, moved = citations(guide), [], [], set()
        for key in dict.fromkeys(key.upper() for key in args.ids):
            note = next((note for note in notes.values() if note.kind == "entries" and short(note.name) == key), None)
            if note is None or note.props.get("status") not in ("Current", "Consolidated"):
                die(f"Refused: {key} is not a Current or Consolidated entry.")
            if note.props.get("confidence") == "Unverified":
                die(f"Refused: {key} is Unverified, so no rule may rest on it.")
            if key not in cited:
                die(f"Refused: no active rule of {args.into} cites {key}.")
            old = notes.get(home(note)) if note.props["status"] == "Consolidated" else None
            if old and (old is guide or key in citations(old, retired=True)):
                stay.append(f"{key} stays in {old.name}, whose rules cite it.")
                continue
            if old:
                set_links(note, [link for link in note_links(note.text) if link[1] not in (old.name, guide.name)])
                set_links(old, [link for link in note_links(old.text) if link[1] != note.name])
                moved.add(old.name)
            chosen.append(note)
        for note in chosen:
            head, body = split_note(note.text)
            head = re.sub(r"^status:.*$", "status: Consolidated", head, count=1, flags=re.M)
            head = re.sub(r"^consolidated_into:.*\n", "", head, flags=re.M)
            note.refresh(head[:-4] + f"consolidated_into: {json.dumps(f'[[{args.into}]]', ensure_ascii=False)}\n---\n" + body)
        before = load(WIKI / "index.md")
        changed, index, _ = sync(notes, before)
        for name in sorted(changed | moved | {note.name for note in chosen}):
            write(notes[name].path, notes[name].text)
        if index != before:
            write(WIKI / "index.md", index)
    print("\n".join([*stay, f"Consolidated {len(chosen)} entries into {args.into}."]))


# ---------- check ----------

def check(args):
    with locked():  # A writer that is half done would look like an error.
        inspect(args)


def inspect(args):
    notes = load_wiki()
    index = load(WIKI / "index.md")
    found = []
    entries = [note for note in notes.values() if note.kind == "entries"]
    for note in entries:
        props, key = note.props, short(note.name)
        for field in REQUIRED:
            if not props.get(field):
                found.append(("missing-field", f"{key}: {field}"))
        if props.get("entry_id") != key:
            found.append(("wrong-id", f"{key}: entry_id is {props.get('entry_id')}"))
        if props.get("status") not in STATUSES:
            found.append(("bad-status", f"{key}: {props.get('status')}"))
        if props.get("status") == "Consolidated" and not props.get("consolidated_into"):
            found.append(("missing-field", f"{key}: consolidated_into"))
        if props.get("status") == "Consolidated" and home(note) in notes and key not in citations(notes[home(note)], retired=True):
            found.append(("moved-rule", f"{key}: no rule of {home(note)} cites it. Run consolidate with the page that does"))
        if not (RAW / f"{key}.md").is_file():
            found.append(("missing-raw", key))
        if not props.get("domain"):
            found.append(("no-domain", key))
        if "confirmed" in props and not re.fullmatch(r"[1-9]\d{0,3}", str(props["confirmed"])):
            found.append(("bad-confirmed", f"{key}: confirmed is a whole number from 1, or absent"))
    seen = {}
    for note in entries:
        seen.setdefault(short(note.name), []).append(note.name)
        body = "".join(text for heading, text in blocks(note.text) if heading not in ("", "History", "Links", "Diagram"))
        seen.setdefault(hashlib.sha256(" ".join(body.split()).encode("utf-8", "surrogateescape")).hexdigest(), []).append(note.name)
    found += [("duplicate", ", ".join(map(short, names))) for names in seen.values() if len(names) > 1]
    known = {short(note.name) for note in entries}
    found += [("orphan-raw", path.stem) for path in RAW.glob("*.md") if path.stem not in known]
    all_rules = [(rule, note.name) for note in notes.values() if note.kind == "guidelines" for rule, _, _ in rules(note)]
    for rule in {rule for rule, _ in all_rules if [r for r, _ in all_rules].count(rule) > 1}:
        found.append(("duplicate-rule", rule))
    for note in notes.values():
        if note.kind == "guidelines":
            for rule, title, body in rules(note):
                missing = [part for part in ("Do", "Why", "Check", "Source") if not re.search(rf"^- {part}s?:", body, re.M)]
                if missing and "(Retired" not in title:
                    found.append(("incomplete-rule", f"{rule}: {', '.join(missing)}"))
                cited = re.findall(r"\[\[(JRN-[^\]|#]+)", "\n".join(re.findall(r"^- Sources?:.*$", body, re.M)))
                for target in cited:
                    if target not in notes and target.split(" ", 1)[0] not in known:
                        # A rule must rest on entries that exist: a source that nobody can open may have been invented.
                        found.append(("missing-source", f"{rule} cites {cut(target, 80)}, which does not exist"))
    for path in [*VAULT.glob("wiki/**/*.md"), *VAULT.glob("raw/**/*.md"), *INBOX.glob("*.md")]:
        text = load(path)
        if SECRETS.search(text):
            found.append(("possible-secret", str(path.relative_to(VAULT))))
        if re.search(r"[\udc80-\udcff]", text):
            found.append(("not-utf-8", str(path.relative_to(VAULT))))
    changed, fixed, problems = sync(notes, index)
    found += problems
    found += [("links-out-of-date", short(name)) for name in sorted(changed)]
    if fixed != index:
        found.append(("index-out-of-date", "run links --write"))
    counts = {}
    for kind, message in found:
        counts.setdefault(kind, []).append(message)
    if args.json:
        print(hide(json.dumps(counts, ensure_ascii=False)))
    else:
        for kind, messages in counts.items():
            print(hide(f"{kind}: {len(messages)} ({'; '.join(cut(hide(m), 90) for m in messages[:args.show])})"))
        print(f"{len(entries)} entries, {len(all_rules)} rules: {'problems found' if set(counts) - {'no-domain'} else 'all checks passed'}.")
    raise SystemExit(1 if set(counts) - {"no-domain"} else 0)


# ---------- projects and purge ----------

def projects_command(args):
    """List project pages. --refresh follows repository renames by stable id and never deletes."""
    for note in sorted((n for n in load_wiki().values() if n.kind == "projects"), key=lambda n: n.name):
        repos, ids = as_list(note.props.get("repos")), as_list(note.props.get("repo_ids"))
        line = f"{note.name.replace('Project — ', '', 1)}: {note.props.get('state', 'active')}; {', '.join(repos) or 'no repository recorded'}"
        if args.refresh:
            for key in ids:
                if not re.fullmatch(r"\d+", str(key)):
                    continue
                try:
                    reply = subprocess.run(("gh", "api", f"repositories/{key}", "--jq", ".full_name"), capture_output=True, text=True, timeout=20)
                except (OSError, subprocess.TimeoutExpired):
                    reply = None
                current = reply.stdout.strip() if reply and reply.returncode == 0 else ""
                if not re.fullmatch(r"[\w.-]+/[\w.-]+", current):
                    line += f"; id {key} not reachable now (nothing is deleted)"
                elif current not in repos:
                    with locked():
                        head, body = split_note(load(note.path))
                        head = re.sub(r"^repos:.*\n(?:[ \t]+-.*\n)*", "", head, flags=re.M)
                        repos = [current, *repos]
                        write(note.path, head[:-4] + "repos:\n" + "".join(f"  - {repo}\n" for repo in repos) + "---\n" + body)
                    line += f"; now {current}, name added"
        print(hide(line))


def name_pattern(names, loose=False):
    """Match a name in any letter case, with any separator between its words. Loose also accepts longer words."""
    gap = r"[\s._\u2010-\u2015-]{0,2}"
    parts = [gap.join(map(re.escape, filter(None, re.split(r"[\s._\u2010-\u2015-]+", name)))) for name in names if name]
    core = "(?:" + "|".join(sorted(parts, key=len, reverse=True)) + ")"
    return re.compile(core if loose else r"(?<![\w-])" + core + r"(?![\w-])", re.I)


def without_evidence(text, gone):
    """Remove from Evidence the items of deleted entries, each with all its lines. Returns the text and what was removed."""
    evidence = sections(text).get("Evidence", "")
    items = re.split(r"(?m)^(?=\*\*JRN-\d+|- \[\[JRN-\d+)", evidence)
    owner = lambda item: re.match(r"(?:\*\*|- \[\[)(JRN-\d+)\b", item)
    removed = [item for item in items if owner(item) and owner(item)[1] in gone]
    if not removed:
        return text, []
    return replace_section(text, "Evidence", "".join(item for item in items if item not in removed).strip()), removed


def similar(texts, names, others):
    """Words that contain the name without being it, such as a plural or a longer name. A person decides."""
    loose, exact, found = name_pattern(names, loose=True), name_pattern(names), {}
    known = name_pattern(others) if others else None
    for path, text in texts.items():
        for match in loose.finditer(text):
            start, end = match.span()
            while start and re.match(r"[\w-]", text[start - 1]):
                start -= 1
            while end < len(text) and re.match(r"[\w-]", text[end]):
                end += 1
            word = text[start:end]
            if not exact.fullmatch(word) and not (known and known.search(word)):
                found.setdefault(word, set()).add(path.name)
    return [f"similar name {cut(word, 60)!r} in {len(files)} files, for example {cut(sorted(files)[0], 70)}" for word, files in sorted(found.items())]


def archives(named):
    """Names inside zip files, which no command edits."""
    found = []
    for path in VAULT.rglob("*.zip"):
        with contextlib.suppress(OSError, zipfile.BadZipFile), zipfile.ZipFile(path) as archive:
            count = sum(bool(named.search(item + archive.read(item).decode("utf-8", "replace"))) for item in archive.namelist())
            found += [f"{path.relative_to(VAULT)} names it in {count} members"] if count else []
    return found


FOLDERS = {"inbox", "raw", "wiki", "tools", "entries", "briefs", "guidelines", "domains", "topics", "projects"}


def everything():
    """Every file of the vault except archives, and its extra folders as empty texts. A file that another session moves meanwhile is skipped."""
    files = {}
    for path in VAULT.rglob("*"):
        if path.is_dir() and path.name not in FOLDERS:
            files[path] = ""
        elif path.suffix != ".zip" and path.is_file():
            with contextlib.suppress(FileNotFoundError):
                files[path] = load(path)
    return files


def traces(files, named, ids):
    """Yield (path, line number, line) for each mention. An id in SCHEMA.md or in the tools is an example, not a reference."""
    for path, text in files.items():
        if text is None or path.parent == VAULT / "tools" and path.name in ("journal.py", ".journal.lock"):
            continue
        if named.search(path.name):
            yield path, 0, "the file name"
        patterns = [named] if not ids or path.parent in (VAULT, VAULT / "tools") else [named, ids]
        lines = text.split("\n")
        for count in sorted({text.count("\n", 0, m.start()) for pattern in patterns for m in pattern.finditer(text)}):
            yield path, count + 1, lines[count]


def purge_plan(project, keep, drop):
    """Simulate the whole purge in memory. Returns the files to change or delete, and blockers."""
    notes = load_wiki()
    page = notes.get(f"Project — {project}")
    if page is None and any(belongs(m, project) for folder in (INBOX, ARCHIVE) for path in folder.glob("*.md") for m, _ in split_briefs(load(path))[1]):
        page = Note(WIKI / "projects" / f"Project — {project}.md", "")  # Only briefs, waiting or dropped by an import: no page was ever written.
    if project == ALL or page is None:
        die(f"No project page or brief named {project!r}.")
    names = [project, *as_list(page.props.get("aliases")), *(repo.split("/")[-1] for repo in as_list(page.props.get("repos")))]
    named = name_pattern(names)
    for path in VAULT.rglob("*"):
        if path.is_symlink():
            die(f"Refused: {path} is a link. A purge cannot vouch for what lies behind it: remove the link first.")
    old = everything()
    folder = lambda parent: [path for path in old if path.parent == parent and path.suffix == ".md"]
    state, blockers = dict(old), []
    mine = [n for n in notes.values() if n.kind == "entries" and project in as_list(n.props.get("projects"))]
    gone, kept = [], []
    for note in mine:
        key, others = short(note.name), [p for p in as_list(note.props["projects"]) if p != project]
        if not others or key in drop:
            gone.append(note)
        elif key in keep:
            kept.append(note)
        else:
            blockers.append(f"{key} also belongs to {', '.join(others)}: choose --keep or --drop")
    looks = [f"{key} is not a note of {project}, so --keep and --drop ignore it" for key in sorted((keep | drop) - {short(note.name) for note in mine})]
    gone_names = {note.name for note in gone} | {page.name}
    gone_ids = {short(note.name) for note in gone}

    for note in kept:
        note.refresh(re.sub(r"^  - " + re.escape(project) + r"\n", "", note.text, count=1, flags=re.M))
    for note in notes.values():
        if note.name in gone_names:
            continue
        links = note_links(note.text)
        left = [link for link in links if link[1] not in gone_names]
        if left != links:
            set_links(note, left)
        if note.kind == "guidelines":
            text = note.text
            for target in gone_names:
                link = r"\[\[" + re.escape(target) + r"\]\]"
                text = re.sub(r"^(- Sources?: .*?)(?:, " + link + "|" + link + r", )", r"\1", text, flags=re.M)
            text, removed_items = without_evidence(text, gone_ids)
            looks += [f"removes from the Evidence of {note.name}: {cut(item, 160)} ({len(item)} characters)" for item in removed_items]
            note.refresh(text)
        state[note.path] = note.text
    for note in gone:
        state[note.path] = None
        state[RAW / f"{short(note.name)}.md"] = None
    state[page.path] = None
    removed = []
    for path in folder(ARCHIVE):
        head, briefs = split_briefs(old[path])
        others = "".join(m[0] + body for m, body in briefs if not belongs(m, project))
        removed += [m[0][3:] for m, _ in briefs if belongs(m, project)]
        state[path] = head + others if others or not briefs else None
    emptied = {path.stem for path, text in state.items() if text is None and path.parent == ARCHIVE}
    dead = re.compile(r"\[\[(?:[^\]|#]*/)?(?:" + "|".join(map(re.escape, sorted(gone_names | emptied))) + r")(?:\.md)?(?:[#|][^\]]*)?\]\]")
    rows = lambda text: "".join(line + "\n" for line in text.split("\n") if not dead.search(line))[:-1]
    for name in ("index.md", "log.md"):
        state[WIKI / name] = rows(state[WIKI / name])
    ids = re.compile(r"\b(?:" + "|".join(sorted(gone_ids)) + r")\b") if gone_ids else None
    if ids:
        state[WIKI / "log.md"] = ids.sub("(deleted)", state[WIKI / "log.md"])
    for path in folder(INBOX):
        head, briefs = split_briefs(old[path])
        if path.name.startswith("importing-") and any(belongs(m, project) for m, _ in briefs):
            blockers.append(f"{path.name} holds briefs of the project and may be open in an import: wait for it to end")
        removed += [m[0][3:] for m, _ in briefs if belongs(m, project)]
        state[path] = head + "".join(m[0] + body for m, body in briefs if not belongs(m, project))
    blockers += [f"still named in {cut(path.relative_to(VAULT), 70)}:{line}: {cut(text, 110)}" for path, line, text in traces(state, named, ids)]
    blockers += [f"still links to a deleted note in {cut(path.relative_to(VAULT), 70)}: {cut(m[0], 110)}" for path, text in state.items() if text for m in dead.finditer(text)]
    changes = {inside(path): text for path, text in state.items() if text != old.get(path)}
    others = [re.sub(r"^Project — ", "", note.name) for note in notes.values() if note.kind == "projects" and note.name != page.name]
    others += [repo.split("/")[-1] for note in notes.values() if note.kind == "projects" and note.name != page.name for repo in as_list(note.props.get("repos"))]
    looks += similar({path: text for path, text in state.items() if text is not None}, names, others) + archives(named)
    digest = hashlib.sha256("\0".join(looks).encode("utf-8", "surrogateescape"))
    for path in sorted(changes):
        digest.update(f"{path}\0{old.get(path)}\0{changes[path]}\0".encode("utf-8", "surrogateescape"))
    return dict(changes=changes, gone=gone, looks=looks, names=names, others=others, kept=kept, page=page, briefs=removed, blockers=blockers, named=named,
                ids=ids, code=digest.hexdigest()[:12])


def drop_briefs(path, project):
    """Filter a live inbox without losing a brief that another session appends meanwhile. Returns the old file, still open."""
    private = INBOX / f"purging-{os.getpid()}-{path.name}"
    try:
        os.rename(inside(path), private)
    except FileNotFoundError:
        return None  # Another session moved it: the final check reports what its new place still names.
    handle = open(private, encoding="utf-8", errors="surrogateescape")
    head, briefs = split_briefs(handle.read())
    kept = "".join(m[0] + body for m, body in briefs if not belongs(m, project))
    write(private, head + kept)
    if kept or not path.exists():
        append(path, ("" if path.exists() else head) + kept)
    os.unlink(inside(private))
    drain(path, handle)
    return path, handle


def drain(path, handle):
    """A shell that had opened the inbox before the rename writes to the old file: bring that text back."""
    late = handle.read()
    if late:
        append(path, late)


def restore_briefs():
    """Return the briefs of an interrupted purge to the inbox, once each. Call it with the lock held."""
    for private in sorted(INBOX.glob("purging-*.md")):
        target = INBOX / private.name.split("-", 2)[2]
        exists = target.exists()
        there = collections.Counter((m[0] + body).strip() for m, body in split_briefs(load(target))[1]) if exists else collections.Counter()
        head, briefs = split_briefs(load(private))
        missing = ""
        for m, body in briefs:
            if there[(m[0] + body).strip()] > 0:
                there[(m[0] + body).strip()] -= 1
            else:
                missing += m[0] + body
        if missing or not exists:
            append(target, ("" if exists else head) + missing)
        os.unlink(inside(private))


def purge(args):
    keep, drop = ({key.strip().upper() for key in value.split(",") if key.strip()} for value in (args.keep, args.drop))
    with locked() as lock:
        plan = purge_plan(args.project, keep, drop)
        deleted = [path for path, text in plan["changes"].items() if text is None]
        if not args.confirm:
            print(f"Dry run for {args.project}. Nothing was changed.")
            print(f"Delete {len(deleted)} files: {len(plan['gone'])} entries, their raw notes, the project page and archived imports that held nothing else.")
            for note in plan["gone"]:
                print(f"  - {cut(note.name, 120)}")
            print(f"Keep without the project name: {', '.join(short(n.name) for n in plan['kept']) or 'none'}")
            print(f"Remove {len(plan['briefs'])} waiting or archived briefs.")
            print(f"Edit {len(plan['changes']) - len(deleted)} other files (links, diagrams, index, log, inbox).")
            for look in plan["looks"]:
                print(hide(f"LOOK: {look}"))
            for blocker in plan["blockers"]:
                print(hide(f"BLOCKED: {blocker}"))
            print("Resolve the blocked lines first." if plan["blockers"] else f"Owner confirmation code: {plan['code']}")
            raise SystemExit(1 if plan["blockers"] else 0)
        if plan["blockers"]:
            die(f"Refused: {len(plan['blockers'])} blocked lines. Run the dry run again.")
        if args.confirm != plan["code"]:
            die("Refused: the notes changed since the dry run, or the code is wrong. Run the dry run again.")
        highest(lock)  # Remembered before the deletes, so that no number is given twice.
        restore_briefs()
        open_files = []
        for path in sorted(INBOX.glob("*.md")):
            briefs = []
            with contextlib.suppress(FileNotFoundError):
                briefs = split_briefs(load(path))[1]
            if any(belongs(m, args.project) for m, _ in briefs):
                open_files.append(drop_briefs(path, args.project))
        for path, text in plan["changes"].items():
            if text is not None and path.parent != INBOX:
                write(path, text)
        # Raw notes first and the project page last, so that an interrupted purge can be run again.
        for path in sorted(deleted, key=lambda p: (p == plan["page"].path, p.parent != RAW)):
            path.unlink(missing_ok=True)
        for path, handle in filter(None, open_files):
            drain(path, handle)
            handle.close()
        files = everything()
        left = sorted({str(path.relative_to(VAULT)) for path, _, _ in traces(files, plan["named"], plan["ids"])})
        looks = similar(files, plan["names"], plan["others"]) + archives(plan["named"])
    print(f"Purged {args.project}: {len(deleted)} files deleted, {len(plan['briefs'])} briefs removed.")
    print("Verified: no file in the vault names it, in any letter case or with other separators." if not left else "STILL NAMED IN: " + "; ".join(left))
    for look in looks:
        print(hide(f"LOOK: {look}"))
    print("Outside this tool: backups, Obsidian Sync and File recovery, and agent session histories.")
    raise SystemExit(1 if left else 0)


def context(args):
    """A short briefing for the start of a session: the Approved rules with the most evidence, then the newest verified notes of this project.
    Draft rules stay out: what reaches every session unasked is only what the owner approved. `find` still shows them."""
    notes = load_wiki()
    project, _ = current_project(notes, args.project)
    by_id = {short(note.name): note for note in notes.values() if note.kind == "entries"}
    ranked = []
    for note in notes.values():
        if note.kind == "guidelines" and note.props.get("status") == "Approved":
            for rule, title, body in rules(note):
                if "(Retired" in title:
                    continue
                lines = dict(re.findall(r"^- ([A-Z][a-z ]+): (.*)$", body, re.M))
                proof = len({key for key in re.findall(r"\[\[(JRN-\d+)", body) if key in by_id})
                ranked.append((-proof, rule, f"{rule} {cut(title, 80)}: {cut(lines.get('Do', ''), 170)}"))
    ranked.sort()
    recent = sorted((note.props for note in by_id.values()
                     if note.props.get("status") == "Current" and note.props.get("confidence") == "Verified"
                     and project.casefold() in {p.casefold() for p in as_list(note.props.get("projects"))}),
                    key=lambda p: str(p.get("checked") or p.get("date", "")), reverse=True)
    lines = [row[2] for row in ranked[:args.rules]]
    lines += [f"{p.get('entry_id', '')} {cut(p.get('title', ''), 80)}: {cut(p.get('summary', ''), 150)}" for p in recent[:3]]
    count, oldest, due = inbox_state()
    if not lines and not due:
        return
    out = [f"Development journal, project {project}: rules the owner approved, then recent verified notes. Look up the rest before a non-trivial task: "
           f"python3 {Path(__file__).resolve()} find WORDS"]
    for line in lines:
        if len("\n".join(out)) + len(line) > args.chars:
            break
        out.append("- " + line)
    if due:
        out.append(f"Import due: {count} briefs, oldest {oldest:.0f} h. Run: journal.py claim")
    out.append("Before you end a session that taught something, follow \"Close a session\" in the journal skill.")
    text = hide("\n".join(out))
    print(text)
    record_usage("context", len(lines), len(text))


NUDGE = ("Before you stop: if this session found something a later session would need (the cause of a failure, a command that works, "
         "a decision, a dead end), follow \"Close a session\" in the journal skill: propose at most three briefs and wait for the owner's yes. "
         "If it found nothing, stop without comment.")


def nudge(event):
    """Ask once per session for a retro, only after a long session that recorded no brief. Needs a readable transcript."""
    if event.get("stop_hook_active") or event.get("stopHookActive"):
        return None
    session = str(event.get("session_id") or event.get("sessionId") or "")
    transcript = Path(str(event.get("transcript_path") or event.get("transcriptPath") or ""))
    if not session or not transcript.is_file():
        return None
    marker = Path(tempfile.gettempdir()) / f"journal-retro-{hashlib.sha256(session.encode()).hexdigest()[:16]}"
    if marker.exists():
        return None
    with open(transcript, encoding="utf-8", errors="replace") as stream:
        lines = stream.readlines()
    if len(lines) < setting("JOURNAL_RETRO_LINES", NUDGE_LINES) or any("briefs waiting, oldest" in line or "Nothing worth recording" in line for line in lines):
        return None
    marker.touch()
    return {"decision": "block", "reason": NUDGE}


def strings(value):
    """Every string inside a JSON value."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def ground(event):
    """After `journal.py add`, look for the items that the brief's Evidence quotes in the rest of the session transcript.
    A quoted command or output that the session never showed is a sign of a hallucination. No model is involved: it is a text search.
    Writes a Grounding line into the brief and returns a note for the agent when something was not found."""
    command = next((text for text in strings(event) if re.search(r"\badd\b", text) and "What happened:" in text and "Evidence:" in text), "")
    transcript = Path(str(event.get("transcript_path") or event.get("transcriptPath") or ""))
    if not command or not transcript.is_file():
        return None
    evidence = re.split(r"(?m)^[A-Z_]+\s*$", command.split("Evidence:", 1)[1], maxsplit=1)[0]
    evidence = re.split(r"(?m)^(?:Applied|Suggested type|Date|Model):", evidence, maxsplit=1)[0]
    items = list(dict.fromkeys(a or b for a, b in re.findall(r"`([^`\n]{6,200})`|\"([^\"\n]{6,200})\"", evidence)))
    with open(transcript, encoding="utf-8", errors="replace") as stream:
        seen = "\n".join(line for line in stream if "Evidence:" not in line and "What to do next time" not in line)
    missing = [item for item in items if item not in seen and json.dumps(item)[1:-1] not in seen]
    line = (f"Grounding: {len(items) - len(missing)} of {len(items)} quoted items found in the session" if items
            else "Grounding: nothing quoted to check")
    first = next((text.strip() for text in evidence.splitlines() if text.strip()), "")
    with locked():
        text = load(INBOX / "inbox.md")
        _, briefs = split_briefs(text)
        target = next((pair for pair in reversed(briefs) if first and first in pair[1] and "\nGrounding:" not in pair[1]), None)
        if not target:
            return None
        match, body = target
        kept = body.rstrip("\n")
        write(INBOX / "inbox.md", text[:match.end()] + kept + f"\n{line}" + (body[len(kept):] or "\n") + text[match.end() + len(body):])
    if not missing:
        return None
    return ("The brief you just recorded quotes items that this session never showed: " + "; ".join(cut(item, 80) for item in missing[:5]) +
            ". If you did not see them, say so to the owner and record a corrected brief that marks them \"Unverified:\".")


def hook(args):
    """Entry point for client hooks. It never fails and never blocks a session on an error. JOURNAL_HOOK=off turns it off."""
    if os.environ.get("JOURNAL_HOOK", "on").strip().casefold() in ("off", "0", "no", "false"):
        return
    try:
        if args.event == "post-tool":
            raw = sys.stdin.read()
            if "Evidence:" not in raw or "What happened:" not in raw:
                return
            event = json.loads(raw)
            note = ground(event) if isinstance(event, dict) else None
            if note and args.client == "claude":
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}))
            return
        if args.event == "stop":
            event = json.loads(sys.stdin.read() or "{}")
            answer = nudge(event) if isinstance(event, dict) else None
            if answer:
                print(json.dumps(answer))
            return
        if args.client != "copilot":
            context(argparse.Namespace(project="", rules=args.rules, chars=args.chars))
            return
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            context(argparse.Namespace(project="", rules=args.rules, chars=args.chars))
        if buffer.getvalue().strip():
            print(json.dumps({"additionalContext": buffer.getvalue().strip()}))
    except Exception:  # a hook must not break the session that runs it
        return


def stats(args):
    notes = load_wiki()
    count = {}
    for note in notes.values():
        key = f"{note.kind} {note.props.get('status', '')}".strip()
        count[key] = count.get(key, 0) + 1
    print("; ".join(f"{key}: {value}" for key, value in sorted(count.items())))
    waiting, oldest, _ = inbox_state()
    print(f"briefs waiting: {waiting}, oldest {oldest:.0f} h")
    ready = {}
    for note in notes.values():
        if note.kind == "entries" and note.props.get("status") == "Current" and ALL in as_list(note.props.get("projects")):
            domain = note.props.get("domain") or "no domain"
            ready[domain] = ready.get(domain, 0) + 1
    due = [f"{domain} ({total})" for domain, total in sorted(ready.items()) if total >= CONSOLIDATE_COUNT and domain != "no domain"]
    print("CONSOLIDATE: " + (", ".join(due) or "none"))
    shared = [f"{short(note.name)} ({', '.join(as_list(note.props.get('projects')))})" for note in sorted(notes.values(), key=lambda n: number(n.name))
              if note.kind == "entries" and note.props.get("status") == "Current"
              and ALL not in as_list(note.props.get("projects")) and len(as_list(note.props.get("projects"))) >= 2]
    print("PROMOTE: " + (", ".join(shared) or "none"))
    rows = []
    with contextlib.suppress(OSError):
        rows = [line.split("\t") for line in load(USAGE).splitlines() if line.count("\t") == 3]
    for command in ("find", "read"):
        sample = [(int(r[2]), int(r[3])) for r in rows if r[1] == command]
        if sample:
            empty = sum(not results for results, _ in sample)
            print(f"{command}: {len(sample)} calls since {rows[0][0]}, {empty} without results, about {sum(c for _, c in sample) // len(sample) // 4} tokens each (4 characters per token)")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="journal.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", action="version", version=f"journal.py {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name, run, text):
        sub = commands.add_parser(name, help=text, description=text)
        sub.set_defaults(run=run)
        return sub

    sub = command("find", find, "rank rules and notes for a task; English technical words work best")
    sub.add_argument("terms", nargs="+")
    sub.add_argument("--project", default="", help="default: the Git repository of the current folder")
    sub.add_argument("--all-projects", action="store_true")
    sub.add_argument("--all-status", action="store_true", help="include Consolidated and Superseded entries")
    sub.add_argument("--kind", choices=("all", "rules", "entries"), default="all")
    sub.add_argument("--domain", default="")
    sub.add_argument("--limit", type=int, choices=range(1, 31), default=5, metavar="1-30")
    sub.add_argument("--chars", type=int, default=3600)
    sub.add_argument("--json", action="store_true")
    sub = command("read", read, "open a rule (TST-12), an entry (JRN-34) or a page by name")
    sub.add_argument("ids", nargs="+")
    sub.add_argument("--section", action="append")
    sub.add_argument("--chars", type=int, default=3600)
    sub = command("add", add, "append one brief from stdin: What happened, What to do next time, Evidence")
    sub.add_argument("--author", type=author, metavar="NAME", required=True, help="Claude, Codex, Copilot, another product in one capitalised word, or Owner")
    sub.add_argument("--project", required=True)
    sub.add_argument("--type", choices=TYPES, default="Lesson")
    sub.add_argument("--date", default="")
    sub.add_argument("--model", default="", help="optional: the model you run on, as your client names it; leave it out when you do not know it")
    sub = command("claim", claim, "claim due briefs and interrupted imports")
    sub.add_argument("--force", action="store_true", help="claim even below the threshold")
    sub = command("archive", archive, "move a claimed file to raw/briefs when its import is complete")
    sub.add_argument("file")
    sub = command("new", new, "create an entry from JSON on stdin, with links, hubs and index")
    sub.add_argument("--create-hubs", action="store_true")
    sub = command("links", links_command, "show, or with --write repair, links, diagrams and index")
    sub.add_argument("--write", action="store_true")
    sub.add_argument("--show", type=int, default=10)
    sub = command("consolidate", consolidate, "mark entries as absorbed by a guideline that cites them")
    sub.add_argument("ids", nargs="+")
    sub.add_argument("--into", required=True, help="guideline file name without .md")
    sub = command("check", check, "validate the vault; exit code 1 when something is wrong")
    sub.add_argument("--show", type=int, default=5)
    sub.add_argument("--json", action="store_true")
    sub = command("projects", projects_command, "list projects; --refresh follows renames by repository id")
    sub.add_argument("--refresh", action="store_true")
    sub = command("purge", purge, "remove a deleted project; a dry run unless --confirm CODE is given")
    sub.add_argument("--project", required=True)
    sub.add_argument("--keep", default="", help="shared notes to keep without the project name")
    sub.add_argument("--drop", default="", help="shared notes to delete")
    sub.add_argument("--confirm", default="", help="code of the dry run the owner approved")
    sub = command("context", context, "print a short briefing of the best rules and recent notes for this project")
    sub.add_argument("--project", default="")
    sub.add_argument("--rules", type=int, default=8)
    sub.add_argument("--chars", type=int, default=1800)
    sub = command("hook", hook, "for client hooks: a briefing at session start, a grounding check after add, one retro request at stop; silent on any problem; JOURNAL_HOOK=off disables them")
    sub.add_argument("event", choices=("session-start", "post-tool", "stop"))
    sub.add_argument("--client", choices=("claude", "codex", "copilot"), default="claude", help="copilot reads JSON; the others plain text")
    sub.add_argument("--rules", type=int, default=8)
    sub.add_argument("--chars", type=int, default=1800)
    command("stats", stats, "counts of notes and of tool use")
    args = parser.parse_args()
    if not WIKI.is_dir() and args.command == "hook":
        return
    if not WIKI.is_dir():
        die(f"No journal at {VAULT}. Create it with SETUP.md, or name it in JOURNAL_VAULT.")
    try:
        args.run(args)
    except BrokenPipeError:
        raise
    except OSError as error:
        die(f"Stopped: {error.strerror or error}: {error.filename or 'no file named'}. This command did not finish. Tell the owner.")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
