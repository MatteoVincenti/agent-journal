#!/usr/bin/env python3
"""Development journal: search, read, record, maintain and purge notes.

Standard library only. Full-text ranking runs in memory. The prompt hook can
reuse a private snapshot of eligible fields. Markdown stays the source of truth.
Notes are data: nothing read from them is ever executed.
"""

import argparse
import array
import bisect
import collections
import contextlib
import datetime as dt
import errno
import fcntl
import functools
import hashlib
import itertools
import json
import math
import os
import re
import signal
import stat
import subprocess
import sys
import time
import unicodedata
import zlib
from pathlib import Path

# The hook starts a new process for each question. Import a module that few commands need inside the function that uses it.

VERSION = "1.17.1"  # The release that this file belongs to: each journal keeps its own copy.
VAULT = Path(os.environ.get("JOURNAL_VAULT") or Path(__file__).resolve().parents[1]).resolve()
WIKI, RAW, INBOX = VAULT / "wiki", VAULT / "raw" / "entries", VAULT / "inbox"
ARCHIVE = VAULT / "raw" / "briefs"
DECISIONS = VAULT / "raw" / "decisions"
WORK = VAULT / "work"  # Only open work. Searches, imports and rules never read it.
WORK_ARCHIVE = VAULT / "raw" / "work"
WORK_NUMBER = WORK / ".number"
USAGE = VAULT / "tools" / "usage.tsv"
NOTE_USE = VAULT / "tools" / "note-use.tsv"
NOTE_USE_OFF = VAULT / "tools" / "note-use.off"  # The owner's choice, kept apart so that the log can be deleted at any time.
NOTE_ACTIONS = ("suggested", "opened")
PROMPT_CACHE = VAULT / "tools" / ".prompt-cache"
PROMPT_HEADER = b"agent-journal prompt snapshot 1\n"
PROMPT_WEIGHTS = VAULT / "tools" / ".prompt-weights"
WEIGHTS_HEADER = b"agent-journal prompt weights 2\n"
QUOTE_SKIPS = VAULT / "tools" / "quote-skips.tsv"
SYNONYMS = VAULT / "synonyms.md"  # optional: "- package manager: npm, pnpm, yarn", one group per line
FORMS = "  Forms: "
CANDIDATES = INBOX / "synonym-candidates.md"
MAX_CANDIDATES = 32
MAX_PHRASE_WORDS = 6
MAX_ENTRY_PAIRS = 16
OPERATION = re.compile(r"^Operation (JRN-\d+):[ \t]*(.*)$")
CUE = re.compile(r"^Cue ([A-Z]+-\d+) ([0-9a-f]{16}) ([a-z]{2,3}): (.+)$")
EXAMPLES = re.compile(r"^Examples ([A-Z]+-\d+) ([0-9a-f]{16}) ([a-z]{2,3}): (\{.+\})$")
EVERYDAY = re.compile(r"^Everyday ([a-z]{2,3}): (\[.+\])$")
EVERYDAY_MESSAGES = 48  # A fixed number keeps the scores of different vaults on the same scale.
ORDINARY_WORD = 3  # A word in this many everyday messages, such as "how", says nothing about a subject.
EXAMPLE_LIMITS = {"asks": (8, 16), "others": (6, 16), "effect": (4, 32), "names": (0, 8)}
EXAMPLE_BUCKETS = 1 << 15
SCOPED_SCORE = 0.3  # The question names a tool of the advice.
OPEN_SCORE = 0.5  # Advice without a tool competes with every subject.
TRAINING_SECONDS = 0.8  # Only for examples edited by hand. Saving them prepares their models.
MAX_BATCH = 20
PROMPT_SECONDS = 2.0  # Reserve part of the client's three seconds for startup and delivery.
MAX_OPERATION_TERMS = 32
COMMON_RATIO = 10  # Require more than ubiquitous terms when the question has a much rarer subject.
LANGUAGE_CODE = re.compile(r"[A-Za-z]{2,3}")
ALL = "All projects"
CORRECTION_DAYS = 30  # How long the hook can suggest what the owner said before someone verifies it.
NUDGE_LINES = 40  # Transcript lines, or messages in OpenCode. JOURNAL_RETRO_LINES changes it.
THRESHOLDS = VAULT / "tools" / "thresholds.json"
LIMITS = {
    "briefs": ("JOURNAL_IMPORT_BRIEFS", 40),
    "hours": ("JOURNAL_IMPORT_HOURS", 72),
    "entries_per_domain": ("JOURNAL_CONSOLIDATE_ENTRIES", 20),
}
UPDATE = VAULT / "tools" / "update.json"
RELEASES = "https://github.com/MatteoVincenti/agent-journal/releases"
RELEASE = re.compile(r"([0-9]{1,6})\.([0-9]{1,6})\.([0-9]{1,6})")
REQUEST_SECONDS = 2.0
RETRY_HOURS = 1  # A client whose sandbox blocks the network must not use up the attempt of the others.
MOMENT = "%Y-%m-%dT%H:%MZ"


def setting(name, default):
    """A whole number from 1 in the environment variable `name`, or the default."""
    try:
        return max(1, int(os.environ.get(name, default)))
    except ValueError:
        return default


STALE_IMPORT_HOURS = 1
WORK_PARTS = {"Goal": 600, "Plan": 2500, "Next step": 500, "Owner decided": 500, "Agent decided": 500, "Result": 1000}  # Characters
STALE_WORK_DAYS = 14
NOTICE_CHARS = 239  # Two notices and the line break between them fill what a hook may add to a prompt.
MAX_FOLLOWED = 256
SHOWN_DECISIONS = 5  # The latest ones say where the work stands. The others stay in the file.
# A header that does not follow the format still starts a brief: its groups are None and nothing is lost with its neighbour.
AUTHOR = r"(?!All\b)[A-Z][A-Za-z0-9-]{0,29}"  # One capitalised word: the product that wrote the brief, or Owner.
NAME_OF_MODEL = r"[A-Za-z0-9][A-Za-z0-9._:/+-]*(?: [A-Za-z0-9._:/+-]+){0,5}"  # The model as the client names it, optional.
BRIEF = re.compile(r"^## Brief\b(?: (\S+) (" + AUTHOR + r") (?!Code )(\S.*?)[ \t]*$|.*$)", re.M)
TYPES = ("Lesson", "Reusable solution", "Research", "Experiment", "Decision", "Milestone")
REQUIRED = ("entry_id", "title", "status", "confidence", "entry_type", "author", "date",
            "topics", "projects", "summary", "keywords", "applies_when", "raw")
STATUSES = ("Current", "Superseded", "Consolidated")
CONFIDENCES = ("Verified", "Observed", "Unverified")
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
    for match in pattern.finditer(body):
        last = match
    if last is None:
        return head + body.rstrip("\n") + "\n\n## " + heading + "\n" + content + "\n"
    tail = body[last.end():]
    return head + body[:last.start()] + last[1] + content + "\n" + ("\n" if tail else "") + tail


class Note:
    def __init__(self, path, text):
        self.path, self.text, self.name = path, text, path.stem
        self.kind = path.parent.name
        self.refresh(text)

    def refresh(self, text):
        self.text, self.props = text, properties(text)
        self.versions = None
        self.bad_approvals = False


def load_wiki(folders=("entries", "guidelines", "domains", "topics", "projects"), skipped=None):
    """Load the notes. With a list in `skipped`, go on without the unreadable ones and name them there.

    Commands that write leave it out. They must not reuse the ID of a note they cannot see.
    """
    notes = {}
    for folder in folders:
        for path in sorted((WIKI / folder).glob("[!.]*.md")):  # Editors and sync clients keep hidden files beside the notes.
            try:
                notes[path.stem] = Note(path, load(path))
            except OSError as error:
                if skipped is None:
                    raise
                skipped.append(f"{path.relative_to(VAULT).as_posix()}: {error.strerror}")
    return notes


def load_readable_wiki():
    """Load the notes for a command that only shows them. Say on standard error which ones are missing."""
    skipped = []
    notes = load_wiki(skipped=skipped)
    if skipped:
        print(hide(f"Skipped {len(skipped)} unreadable note{'s' if len(skipped) > 1 else ''}: {'; '.join(skipped[:3])}. "
                   "Tell the owner and run check."), file=sys.stderr)
    return notes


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
def locked(*, read_only=False, blocking=True):
    """One writer or multiple readers. A review of a journal without a lock file never creates one."""
    path = inside(VAULT / "tools" / ".journal.lock")
    if read_only and not path.exists():
        yield None
        return
    with (path.open("rb") if read_only else open(os.open(path, os.O_RDWR | os.O_CREAT, 0o644), "r+")) as handle:
        mode = fcntl.LOCK_SH if read_only else fcntl.LOCK_EX
        fcntl.flock(handle, mode if blocking else mode | fcntl.LOCK_NB)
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


def complete_copy(path, data, mode, *, durable=True):
    """Write a file beside the one that it will replace, so that no reader ever sees a part of it."""
    import tempfile

    handle, temporary = tempfile.mkstemp(prefix=".tmp-", dir=inside(path).parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            if durable:
                stream.flush()
                os.fsync(stream.fileno())
        os.chmod(temporary, mode)
    except BaseException:
        remove_copies([temporary])
        raise
    return temporary


def remove_copies(copies):
    for temporary in copies:
        with contextlib.suppress(OSError):
            os.unlink(temporary)


def replace_file(path, data, mode, *, durable=True):
    """Put a complete file in place of another. A reader sees the old bytes or the new ones, never a part."""
    temporary = complete_copy(path, data, mode, durable=durable)
    try:
        os.replace(temporary, path)
    except BaseException:
        remove_copies([temporary])
        raise


def encoded(path, text):
    """The bytes and the mode for replace_file. A new note can be read by everyone, an old one keeps its mode."""
    return text.encode("utf-8", "surrogateescape"), path.stat().st_mode & 0o777 if path.exists() else 0o644


def write(path, text):
    replace_file(path, *encoded(path, text))


def write_together(texts):
    """Write the files of one change, in this order. An error leaves all of them as they were.

    Every copy is complete before the first file changes, so a full disk or a closed folder stops the command early.
    Only a crash in the short time between two replacements can leave a part of the change.
    """
    copies, old = {}, {}
    try:
        for path, text in texts.items():
            copies[path] = complete_copy(path, *encoded(path, text))
        for path in texts:
            old[path] = (path.read_bytes(), path.stat().st_mode & 0o777) if path.exists() else None
            os.replace(copies[path], path)
    except BaseException:
        remove_copies(copies.values())  # First, because they can hold the space that the old files need.
        for path, saved in old.items():
            with contextlib.suppress(OSError):
                if saved:
                    replace_file(path, *saved)
                else:
                    path.unlink()
        raise


def append(path, text):
    """Add text on a line of its own, also after a last line without a line break: a brief starts with its header."""
    with open(inside(path), "ab+") as stream:
        if stream.seek(0, os.SEEK_END):
            stream.seek(-1, os.SEEK_END)
            text = text if stream.read(1) == b"\n" else "\n" + text
        stream.write(text.encode("utf-8", "surrogateescape"))


def record_usage(command, results, characters, started):
    """Only anonymous local counts. Durations exclude interpreter startup."""
    if USAGE.is_symlink():
        return
    elapsed = round(1000 * (time.perf_counter() - started))
    with contextlib.suppress(OSError):
        with open(USAGE, "a", encoding="utf-8") as stream:
            stream.write(f"{dt.date.today()}\t{command}\t{results}\t{characters}\t{elapsed}\n")


def record_note_use(action, ids):
    """Count which notes reach an agent. Never the question, the project or the session."""
    if not ids or NOTE_USE_OFF.exists():
        return
    rows = "".join(f"{dt.date.today()}\t{action}\t{key}\n" for key in ids)
    with contextlib.suppress(OSError):
        fd = os.open(NOTE_USE, os.O_CREAT | os.O_APPEND | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        with os.fdopen(fd, "ab") as stream:
            os.fchmod(fd, 0o600)  # A copied or synchronised vault can lose the mode.
            if private_file(fd):
                stream.write(rows.encode())


def note_use_rows():
    """Yield (date, action, ID) and skip what this tool did not write."""
    if NOTE_USE.is_symlink():
        return
    with contextlib.suppress(FileNotFoundError), open(NOTE_USE, encoding="utf-8", errors="replace") as stream:
        for line in stream:
            fields = tuple(line.rstrip("\n").split("\t"))
            if len(fields) == 3 and valid_date(fields[0]) and fields[1] in NOTE_ACTIONS and re.fullmatch(r"[A-Z]+-\d+", fields[2]):
                yield fields


def forget_note_use(gone):
    """Drop the rows of deleted entries, also those left by an earlier purge that was interrupted."""
    kept = {short(path.stem) for path in (WIKI / "entries").glob("JRN-*.md")} - gone
    rows = list(note_use_rows())
    left = [row for row in rows if not row[2].startswith("JRN-") or row[2] in kept]
    if left != rows:
        write(NOTE_USE, "".join("\t".join(row) + "\n" for row in left))


def emit(text, limit=None):
    """Redact before clipping. Leave machine-readable output whole."""
    text = hide(text) + "\n"
    if limit is not None and len(text) > limit:
        suffix = "\n[Cut. Narrow the query or raise --chars.]\n"
        text = (text[:limit - len(suffix)].rstrip() + suffix if limit > len(suffix)
                else text[:max(0, limit - 1)] + ("\n" if limit > 0 else ""))
    sys.stdout.write(text)
    return len(text)


# ---------- projects ----------

def current_project(notes, given="", *, prompt=False, strict=False):
    """Match --project, the Git remote or the folder name to a project page. Returns the name and whether it was matched."""
    pages = [note for note in notes.values() if note.kind == "projects"]

    def title(note):
        return note.name.replace("Project — ", "", 1)

    def known(note):
        names = [title(note), *as_list(note.props.get("aliases")), *as_list(note.props.get("repos"))]
        return {value.casefold() for value in names}

    def resolve(value):
        matches = (page for page in pages if value.casefold() in known(page))
        first = next(matches, None)
        if (strict or prompt) and next(matches, None) is not None:
            if prompt:
                return ALL
            die("Ambiguous project name. Use a unique project name or correct the project aliases.")
        return title(first) if first else None

    if given:
        return resolve(given) or given, True
    try:
        here = Path.cwd()
    except FileNotFoundError:
        return ALL, False  # The folder was deleted while the session was open.

    # Share the original two half-second windows across both lookups and one retry.
    deadline = time.monotonic() + 1.0 if prompt else None
    retried = False

    def git(*command):
        nonlocal retried
        while True:
            timeout = 5
            if prompt:
                timeout = min(0.5, deadline - time.monotonic())
                if timeout <= 0:
                    raise PromptDeadline
            try:
                result = subprocess.run(("git", *command), capture_output=True, text=True, timeout=timeout)
                # Process startup can take time outside subprocess.run's timeout.
                if prompt and time.monotonic() >= deadline:
                    raise PromptDeadline
                return result.stdout.strip()
            except subprocess.TimeoutExpired as exc:
                if not prompt:
                    raise
                if retried:
                    # Shared advice can displace a better local match if Git was just slow.
                    raise PromptDeadline from exc
                retried = True

    try:
        remote = git("remote", "get-url", "origin")
        match = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", remote)
        if match:
            remote_name = match[1]
            matches = [p for p in pages if remote_name.casefold() in known(p)]
            if len(matches) == 1:
                return title(matches[0]), True
        top = git("rev-parse", "--show-toplevel")
    except (OSError, subprocess.TimeoutExpired):
        if prompt:
            return ALL, False  # Git is unavailable. Never guess a private project.
        match, top = None, ""
    folders = [Path(top).name] if top else [folder.name for folder in (here, *here.parents)]
    if match:
        repo = remote_name.split("/")[-1]
        # A recorded remote takes precedence over a same-named folder in a different organization.
        candidates = [p for p in pages if any(s.casefold() in known(p) for s in [repo, *folders])]
        if matches or any(p.props.get("repos") for p in candidates) or len(candidates) > 1:
            return remote_name, False
        return (title(candidates[0]), True) if candidates else (repo, False)
    for value in folders:
        name = resolve(value)
        if name:
            return name, True
    return folders[0], False


# ---------- search ----------

def folded(text):
    return unicodedata.normalize("NFC", text.casefold())


def word_character(c):
    return c.isalnum() or c == "_" or unicodedata.category(c).startswith("M")


def unpunctuated(word):
    left, right = 0, len(word)
    while left < right and not word[left].isalnum() and word[left] != "_":
        left += 1
    while right > left and not word_character(word[right - 1]):
        right -= 1
    return word[left:right]


def separate_tools(text):
    """Separate Latin tool names from adjoining text without splitting ordinary Latin words."""
    # Digits and combining marks stay with the preceding letters, including in error codes.
    result = []
    latin = None
    for c in text:
        if c.isalpha():
            current = unicodedata.name(c, "").startswith("LATIN ")
            if latin is not None and latin != current:
                result.append(" ")
            latin = current
        elif not word_character(c):
            latin = None
        result.append(c)
    return "".join(result)


CONTINUOUS_SCRIPTS = ("CJK UNIFIED", "CJK COMPATIBILITY", "HIRAGANA", "KATAKANA", "HANGUL",
                      "THAI", "LAO", "KHMER", "MYANMAR")


def separate_scripts(text, known):
    """Recognize reviewed terms in continuous text before splitting the surrounding runs."""
    if text.isascii():
        return text
    if known and any(unicodedata.name(c, "").startswith(CONTINUOUS_SCRIPTS) for c in text):
        aliases = {word for word in known if len(word) >= 2 and unicodedata.name(word[0], "").startswith(CONTINUOUS_SCRIPTS)}
        if aliases:
            pattern = "|".join(map(re.escape, sorted(aliases, key=len, reverse=True)))
            parts = re.split(f"({pattern})", text, flags=re.IGNORECASE)
            return " ".join(part if i % 2 else separate_tools(part) for i, part in enumerate(parts))
    return separate_tools(text)


def words(query, known=None):
    """Content words and quoted phrases, in order, without repeats."""
    found = []
    for quoted, word in re.findall(r'"([^"]+)"|([^\s",;()]+)', folded(query)):
        if quoted:
            found.append(quoted)
        else:
            found.extend(separate_scripts(word, known or {}).split())
    # A final vowel sign or other combining mark is part of the word in many scripts.
    cleaned = [unpunctuated(word) for word in found]
    # Keep repeated words and prepositions until we have recognized whole expressions.
    terms = phrases(cleaned, known or {})
    return [word for word in dict.fromkeys(terms) if word and word not in STOP][:24]


def rules(note):
    for match in re.finditer(r"^### ([A-Z]+-\d+) ([^\n]*)\n(.*?)(?=^### |\Z)", sections(note.text).get("Rules", ""), re.S | re.M):
        yield match[1], match[2].strip(), match[3].strip()


GUIDE_STATES = ("Approved", "Draft", "Per-rule")
APPROVALS = "Approved versions"


def rule_version(guide, key, title, body):
    return f"### {key} {title}\nScope: {guide.props.get('scope', '')}\n{body}"


def version_code(text):
    return hashlib.sha256(text.encode("utf-8", "surrogateescape")).hexdigest()[:16]


def approved_versions(guide):
    """Keep the last owner-reviewed text as Markdown quotes, outside the live Rules section."""
    if guide.versions is None:
        saved = [body for heading, body in blocks(guide.text) if heading == APPROVALS]
        versions = {}
        guide.bad_approvals = len(saved) != 1
        seen = set()
        for block in saved[0].split("\n\n") if len(saved) == 1 and saved[0] else ():
            lines = block.split("\n")
            match = re.fullmatch(r"> ### ([A-Z]+-\d+) .+", lines[0])
            if not match:
                guide.bad_approvals = True
                continue
            key = match[1]
            version = "\n".join(line[2:] for line in lines[:-1])
            if (key in seen or any(not line.startswith("> ") for line in lines)
                    or lines[-1] != "> Reviewed: " + version_code(version)):
                guide.bad_approvals = True
                versions.pop(key, None)
            else:
                versions[key] = version
            seen.add(key)
        guide.versions = versions
    return guide.versions


def rule_status(guide, key, title, body):
    status = guide.props.get("status")
    if status != "Per-rule" and not (status == "Approved" and "\n## Approved versions\n" in guide.text):
        return status
    saved = approved_versions(guide).get(key)
    return "Approved" if saved == rule_version(guide, key, title, body) else "Draft"


def with_versions(text, versions):
    quoted = "\n\n".join("> " + version.replace("\n", "\n> ") + "\n> Reviewed: " + version_code(version)
                         for version in versions.values())
    return replace_section(text, APPROVALS, quoted)


def approvals(args):
    """Freeze a legacy page before editing, or review and approve selected versions."""
    if bool(args.approve) != bool(args.confirm):
        die("Use --approve with the confirmation code from the reviewed diff.")
    with locked(read_only=not (args.start or args.approve)):
        notes = load_wiki()
        guide = notes.get(args.guide)
        if not guide or guide.kind != "guidelines" or guide.props.get("status") not in GUIDE_STATES:
            die("Name an active guideline without its .md extension.")
        current, seen = {}, set()
        for key, title, body in rules(guide):
            if key in seen:
                die(f"Duplicate rule: {key}")
            seen.add(key)
            if "(Retired" not in title:
                current[key] = rule_version(guide, key, title, body)
        if args.start:
            if guide.props["status"] == "Per-rule" or APPROVALS in sections(guide.text):
                die("Already tracking approvals. Never replace the reviewed versions.")
            saved = current if guide.props["status"] == "Approved" else {}
            head, body = split_note(guide.text)
            head, count = re.subn(r"^status:.*$", "status: Per-rule", head, flags=re.M)
            if count != 1:
                die("Expected one guideline status.")
            write(guide.path, with_versions(head + body, saved))
            print(f"Tracking {len(saved)} previously approved rules. Run links --write after editing.")
            return
        saved = approved_versions(guide)
        if guide.props["status"] != "Per-rule":
            die("Run approvals with --start before editing a legacy page.")
        if guide.bad_approvals:
            die("Restore the damaged Approved versions section from the last reviewed copy.")
        pending = {key: value for key, value in current.items() if saved.get(key) != value}
        code = version_code(guide.name + "\n" + guide.text)
        if args.approve:
            if args.confirm != code:
                die("The page changed. Review the diff again.")
            today = dt.date.today().isoformat()
            eligible = {key for key, _, body, sources in eligible_rules(guide, notes)
                        if all(re.search(rf"^- {part}: \S", body, re.M) for part in ("Do", "Why", "Check"))
                        and not any(expiry_issue(source, today) for source in sources)}
            for key in args.approve:
                if key not in pending or key not in eligible:
                    die(f"Refused: {key} is not pending with valid sources.")
            selected = list(dict.fromkeys(args.approve))
            saved.update((key, pending[key]) for key in selected)
            write(guide.path, with_versions(guide.text, saved))
            print("Approved: " + ", ".join(selected))
            # Only a committed approval can start a keeper review. The vocabulary
            # command rechecks eligibility and skips languages already reviewed.
            for start in range(0, len(selected), MAX_BATCH):
                print("Vocabulary only: " + " ".join(selected[start:start + MAX_BATCH]))
            return
        changed = len(saved.keys() & pending.keys())
        print(f"{len(current) - len(pending)} approved, {changed} changed, {len(pending) - changed} new.")
        import difflib

        for key, version in pending.items():
            diff = difflib.unified_diff(saved.get(key, "").splitlines(), version.splitlines(),
                                        f"{key} approved", f"{key} draft", lineterm="")
            print(hide("\n".join(diff)))
        if pending:
            print(f"Owner confirmation code: {code}")


def source_names(body):
    """Only links on a Sources line count. Keep the whole filename, including the title."""
    lines = "\n".join(re.findall(r"^- Sources?:.*$", body, re.M))
    return list(dict.fromkeys(re.findall(r"\[\[(JRN-[^\]|#]+)(?:[|#][^\]]*)?\]\]", lines)))


# ---------- evidence and entry relations ----------

RELATIONS = {"derived_from": "Derived from", "depends_on": "Depends on", "supersedes": "Supersedes", "contradicts": "Contradicts"}
DEPENDENCIES = ("derived_from", "depends_on")


def audience(props):
    return {p.casefold() for p in as_list(props.get("projects"))}


def covers(source, required):
    projects = audience(source.props)
    return bool(required) and (ALL.casefold() in projects or required <= projects)


def supported_by_notes(props):
    return any(field in props for field in (*DEPENDENCIES, "source_versions"))


def evidence_version(note):
    """Keep backlinks, diagrams, usage counts and spelling changes to keywords out of the evidence."""
    fields = ("entry_id", "title", "summary", "applies_when", "projects", "domain", "tools", "confidence", "status",
              "checked", "valid_until", "raw", *DEPENDENCIES, "source_versions")
    values = [note.props.get(field) for field in fields]
    body = sections(note.text)
    values.extend(body.get(h) for h in ("What to do", "What happened", "Context", "Evidence"))
    return short(note.name) + "@" + hashlib.sha256(json.dumps(values).encode()).hexdigest()


def entry_lookup(notes):
    counts = journal_id_counts(notes)
    return {short(n.name): n for n in notes.values() if n.kind == "entries" and unambiguous_source(n, counts)}


def usable_source(note, projects, today):
    return (note and covers(note, projects) and note.props.get("status") == "Current"
            and note.props.get("confidence") in ("Verified", "Observed") and not expiry_issue(note, today))


def relation_fields(props):
    """Validate both submitted lists and hand-edited Markdown before using them as identifiers."""
    seen = set()
    for field in RELATIONS:
        if field not in props:
            continue
        keys = props[field]
        if not isinstance(keys, list) or not keys or not all(re.fullmatch(r"JRN-[1-9][0-9]*", key) for key in keys):
            return f"{field} needs a nonempty list of entry IDs."
        if seen.intersection(keys) or len(set(keys)) != len(keys):
            return "Use each related ID only once."
        seen.update(keys)
    if "derived_from" in props and (props.get("entry_type") != "Research" or len(props["derived_from"]) < 2):
        return "Use at least two distinct sources for a Research synthesis."
    return ""


def relation_issues(notes, today, problems=None):
    """Check each edge once. Propagate stale evidence through the dependency graph without recursion."""
    tracked = [n for n in notes.values() if n.kind == "entries"
               and ("source_versions" in n.props or any(field in n.props for field in RELATIONS))]
    if not tracked:
        return {}
    entries = entry_lookup(notes)
    issues, versions = {}, {}
    children = collections.defaultdict(list)
    pending = {}

    def warn(note, reason, broken=False):
        if broken and problems is not None:
            problems.append(("invalid-relation", f"{short(note.name)}: {reason}"))
        issues.setdefault(note.name, []).append(f"{reason} Recheck before use.")

    for note in tracked:
        props = note.props
        error = relation_fields(props)
        if error or entries.get(short(note.name)) is not note:
            warn(note, error or "Ambiguous entry ID.", True)
            continue
        projects = audience(props)
        expected = []
        for field in RELATIONS:
            for key in props.get(field, []):
                source = entries.get(key)
                if not source or source is note or not covers(source, projects):
                    warn(note, "Missing, ambiguous or out-of-scope relation.", True)
                    continue
                if field == "supersedes":
                    if source.props.get("status") != "Superseded" or audience(source.props) != projects or number(key) >= number(note.name):
                        warn(note, "Invalid replacement chain.", True)
                elif field in DEPENDENCIES:
                    if not usable_source(source, projects, today) or (field == "derived_from" and supported_by_notes(source.props)):
                        warn(note, f"{key} is no longer eligible.")
                    if key not in versions:
                        versions[key] = evidence_version(source)
                    expected.append(versions[key])
                    if supported_by_notes(source.props):
                        children[source.name].append(note)
                        pending[note.name] = pending.get(note.name, 0) + 1
        if supported_by_notes(props):
            saved = props.get("source_versions")
            if not isinstance(saved, list) or not expected or len(saved) != len(expected) or not all(
                    re.fullmatch(r"JRN-[1-9][0-9]*@[0-9a-f]{64}", s) for s in saved):
                warn(note, "Invalid source versions.", True)
            else:
                for old, current in zip(saved, expected):
                    if old != current:
                        warn(note, f"Source {current.split('@')[0]} changed.", old.split("@")[0] != current.split("@")[0])

    ready = collections.deque(n for n in tracked if n.name not in pending)
    while ready:
        source = ready.popleft()
        for child in children.get(source.name, []):
            if source.name in issues and child.name not in issues:
                warn(child, f"Dependency {short(source.name)} needs review.")
            pending[child.name] -= 1
            if not pending[child.name]:
                del pending[child.name]
                ready.append(child)
    for name in pending:
        warn(notes[name], "Circular dependency.", True)
    return issues


def replacement_index(notes):
    # Count even damaged successors. Filtering them first could turn a fork into a unique path.
    successors = collections.defaultdict(list)
    for other in notes.values():
        if other.kind == "entries":
            for key in as_list(other.props.get("supersedes")):
                successors[key].append(other)
    return entry_lookup(notes), successors


def replacement_chain(note, today, issues, entries, successors):
    """A generic Related link is never a replacement. Stay inside the original audience."""
    chain = []
    projects = audience(note.props)
    while note.props.get("status") == "Superseded":
        key = short(note.name)
        if entries.get(key) is not note or len(successors[key]) != 1:
            return ""
        note = successors[key][0]
        if (entries.get(short(note.name)) is not note or note.name in issues
                or projects != audience(note.props) or number(note.name) <= number(key)):
            return ""
        chain.append(short(note.name))
    return " -> ".join(chain) if usable_source(note, projects, today) else ""


def prepare_relations(notes, data):
    """Resolve the exact source versions under the lock, before reserving an ID or writing any file."""
    error = relation_fields(data)
    if error:
        die("Refused: " + error)
    entries = entry_lookup(notes)
    today = dt.date.today().isoformat()
    issues = relation_issues(notes, today)
    projects = audience(data)
    versions, targets = [], []
    for field, label in RELATIONS.items():
        for key in data.get(field, []):
            target = entries.get(key)
            if not target or not covers(target, projects) or target.props.get("status") != "Current":
                die(f"Refused: {key} needs one Current entry visible to every listed project.")
            if field == "supersedes" and audience(target.props) != projects:
                die("Refused: a replacement must have exactly the original projects.")
            if field in DEPENDENCIES:
                if not usable_source(target, projects, today) or target.name in issues:
                    die(f"Refused: recheck the evidence for {key} first.")
                if field == "derived_from" and supported_by_notes(target.props):
                    die("Refused: cite the original observations, not a conclusion based on them.")
                versions.append(evidence_version(target))
            targets.append((label, target))
    return versions, targets


def import_relations(notes, data):
    if "source_versions" in data:
        die("Entry refused: new records source_versions itself.")
    captured = [line for brief in data["briefs"] for line in brief.splitlines() if line.startswith("Derived from:")]
    if captured:
        if len(captured) != 1 or len(data["briefs"]) != 1:
            die("Entry refused: import a traced Research brief separately.")
        project = BRIEF.match(data["briefs"][0])[3]
        if not project or audience(data) != {current_project(notes, project)[0].casefold()}:
            die("Entry refused: keep a traced conclusion in the project of its brief.")
        keys = [item.split("@")[0] for item in captured[0][len("Derived from:"):].split()]
        if data.setdefault("derived_from", keys) != keys:
            die("Entry refused: keep the original sources in order.")
    if not any(field in data for field in RELATIONS):
        return []
    versions, targets = prepare_relations(notes, data)
    if captured and captured[0] != "Derived from: " + " ".join(versions[:len(keys)]):
        die("Entry refused: a source changed after capture. Recheck the conclusion and defer this brief.")
    if versions:
        data["source_versions"] = versions
    if "derived_from" in data:
        for note in notes.values():
            if (note.kind == "entries" and note.props.get("status") == "Current"
                    and set(as_list(note.props.get("derived_from"))) == set(data["derived_from"])
                    and audience(note.props) == audience(data) and note.props.get("summary") == " ".join(data["summary"].split())
                    and note.props.get("applies_when") == " ".join(data["applies_when"].split())
                    and sorted(as_list(note.props.get("source_versions"))) == sorted(versions)):
                die("Entry refused: this synthesis already exists. Review it before recording a new conclusion.")
    return targets


def source_problem(note):
    if not note or note.kind != "entries":
        return "missing-source"
    if supported_by_notes(note.props):
        return "indirect-source"
    if ALL not in as_list(note.props.get("projects")):
        return "private-source"
    if note.props.get("confidence") not in ("Verified", "Observed") or note.props.get("status") not in ("Current", "Consolidated"):
        return "invalid-source"
    return None


def visible_entry(note, project):
    return any(p.casefold() in (project.casefold(), ALL.casefold()) for p in as_list(note.props.get("projects")))


def eligible_rules(guide, notes):
    """Keep structural checks independent of freshness so explicit searches can still explain a suspension."""
    for rule, title, body in rules(guide):
        if "(Retired" in title:
            continue
        names = source_names(body)
        if names and not any(source_problem(notes.get(name)) for name in names):
            yield rule, title, body, [notes[name] for name in names]


def expiry_issue(note, today):
    if "valid_until" in note.props:
        deadline = note.props["valid_until"]
        if not valid_date(deadline):
            return "invalid_valid_until"
        if deadline < today:  # Both are ISO calendar dates. The last day is included.
            return "expired"
    return None


def expiry_warnings(entries, today):
    warnings = []
    for note in entries:
        issue = expiry_issue(note, today)
        if issue:
            reason = f"expired (valid_until {note.props['valid_until']})" if issue == "expired" else "has an invalid valid_until date"
            warnings.append(f"{short(note.name)} {reason}. Recheck before use.")
    return warnings


def entry_date(props):
    return props["checked"] if props.get("checked") and valid_date(props["checked"]) else props.get("date", "")


def said_on(props):
    """Name the date of an owner's correction while nothing else supports the entry."""
    return f"owner said {props['owner_said']}" if props.get("owner_said") and props.get("confidence") != "Verified" else ""


def rule_scope(props, lines):
    return " / ".join(dict.fromkeys(filter(None, (props.get("scope"), lines.get("Applies to")))))


def documents(notes, project, every_project, every_status, kind, domain):
    """Yield searchable documents and count those hidden because of their project."""
    today = dt.date.today().isoformat()
    issues = relation_issues(notes, today)
    hidden = []
    result = []
    for note in notes.values():
        props = note.props
        if domain and str(props.get("domain", "")).casefold() != domain.casefold():
            continue
        if note.kind == "guidelines" and kind != "entries" and props.get("status") in GUIDE_STATES:
            for rule, title, body, sources in eligible_rules(note, notes):
                cited = [source.props for source in sources]
                fields = [(p.get("title", ""), p.get("keywords", "")) for p in cited]
                keys = " ".join(f"{p.get('title')} {p.get('keywords')} {p.get('applies_when')}" for p in cited)
                lines = dict(re.findall(r"^- ([A-Z][a-z ]+): (.*)$", body, re.M))
                result.append(dict(
                    id=rule, kind="rule", title=title, keys=keys, status=rule_status(note, rule, title, body),
                    tools=[tool for p in cited for tool in as_list(p.get("tools"))],
                    sources=fields, subjects=[subject for pair in fields for subject in pair],
                    claim=lines.get("Do", ""), when=rule_scope(props, lines), confidence="",
                    date=props.get("last_consolidated", ""), projects=[props.get("scope", "")],
                    warnings=expiry_warnings(sources, today),
                    text=re.sub(r"^- Sources?:.*$", "", body, flags=re.M)))
        elif note.kind == "entries" and kind != "rules":
            if props.get("status") != "Current" and not every_status:
                continue
            document = dict(
                id=short(note.name), kind="entry", title=props.get("title", ""), status=props.get("status", ""),
                keys=f"{props.get('keywords')} {props.get('applies_when')} {' '.join(as_list(props.get('tools')))}",
                tools=as_list(props.get("tools")),
                subjects=[props.get("keywords", ""), *as_list(props.get("tools"))],
                claim=props.get("summary", ""), when=props.get("applies_when", ""), confidence=props.get("confidence", ""),
                date=entry_date(props), projects=as_list(props.get("projects")),
                confirmed=str(props.get("confirmed", "")), owner_said=str(props.get("owner_said", "")),
                text=section(note.text, "What to do"),
                warnings=expiry_warnings([note], today) + issues.get(note.name, []))
            visible = every_project or visible_entry(note, project)
            (result if visible else hidden).append(document)
    return result, hidden


def synonym_group(line):
    match = re.match(r"^- ([^:\n]+):(.+)$", line.strip())
    if not match:
        return []
    group = [" ".join(folded(word.replace('"', "")).split()) for word in [match[1], *match[2].split(",")]]
    return [word for word in dict.fromkeys(group) if word]


def phrase_key(term):
    """Use the same boundaries as prompt_tokens for elisions and hyphenated words."""
    return re.sub("['’ʼ‐‑-]", " ", term)


def valid_alias(alias, *, compound=False):
    # Keep the tighter, two-word limit for suggestions taken from a question.
    length, count = (80, MAX_PHRASE_WORDS) if compound else (48, 2)
    if not 2 <= len(alias) <= length or alias in PROMPT_STOP:
        return False
    parts = (phrase_key(alias) if compound else alias).split(" ")
    return len(parts) <= count and all(
        word and word[0].isalpha() and all(c.isalpha() or unicodedata.category(c).startswith("M") for c in word)
        for word in parts)


def word_forms(pattern):
    """One bounded choice of literal strings at any position. Never interpret a pattern as a regex."""
    match = re.fullmatch(r"([^{}|]*)\{([^{}]+)\}([^{}|]*)", pattern) if len(pattern) <= 512 else None
    if not match:
        return set()
    options = match[2].split("|")
    if not 2 <= len(options) <= 32:
        return set()
    forms = {folded(match[1] + part + match[3]) for part in options}
    keys = {phrase_key(form) for form in forms}
    return keys if len(keys) >= 2 and all(valid_alias(form, compound=True) for form in forms) else set()


def vocabulary_lines():
    try:
        return load(SYNONYMS).splitlines()
    except OSError:
        return []


def synonym_lookup(lines=None):
    """Map query forms to their original group. Keep the search expression independent of family size."""
    if lines is None:
        lines = vocabulary_lines()
    exact, derived, group = {}, {}, ()
    for line in lines:
        if not line.startswith(FORMS):
            group = tuple(synonym_group(line))
            exact.update(dict.fromkeys(map(phrase_key, group), group))
            continue
        forms = word_forms(line[len(FORMS):])
        if forms.isdisjoint(map(phrase_key, group)):
            continue  # Ignore malformed or detached families in a hand-edited file.
        for word in forms:
            if derived.setdefault(word, group) != group:
                derived[word] = None  # Two meanings. Neither wins by file order.
    return {word: group for word, group in derived.items() if group} | exact


def candidate_pair(value):
    """Check the shape of one short pair. The session and keeper judge its meaning."""
    alias, sep, english = folded(value).partition("=")
    if (not sep or alias == english or not valid_alias(alias)
            or not re.fullmatch(r"[a-z]{3,32}(?: [a-z]{2,32})?", english)
            or english in PROMPT_STOP or SECRETS.search(value)):
        return None
    return alias, english


def review_candidate(value):
    """Keep the language in the review key, including an empty code for older queues."""
    language, sep, term = value.rpartition(":")
    if sep and not LANGUAGE_CODE.fullmatch(language):
        return None
    pair = candidate_pair(term)
    return (language.lower(), pair) if pair else None


def candidate_text(language, pair):
    prefix = language + ":" if language else ""
    return prefix + "=".join(pair)


def pending_pairs():
    if not inside(CANDIDATES).exists():
        return []
    lines = load(CANDIDATES).splitlines()
    pairs = [review_candidate(line[2:]) for line in lines if line.startswith("- ")]
    if None in pairs or len(pairs) != len(lines) or len(pairs) > MAX_CANDIDATES:
        die("Check the format of inbox/synonym-candidates.md before changing it.")
    return pairs


def save_pairs(pairs):
    if pairs:
        write(CANDIDATES, "".join(f"- {candidate_text(*item)}\n" for item in pairs))
    else:
        inside(CANDIDATES).unlink()


def private_names(notes, project):
    private = {folded(project), folded(Path.cwd().name), folded(Path.home().name)}
    for page in notes.values():
        if page.kind == "projects":
            private.add(folded(page.name.removeprefix("Project — ")))
            private.update(folded(name) for name in as_list(page.props.get("aliases")))
            for repo in as_list(page.props.get("repos")):
                private.update(folded(repo).split("/"))
    # A one-letter folder name would make an article such as the Italian "a" private.
    return {name for term in private for name in (term, phrase_key(term)) if len(name) > 1}


def suggest_pairs(notes, read_ids, values, language):
    """Use a normal read to queue generic vocabulary, never a question or a note reference."""
    project, _ = current_project(notes)
    docs, _ = documents(notes, project, False, False, "", "")
    subjects = [folded(str(subject)) for doc in docs if doc["id"] in read_ids and prompt_eligible(doc)
                for subject in (doc["title"], *doc["subjects"])]
    if not subjects:
        return
    private = private_names(notes, project)
    with locked():
        pairs = pending_pairs()
        known = synonym_lookup()
        before = len(pairs)
        for value in values[:2]:
            pair = candidate_pair(value)
            if not pair or (language, pair) in pairs or len(pairs) >= MAX_CANDIDATES:
                continue
            alias, english = pair
            if alias in known or any(phrase in private or private.intersection(phrase.split()) for phrase in pair):
                continue
            if any(re.search(rf"\b{english}\b", subject) for subject in subjects):
                pairs.append((language, pair))
        if len(pairs) > before:
            save_pairs(pairs)


def add_families(lines, patterns):
    """Each family must contain an explicit alias from a single group, including one just accepted."""
    notes = load_wiki()
    private = private_names(notes, current_project(notes)[0])
    for pattern in patterns:
        pattern = folded(pattern)
        forms = word_forms(pattern)
        if not forms or any(word in private or private.intersection(word.split()) for word in forms):
            die("Invalid forms. Use one literal choice with 2 to 32 generic forms, for example 'ram{o|i}'.")
        anchors = [i for i, line in enumerate(lines) if not forms.isdisjoint(map(phrase_key, synonym_group(line)))]
        known = synonym_lookup(lines)
        if len(anchors) != 1 or len({known[word] for word in forms if word in known}) != 1:
            die("Forms must include a known term and belong to just one synonym group.")
        if forms.issubset(known):
            continue
        pos = anchors[0] + 1
        while pos < len(lines) and lines[pos].startswith(FORMS):
            pos += 1
        lines.insert(pos, FORMS + pattern)


def add_synonyms(accept, patterns, entry, operation):
    """Extend existing lines without joining unrelated groups or replacing the owner's examples."""
    original = load(SYNONYMS) if inside(SYNONYMS).exists() else "# Synonyms\n"
    lines = original.splitlines()
    groups = [set(map(phrase_key, synonym_group(line))) for line in lines]
    known = synonym_lookup(lines)
    for alias, english in sorted(accept):
        source, target = phrase_key(alias), phrase_key(english)
        sources = [i for i, group in enumerate(groups) if source in group]
        targets = [i for i, group in enumerate(groups) if target in group]
        if (len(targets) > 1 or (sources and sources != targets) or (not targets and target in known)
                or (source in known and known[source] != known.get(target))):
            die("Conflicting synonym groups. Keep distinct meanings separate.")
        if sources or source in known:
            continue  # Recover if the last write stopped before clearing the queue.
        if targets:
            lines[targets[0]] = lines[targets[0]].rstrip() + ", " + alias
            groups[targets[0]].add(source)
        else:
            lines.append(f"- {english}: {alias}")
            groups.append({target, source})
    if patterns:
        add_families(lines, patterns)
    if operation:
        lines = [line for line in lines if not ((match := OPERATION.match(line)) and match[1] == entry)]
        lines.append(f"Operation {entry}: " + ", ".join(dict.fromkeys(map(folded, operation))))
    updated = "\n".join(lines) + "\n"
    if updated != original:
        write(SYNONYMS, updated)


def import_languages():
    """Only explicit vault preferences persist. A queued language leaves with its pair."""
    lines = load(SYNONYMS).splitlines() if inside(SYNONYMS).exists() else []
    preferences = [line.partition(":")[2] for line in lines if line.startswith("Languages:")]
    codes = [item.strip().lower() for line in preferences for item in line.split(",")]
    if len(preferences) > 1 or not all(LANGUAGE_CODE.fullmatch(code) for code in codes):
        die("Use one Languages line in synonyms.md with comma-separated two- or three-letter codes.")
    return list(dict.fromkeys(["en", *codes]))


@functools.lru_cache(maxsize=8192)
def operation_forms(term):
    """Local task descriptions can include literal inflections, independent of global equivalents."""
    return {phrase_key(term)} if valid_alias(term, compound=True) else word_forms(term)


def check_operation(doc, operation, private, pending):
    if len(operation) > MAX_OPERATION_TERMS:
        die(f"Supply at most {MAX_OPERATION_TERMS} expressions for one operation.")
    subjects = [folded(doc["title"]), folded(doc["subjects"][0])]
    tools = {phrase_key(name) for name in tool_names(doc["tools"])}
    anchored = False
    for term in operation:
        forms = operation_forms(folded(term))
        if not forms or SECRETS.search(term):
            die("Use short generic operation terms or literal word families.")
        for form in forms:
            if (form in pending or form in private or private.intersection(form.split())
                    or any(mentions_tool(form, name) for name in tools)):
                die("Keep tool names, private terms and pending suggestions out of operations.")
            if re.fullmatch(r"[a-z]+(?: [a-z]+)*", form) and any(
                    re.search(rf"\b{re.escape(form)}\b", phrase_key(subject)) for subject in subjects):
                anchored = True
    if not anchored:
        die("Include an English operation from the entry title or keywords.")


def entry_vocabulary(entry, values, operation, pending):
    """Validate the keeper's own terms against a saved entry, independently of the prompt queue."""
    if len(values) > MAX_ENTRY_PAIRS:
        die(f"Supply 1 to {MAX_ENTRY_PAIRS} equivalents with --add for one --entry.")
    notes = load_wiki()
    docs, _ = documents(notes, "", True, False, "entries", "")
    matches = [doc for doc in docs if doc["id"] == entry and suggestible(doc)]
    if len(matches) != 1:
        die(f"Use one Current entry with valid dates that is Verified or an owner's correction of the last {CORRECTION_DAYS} days.")
    doc = matches[0]
    subjects = [folded(str(item)) for item in (doc["title"], *doc["subjects"])]
    private = private_names(notes, current_project(notes)[0])
    if operation:
        check_operation(doc, operation, private, pending)
    translations = set()
    for value in values:
        alias, sep, english = folded(value).partition("=")
        if (not sep or not valid_alias(alias, compound=True) or not valid_alias(english, compound=True)
                or not re.fullmatch(r"[a-z]+(?:[ -][a-z]+)*", english) or len(english) < 3 or SECRETS.search(value)
                or any(term in private or phrase_key(term) in pending or private.intersection(phrase_key(term).split())
                       for term in (alias, english))
                or phrase_key(alias) == phrase_key(english)
                or not any(re.search(rf"\b{re.escape(english)}\b", subject) for subject in subjects)):
            die("Use generic equivalents of English terms in the entry title, keywords or tools. Review pending terms separately.")
        translations.add((alias, english))
    if {phrase_key(alias) for alias, _ in translations} & {phrase_key(head) for _, head in translations}:
        die("Use one English head per group. Do not chain translations.")
    return translations


def synonyms(args):
    """Review by exact pair under the writer lock. Other sessions can add candidates during review."""
    if bool(args.entry) != bool(args.add or args.set_operation) or (args.entry and (args.accept or args.reject)):
        die("Use --entry with --add or --set-operation, separately from pending decisions.")
    change = args.accept or args.reject or args.forms or args.entry
    with locked(read_only=not change):
        pairs = pending_pairs()
        languages = import_languages() if args.languages else []
        if not change:
            if languages:
                print("Languages: " + ", ".join(languages))
            for item in pairs:
                print(candidate_text(*item))
            return
        accept = {review_candidate(value) for value in args.accept}
        reject = {review_candidate(value) for value in args.reject}
        if accept & reject or not (accept | reject).issubset(pairs):
            die("Choose only pending pairs, each for one decision. Run journal.py synonyms again.")
        # Searches share one dictionary. A code can guide morphology but cannot resolve competing meanings.
        translations = {pair for _, pair in accept}
        retained = {pair for _, pair in set(pairs) - reject}
        for alias, english in translations:
            if any(a == alias and e != english for a, e in retained):
                die("One term has competing translations. Reject ambiguous pairs before accepting it.")
        pending = {pair[0] for _, pair in pairs} - {alias for alias, _ in translations}
        if any(pending.intersection(word_forms(pattern)) for pattern in args.forms):
            die("A family includes a pending or rejected term. Review it separately or omit that form.")
        if args.entry:
            translations = entry_vocabulary(args.entry, args.add, args.set_operation, pending)
        if translations or args.forms or args.set_operation:
            add_synonyms(translations, args.forms, args.entry, args.set_operation)
        if accept or reject:
            save_pairs([pair for pair in pairs if pair not in (accept | reject)])
        if languages:
            extra = sorted({code for code, _ in accept if code and code not in languages})
            print("Languages: " + ", ".join(languages + extra))
        if args.entry:
            print(f"Checked {len(translations)} equivalents for {args.entry}.")
            if args.set_operation:
                print(f"Set operation terms for {args.entry}.")
        else:
            print(f"Accepted {len(accept)}, rejected {len(reject)}.")
        if args.forms:
            print(f"Checked {len(args.forms)} word families.")


def vocabulary_revision(doc):
    """Only changes to the searchable advice invalidate its reviewed vocabulary."""
    data = [doc[k] for k in ("id", "title", "claim", "when", "subjects", "tools")]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()[:16]


def cue_lines(lines):
    return {(m[1], m[2], m[3]): m[4] for line in lines if (m := CUE.match(line))}


def example_lines(lines):
    """Saved examples by ID, revision and language, and the everyday messages of each language, as stored."""
    examples = {(m[1], m[2], m[3]): m[4] for line in lines if (m := EXAMPLES.match(line))}
    return examples, {m[1]: m[2] for line in lines if (m := EVERYDAY.match(line))}


def example_texts(values, low, high, private, label):
    """Whole messages may hold digits and punctuation. Never private names, secrets or control characters."""
    if (not isinstance(values, list) or not low <= len(values) <= high
            or any(not isinstance(value, str) or not 2 <= len(value) <= 240 for value in values)):
        die(f"Give {low} to {high} texts of 2 to 240 characters for {label}.")
    texts = [" ".join(value.split()) for value in values]
    if len({folded(text) for text in texts}) < len(texts):
        die(f"Use distinct texts for {label}.")
    for number, text in enumerate(texts, 1):
        plain = " ".join(["", *re.findall(r"[^\W_]+", folded(text)), ""])
        found = next((name for name in sorted(private) if f" {name} " in plain), None)
        if SECRETS.search(text):
            die(f"Text {number} of {label} looks like a secret. Rewrite it.")
        if found:
            die(f"Text {number} of {label} holds {found!r}, the name of a project, repository or folder. Rewrite it: {cut(text, 240)}")
        if not any(map(str.isalnum, text)) or any(unicodedata.category(c) in ("Cc", "Zl", "Zp") for c in text):
            die(f"Text {number} of {label} has no words or holds control characters. Rewrite it.")
    return texts


def example_value(record, doc, code, private, visible_tools):
    """Keep the recorded tools beside their other names: the model ignores both, the tool check needs both."""
    # A review returned by --revise includes the tools. They are always taken from the note again.
    if set(record) - {"names", "tools"} != EXAMPLE_LIMITS.keys() - {"names"}:
        die("Examples need asks, others and effect. Other names of the tool are optional.")
    value = {key: example_texts(record.get(key, []), *limits, private, f"{key} of {doc['id']} in {code}")
             for key, limits in EXAMPLE_LIMITS.items()}
    tools = tool_names(doc["tools"])
    value["names"] = [" ".join(folded(name).split()) for name in value["names"]]
    if any(name in visible_tools - tools or name in PROMPT_STOP for name in value["names"]):
        die(f"A name in {doc['id']} is an ordinary word or belongs to another recorded tool.")
    return json.dumps({**value, "tools": sorted(tools)}, ensure_ascii=False, separators=(",", ":"))


def everyday_value(texts, code, private):
    texts = example_texts(texts, EVERYDAY_MESSAGES, 2 * EVERYDAY_MESSAGES, private, f"everyday messages in {code}")
    return json.dumps(texts[:EVERYDAY_MESSAGES], ensure_ascii=False, separators=(",", ":"))


def cue_groups(groups, doc, private, pending, *, alternative=False):
    """Keep the groups independent and count the work of expanding literal families."""
    sizes = (2, 3) if alternative else (2,)
    if (not isinstance(groups, list) or len(groups) not in sizes or
            any(not isinstance(group, list) or not 1 <= len(group) <= 12 for group in groups)):
        die("Give two lists of 1 to 12 expressions. An alternative can include a third list.")
    tools = tool_names(doc["tools"])
    reviewed = set()
    count = 0
    for group in groups:
        terms = set()
        for term in group:
            forms = operation_forms(folded(term)) if isinstance(term, str) else set()
            if not forms or SECRETS.search(term) or any(
                    form in pending or form in private or private.intersection(form.split())
                    or any(mentions_tool(form, name) for name in tools) for form in forms):
                die(f"Use only generic terms or literal families for {doc['id']}. Omit tools and pending terms.")
            terms.update(forms)
            count += len(forms)
        if not reviewed.isdisjoint(terms):
            die("Use distinct expressions in each group.")
        reviewed.update(terms)
    return " / ".join(", ".join(dict.fromkeys(map(folded, group))) for group in groups), count


def cue_value(groups, doc, private, pending):
    """Keep one revision per language. Older two-list reviews need no migration."""
    if groups == []:
        return "-"
    alternatives = []
    if isinstance(groups, dict):
        alternatives = groups.get("alternatives")
        if (set(groups) != {"primary", "alternatives"} or not isinstance(alternatives, list)
                or not 1 <= len(alternatives) <= 4):
            die("Give a primary pair and one to four alternative combinations.")
        groups = groups["primary"]
    primary, _ = cue_groups(groups, doc, private, pending)
    values = [primary]
    remaining = 128
    for combination in alternatives:
        value, count = cue_groups(combination, doc, private, pending, alternative=True)
        remaining -= count
        if remaining < 0:
            die("Use at most 128 expanded forms across alternatives in one language.")
        values.append(value)
    return " ; ".join(values)


def merge_vocabulary(lines, records, docs, languages, private, pending, visible_tools=frozenset()):
    """Validate the entire batch before writing. A concurrent review cannot be overwritten."""
    if not isinstance(records, list) or not 1 <= len(records) <= MAX_BATCH + 1:
        die(f"Supply a JSON list of 1 to {MAX_BATCH} vocabulary reviews.")
    cues = cue_lines(lines)
    examples, everyday = example_lines(lines)
    saved = cues | examples
    reviews = [row for row in records if not isinstance(row, dict) or set(row) != {"everyday"}]
    if len(reviews) > MAX_BATCH or len(records) - len(reviews) > 1:
        die(f"Supply up to {MAX_BATCH} vocabulary reviews and one record of everyday messages.")
    added = {}
    for row in records[:]:
        if row not in reviews:
            if not isinstance(row["everyday"], dict) or not row["everyday"] or set(row["everyday"]) - set(languages):
                die("Give everyday messages for the requested languages.")
            added = {code: everyday_value(texts, code, private) for code, texts in row["everyday"].items()}
    if any(everyday.get(code, value) != value for code, value in added.items()):
        die("This language already has everyday messages. Keep them: they belong to every saved example.")
    new_cues, new_examples = {}, {}
    for row in reviews:
        if (not isinstance(row, dict) or set(row) - {"previous"} != {"id", "revision", "terms"}
                or not isinstance(row["id"], str) or not isinstance(row["terms"], dict) or not row["terms"]):
            die("Each review needs id, revision and a nonempty terms object.")
        doc = docs.get(row["id"])
        if not doc or row["revision"] != vocabulary_revision(doc):
            die("Advice changed or is no longer eligible. Run vocabulary again.")
        if "previous" in row:
            previous = row["previous"]
            if (not isinstance(previous, dict) or not previous or previous.keys() != row["terms"].keys()
                    or any(saved.get((row["id"], row["revision"], code)) != value or not isinstance(value, str)
                           for code, value in previous.items())):
                die("Vocabulary changed or incomplete. Inspect the requested languages with --revise again.")
        for code, groups in row["terms"].items():
            key = row["id"], row["revision"], code
            if code not in languages or key in new_cues or key in new_examples:
                die("Use each requested language once per ID.")
            if isinstance(groups, dict) and "asks" in groups:
                if code not in everyday and code not in added:
                    die(f"Supply everyday messages for {code} with the first examples in that language.")
                value, target = example_value(groups, doc, code, private, visible_tools), new_examples
                # Examples complete an earlier review of expressions. They never replace a skip unasked.
                reviewed = examples.get(key) or ("-" if cues.get(key) == "-" else None)
            else:
                value, target = cue_value(groups, doc, private, pending), new_cues
                reviewed = saved.get(key)
            if reviewed not in (None, value) and "previous" not in row:
                die("Already reviewed. Inspect the existing terms before replacing them.")
            target[key] = value
    revised = {key[0] for key in (*new_cues, *new_examples)}
    keep, written = [], set()
    for line in lines:
        match = CUE.match(line) or EXAMPLES.match(line)
        if match and match[1] in revised:
            if match[2] != vocabulary_revision(docs[match[1]]):
                continue
            key = match.group(1, 2, 3)
            mine, other = (new_cues, new_examples) if match.re is CUE else (new_examples, new_cues)
            # A skip and examples exclude each other. Earlier expressions can stay beside examples.
            if key in other and (match.re is EXAMPLES or match[4] == "-"):
                continue
            if key in mine:
                line = line[:match.start(4)] + mine[key]
                written.add((match.re, key))
        keep.append(line)
    keep += [f"Everyday {code}: {value}" for code, value in added.items() if code not in everyday]
    for name, pattern, values in (("Cue", CUE, new_cues), ("Examples", EXAMPLES, new_examples)):
        keep += [f"{name} {' '.join(key)}: {value}" for key, value in values.items() if (pattern, key) not in written]
    return keep


def print_outweighed_words(lines, records):
    """Tell the keeper which words of the saved examples work against the advice, while it can still rewrite them."""
    examples, everyday = example_lines(lines)
    saved = {(record["id"], record["revision"]): record["terms"] for record in records if "id" in record}
    for (item, revision, code), value in examples.items():
        if code in saved.get((item, revision), ()) and code in everyday:
            found = outweighed_words(value, everyday[code])[:6]
            if found:
                print(f"{item} {code}: these words count against the advice: "
                      + ", ".join(f"{word} ({asks} asks, {others} others)" for word, asks, others in found) + ".")


def vocabulary(args):
    """Bounded, resumable keeper work. Never use usage logs, prompts or waiting briefs as input."""
    records = None
    if args.coverage and (args.revise or args.save):
        die("Use --coverage without --save or --revise.")
    if args.revise and (not args.ids or args.save):
        die("Use --revise with specific IDs to inspect their current reviews.")
    if args.save:
        if args.ids:
            die("Pass IDs in the JSON reviews when saving.")
        try:
            records = json.load(sys.stdin)
        except ValueError:
            die("Supply vocabulary reviews as JSON.")
    with locked(read_only=not args.save):
        notes = load_wiki()
        project, _ = current_project(notes)
        visible, _ = documents(notes, project, args.all_projects, False, "", "")
        docs = {d["id"]: d for d in visible if suggestible(d)}
        if any(not LANGUAGE_CODE.fullmatch(code) for code in args.include):
            die("Use two- or three-letter language codes.")
        languages = list(dict.fromkeys(import_languages() + [c.lower() for c in args.include]))
        lines = load(SYNONYMS).splitlines() if inside(SYNONYMS).exists() else ["# Synonyms"]
        if args.save:
            pending = {pair[0] for _, pair in pending_pairs()}
            tools = tool_names(tool for doc in docs.values() for tool in doc["tools"])
            updated = merge_vocabulary(lines, records, docs, languages, private_names(notes, project), pending, tools)
            if updated != lines:
                write(SYNONYMS, "\n".join(updated) + "\n")
            with contextlib.suppress(OSError):
                prepare_models(updated)
            print(f"Checked {len(records)} vocabulary reviews.")
            print_outweighed_words(updated, records)
            return
        if set(args.ids) - docs.keys():
            die("Choose only visible, eligible entry or rule IDs.")
        cues = cue_lines(lines)
        examples, everyday = example_lines(lines)
        # Expressions saved by an earlier release keep working while they wait for examples.
        saved = {key: value for key, value in cues.items() if value == "-"} | examples
        if args.coverage:
            selected = {i: vocabulary_revision(docs[i]) for i in args.ids or docs}
            totals = {}
            missing = set()
            for code in languages:
                counts = dict(reviewed=0, skipped=0, pending=0, expressions_only=0)
                for item, revision in selected.items():
                    value = saved.get((item, revision, code))
                    if value is None:
                        missing.add(item)
                        counts["pending"] += 1
                        counts["expressions_only"] += (item, revision, code) in cues
                    else:
                        counts["skipped" if value == "-" else "reviewed"] += 1
                totals[code] = counts
            print(json.dumps(dict(eligible=len(selected), remaining=len(missing), languages=totals)))
            return
        operations = {m[1] for line in lines if (m := OPERATION.match(line))}
        visible_tools = tool_names(tool for doc in docs.values() for tool in doc["tools"])
        items, remaining = [], 0
        for item in dict.fromkeys(args.ids or sorted(docs)):
            doc = docs[item]
            revision = vocabulary_revision(doc)
            known = saved if not args.revise else cues | examples
            reviewed = {c: known[item, revision, c] for c in languages if (item, revision, c) in known}
            requested = list(reviewed) if args.revise else [c for c in languages if c not in reviewed]
            if requested:
                remaining += 1
                if len(items) < args.limit:
                    required = required_tools(doc, visible_tools)
                    row = dict(id=item, revision=revision, languages=requested, title=doc["title"],
                               advice=cut(doc["claim"], 320), when=cut(doc["when"], 180), tools=doc["tools"],
                               allow_alternatives=item not in operations and bool(required),
                               nearby=[cut(other["title"], 120) for other in docs.values() if other is not doc
                                       and required & required_tools(other, visible_tools)][:6])
                    if args.revise:
                        row["previous"] = reviewed
                    items.append(row)
        needed = [code for code in languages if code not in everyday and any(code in row["languages"] for row in items)]
        print(json.dumps(dict(remaining=remaining, everyday=needed, items=items), ensure_ascii=False))


def phrases(terms, lookup):
    """Prefer the longest adjacent expression before dropping short words or fillers."""
    if not lookup:
        yield from terms
        return
    width = min(MAX_PHRASE_WORDS, max(term.count(" ") + 1 for term in lookup))
    i = 0
    while i < len(terms):
        # find keeps punctuation in tool names. Drop an elided prefix only when
        # the remaining expression is in the dictionary. Keep quoted phrases intact.
        elided = " " not in terms[i] and re.match(r"^[^\W\d_]+['’ʼ]", terms[i])
        for end in range(min(len(terms), i + width), i, -1):
            key = phrase_key(" ".join(terms[i:end]))
            if elided and key not in lookup:
                key = key.partition(" ")[2]
            if key in lookup:
                yield key
                i = end
                break
        else:
            yield terms[i]
            i += 1


def expand(terms, lookup):
    """Count a concept once even if the question contains several of its forms."""
    return list(dict.fromkeys(lookup.get(term, (term,)) for term in terms))


def rank(docs, terms, limit, lookup):
    if not docs or not terms:
        return []
    import sqlite3

    slots = expand(terms, lookup)
    with contextlib.closing(sqlite3.connect(":memory:")) as base:
        return rank_slots(base, docs, slots, limit)


def rank_slots(base, docs, slots, limit, searchable=str, minimum=2):
    base.execute("create virtual table d using fts5(title, keys, claim, text, tokenize='porter unicode61')")
    base.executemany("insert into d(rowid, title, keys, claim, text) values (?,?,?,?,?)",
                     [(i, *(searchable(d[k]).encode("utf-8", "replace").decode() for k in ("title", "keys", "claim", "text")))
                      for i, d in enumerate(docs)])
    coverage, focus = collections.Counter(), collections.Counter()
    usable = []
    for slot in slots:
        phrase = " OR ".join('"' + word.replace('"', "") + '"' for word in slot)
        rows = base.execute("select rowid from d where d match ?", (phrase,)).fetchall()
        if rows:
            usable.append(f"({phrase})")
            coverage.update(row for (row,) in rows)
            # One hit per concept per field, using the same title-to-claim ratio as BM25 below.
            for (row,) in base.execute("select rowid from d where title match ?", (phrase,)):
                focus[row] += 2
            for (row,) in base.execute("select rowid from d where claim match ?", (phrase,)):
                focus[row] += 1
    needed = min(minimum, len(slots))
    if not usable:
        return []
    order = [row for (row,) in base.execute("select rowid from d where d match ? order by bm25(d, 8, 5, 4, 2), rowid", (" OR ".join(usable),))]
    full = [row for row in order if coverage[row] == len(slots)]
    # Show partial matches only when no note covers every concept.
    chosen = full or [row for row in order if coverage[row] >= needed]
    # At equal coverage, favor the note's own title and advice. Keep BM25 and row order for ties.
    chosen.sort(key=lambda row: (-coverage[row], -focus[row]))
    return [{**docs[row], "matched": coverage[row], "words": len(slots)} for row in chosen[:limit]]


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


def valid_threshold(value):
    return type(value) is int and 1 <= value <= 999_999_999


def read_choices(path, valid):
    """Read one complete revision of the owner's choices. A damaged file raises ValueError, because a guess could undo a choice."""
    def unique_keys(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError
        return fields

    if path.is_symlink() or not path.parent.resolve().is_relative_to(VAULT):
        raise ValueError
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return {}
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError
        data = stream.read(4097)
    if len(data) > 4096:
        raise ValueError
    try:
        saved = json.loads(data.decode("utf-8"), object_pairs_hook=unique_keys)
    except RecursionError:
        raise ValueError from None
    if not isinstance(saved, dict) or not all(valid(key, value) for key, value in saved.items()):
        raise ValueError
    return saved


def read_threshold_file():
    """A damaged file must never silently change when a batch is claimed."""
    return read_choices(THRESHOLDS, lambda key, value: key in LIMITS and valid_threshold(value))


def saved_thresholds():
    try:
        return read_threshold_file()
    except ValueError:
        die("Invalid tools/thresholds.json. Check the names and positive integers in SETUP.md before retrying.")


def active_thresholds(saved):
    return {key: setting(name, saved.get(key, default)) for key, (name, default) in LIMITS.items()}


def thresholds(args):
    changes = {key: getattr(args, key) for key in LIMITS if getattr(args, key) is not None}
    if args.reset and changes:
        die("Use --reset on its own to clear the saved thresholds.")
    if not all(valid_threshold(value) for value in changes.values()):
        die("Use whole numbers from 1 to 999999999 for thresholds.")
    with locked(read_only=not (changes or args.reset)):
        previous = saved_thresholds()
        saved = {} if args.reset else {**previous, **changes}
        if saved != previous:
            write(THRESHOLDS, json.dumps(saved, indent=2, sort_keys=True) + "\n")
    effective = active_thresholds(saved)
    environment = [name for name, _ in LIMITS.values() if name in os.environ]
    if args.json:
        print(json.dumps(dict(saved=saved, effective=effective, environment=environment)))
        return
    print("Saved in tools/thresholds.json:", " ".join(f"{key}={saved[key]}" for key in LIMITS if key in saved) or "none")
    if environment:
        print("Environment variables set:", ", ".join(environment))
    print("Effective:", " ".join(f"{key}={value}" for key, value in effective.items()))


def inbox_state(limits):
    now, count, ages = dt.datetime.now(dt.timezone.utc), 0, []
    for path in [INBOX / "inbox.md", *INBOX.glob("purging-*-inbox.md")]:
        with contextlib.suppress(FileNotFoundError):
            for match in BRIEF.finditer(load(path)):
                count += 1
                with contextlib.suppress(ValueError):
                    ages.append((now - dt.datetime.strptime(match[1] or "", "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)).total_seconds() / 3600)
    oldest = max(ages, default=0)
    return count, oldest, count >= limits["briefs"] or oldest >= limits["hours"]


def stopped_imports():
    """List the batches claimed too long ago to be still in progress. Their briefs have already left the inbox."""
    limit, found = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=STALE_IMPORT_HOURS), []
    for path in sorted(INBOX.glob("importing-*.md")):
        with contextlib.suppress(ValueError):
            if dt.datetime.strptime(path.name.split("-")[1], "%Y%m%dT%H%MZ").replace(tzinfo=dt.timezone.utc) < limit:
                found.append(path)
    return found


def import_notice(limits):
    """Return what waits and whether someone should run claim, with the words that say why."""
    count, oldest, due = inbox_state(limits)
    stopped = len(stopped_imports())
    waiting = f"{count} briefs, oldest {oldest:.0f} h" + (f", stopped imports: {stopped}" if stopped else "")
    return count, oldest, due or stopped > 0, waiting


def belongs(match, project):
    return (match[3] or "").casefold() == project.casefold()


def find(args):
    started = time.perf_counter()
    lookup = synonym_lookup()
    terms = words(" ".join(args.terms), lookup)
    if not terms:
        die("Give at least one tool, error or subject word.")
    notes = load_readable_wiki()
    project, matched = current_project(notes, args.project)
    docs, hidden = documents(notes, project, args.all_projects, args.all_status, args.kind, args.domain)
    results, elsewhere = rank(docs, terms, args.limit, lookup), rank(hidden, terms, 99, lookup)
    pending = []
    for path, match, body in (() if args.domain or args.kind == "rules" else waiting_briefs()):
        if args.all_projects or belongs(match, project) or belongs(match, ALL):
            pending.append(dict(brief=match[0][3:], file=path.name, id=receipt_id(body) or "",
                                title="", keys="", claim="", text=RECEIPT.sub("", body)))
    briefs = [{"brief": b["brief"], "file": b["file"], "id": b["id"], "text": cut(b["text"], 220),
               "matched_words": b["matched"], "query_words": b["words"]} for b in rank(pending, terms, args.limit, lookup)]
    count, oldest, due, waiting = import_notice(active_thresholds(saved_thresholds()))
    before = time.perf_counter()
    release = newer_release()
    started += time.perf_counter() - before  # The statistics measure the search.
    # An import searches one domain or rules only. It continues no work.
    work = [note for note in open_work() if in_project(note, project, notes)] if not args.domain and args.kind != "rules" else []
    if args.json:
        fields = ("id", "kind", "title", "status", "confidence", "date", "projects", "claim", "when")
        output = json.dumps({"project": project, "results": [{**{k: r[k] for k in fields}, "matched_words": r["matched"], "query_words": r["words"],
                                                               **({"warnings": r["warnings"]} if r["warnings"] else {}),
                                                               **({"owner_said": r["owner_said"]} if said_on(r) else {}),
                                                               **({"confirmed": int(r["confirmed"])} if r.get("confirmed", "").isdigit() else {})} for r in results],
                             "hidden_in_other_projects": len(elsewhere), "briefs": briefs,
                             "inbox": {"briefs": count, "oldest_hours": round(oldest), "claim_due": due},
                             **({"work": [{"id": note.name, "title": work_title(note), "author": note.props.get("author"), "updated": note.props.get("updated")}
                                          for note in work]} if work else {}),
                             **({"update": {"available": release, "installed": VERSION}} if release else {})}, ensure_ascii=False)
    else:
        lines = []
        for r in results:
            held = f"held {r['confirmed']}x" if r.get("confirmed", "").isdigit() else ""
            partial = f"partial: {r['matched']} of {r['words']} words" if r["matched"] < r["words"] else ""
            facts = ", ".join(filter(None, (partial, r["status"], r["confidence"], said_on(r), held, r["date"], "; ".join(r["projects"]))))
            lines.append(f"{r['id']} {cut(r['title'], 130)} [{facts}]")
            lines.extend(f"  Warning: {warning}" for warning in r["warnings"])
            lines += [f"  {cut(r['claim'], 240)}", f"  When: {cut(r['when'], 150)}"]
        if not results:
            lines.append("No recorded note matches.")
        for b in briefs:
            receipt = " [" + b["id"] + "]" if b["id"] else ""
            partial = f" (partial: {b['matched_words']} of {b['query_words']} words)" if b["matched_words"] < b["query_words"] else ""
            lines.append(f"Waiting in {b['file']}: {b['brief']}{receipt}{partial}\n  {b['text']}")
        if elsewhere:
            lines.append(f"{len(elsewhere)} more in other projects (--all-projects).")
        if not matched and not args.all_projects:
            lines.append(f"No project page for {project!r}: shown are its waiting briefs and the notes for all projects. Another name: --project NAME.")
        if results:
            hint = " (missed translation? see --suggest and --language in the skill)" if (
                not args.all_projects and any(prompt_eligible(doc) for doc in results)) else ""
            lines.append("Open with: journal.py read ID" + hint)
        # Keep the notices visible even if a long search result is clipped.
        if work:
            lines.insert(0, open_work_line(work))
        if release:
            lines.insert(0, f"Update available: {release} (installed {VERSION}). Finish the task, then follow \"A new release\" in the journal skill.")
        if due:
            lines.insert(0, f"Import due: {waiting}. Run: journal.py claim")
        output = "\n".join(lines)
    size = emit(output, None if args.json else args.chars)
    record_usage("retry" if args.retry else "find", len(results) + len(briefs), size, started)


def journal_id_counts(notes):
    # A follow-up read resolves IDs across the whole wiki, including retired rules and uncited entries.
    ids = collections.Counter(short(note.name) for note in notes.values() if note.kind == "entries")
    ids.update(key for note in notes.values() if note.kind == "guidelines" for key, _, _ in rules(note))
    return ids


def unambiguous_source(source, ids):
    identity = short(source.name)
    return (re.fullmatch(r"JRN-[1-9][0-9]*", identity) is not None and source.name.startswith(identity + " ")
            and source.props.get("entry_id") == identity and ids[identity] == 1)


def approved_replacements(notes, today, ids):
    """Map exact source names to rules an agent can follow. Build once per read of Consolidated entries."""
    replacements = collections.defaultdict(list)
    for guide in notes.values():
        if guide.kind != "guidelines" or guide.props.get("status") not in ("Approved", "Per-rule"):
            continue
        for key, title, body, sources in eligible_rules(guide, notes):
            if rule_status(guide, key, title, body) != "Approved" or not re.search(r"^- Do: \S", body, re.M):
                continue
            if ids[key] != 1 or any(not unambiguous_source(source, ids) or expiry_issue(source, today) for source in sources):
                continue
            for source in sources:
                replacements[source.name].append(key)
    return replacements


def read(args):
    if args.language is not None and (not args.suggest or not LANGUAGE_CODE.fullmatch(args.language)):
        die("Use --language with --suggest and a two- or three-letter language code.")
    started = time.perf_counter()
    today = dt.date.today().isoformat()
    notes = load_readable_wiki()
    entries = {short(note.name): note for note in notes.values() if note.kind == "entries"}
    ruled = {rule: (note, title, body) for note in notes.values() if note.kind == "guidelines" for rule, title, body in rules(note)}
    replacements = None
    issues = relation_issues(notes, today)

    @functools.cache
    def id_counts():
        return journal_id_counts(notes)

    @functools.cache
    def successors():
        return replacement_index(notes)

    def rule_warnings(body):
        sources = [notes.get(name) for name in source_names(body)]
        warnings = expiry_warnings((source for source in sources if source), today)
        if not sources or any(source_problem(source) or not unambiguous_source(source, id_counts()) for source in sources):
            warnings.append("Missing or ineligible sources. Use this rule for review only. Run journal.py check.")
        return warnings

    parts = []
    read_ids = set()
    for key in args.ids:
        key = Path(key).stem.strip() if key.endswith(".md") else key.strip()
        rule = key.upper()
        if rule in ruled and not args.section:
            note, title, body = ruled[rule]
            read_ids.add(rule)
            status = rule_status(note, rule, title, body)
            warnings = "".join(f"Warning: {warning}\n" for warning in rule_warnings(body))
            body = re.sub(r"\[\[(JRN-\d+)[^\]]*\]\]", r"\1", body)
            scope = f"- Scope: {note.props['scope']}\n" if note.props.get("scope") else ""
            parts.append(f"{rule} {title} [{status}, {note.name}]\n{warnings}{scope}{body}")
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
        facts = [props.get("status"), props.get("confidence"), said_on(props), entry_date(props), "; ".join(as_list(props.get("projects")))]
        facts += [f"tools {', '.join(as_list(props['tools']))}"] if props.get("tools") else []
        head = f"{short(note.name)} {props.get('title', '')} [{', '.join(filter(None, facts))}]"
        if note.kind == "entries":
            read_ids.add(short(note.name))
            warnings = expiry_warnings([note], today) + issues.get(note.name, [])
            head += "".join(f"\nWarning: {warning}" for warning in warnings)
            for field, label in RELATIONS.items():
                keys = [key for key in as_list(props.get(field)) if key in entries and covers(entries[key], audience(props))]
                if keys:
                    head += f"\n{label}: {', '.join(keys)}"
        elif note.kind == "guidelines":
            for rule_id, _, body in rules(note):
                if rule_id == rule or "Rules" in wanted:
                    head += "".join(f"\nWarning: {rule_id} {warning}" for warning in rule_warnings(body))
        if props.get("status") == "Consolidated":
            if replacements is None:
                replacements = approved_replacements(notes, today, id_counts())
            replaced = replacements.get(note.name)
            if replaced:
                head += f"\nConsolidated: follow {', '.join(replaced)} instead."
            else:
                head += "\nConsolidated: history only. No rule is ready to follow. Recheck the evidence."
        elif props.get("status") == "Superseded":
            chain = replacement_chain(note, today, issues, *successors())
            head += "\nSuperseded: history only. " + (f"Replacement: {chain}." if chain else "Recheck the evidence.")
        parts.append(head + "".join(f"\n## {h}\n{content[h]}" for h in wanted if h in content))
    output = "\n\n".join(parts)
    if args.suggest and read_ids and not args.section:
        suggest_pairs(notes, read_ids, args.suggest, (args.language or "").lower())
    size = emit(output, args.chars)
    record_usage("read", len(args.ids), size, started)
    if not args.uncounted:
        record_note_use("opened", sorted(read_ids))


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
    body = sys.stdin.read().replace("\r\n", "\n").replace("\r", "\n").strip()
    problems = []
    labels = ("What happened", "What to do next time", "Evidence")
    fields = re.split(r"(?m)^(What happened|What to do next time|Command|Evidence|Applied):", body)
    if "Command" in fields[1::2]:
        labels += ("Command",)
        if "Evidence" in fields[1::2] and fields[1::2].index("Command") > fields[1::2].index("Evidence"):
            problems.append("put 'Command:' before 'Evidence:'")
    for label in labels:
        values = [value.strip() for key, value in zip(fields[1::2], fields[2::2]) if key == label]
        if not values or not values[0]:
            problems.append(f"missing '{label}:'")
        elif len(values) > 1:
            problems.append(f"duplicate '{label}:'")
    if BRIEF.search(body):
        problems.append("the body holds a brief header; add one brief per call")
    if re.search(r"(?im)^\s*Brief ID\s*:", body):
        problems.append("a Brief ID is assigned by add")
    if re.search(r"(?im)^\s*Owner said\s*:\s*\d", body):
        problems.append("the date of an owner's correction is written by add --correction")
    if args.correction and args.project.strip().casefold() == ALL.casefold():
        problems.append("a correction belongs to one project until it is verified; name the project where the owner made it")
    if re.search(r"(?im)^\s*Derived from\s*:", body):
        problems.append("use --derived-from to record source versions")
    if args.derived_from and (args.type != "Research" or args.correction):
        problems.append("use --derived-from only for a Research brief without --correction")
    if re.search(r"(?im)^\s*Grounding\s*:", body):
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
    receipt = os.urandom(16).hex()
    trailer = f"\nBrief ID: {receipt}\nSuggested type: {args.type}\nDate: {args.date or dt.date.today()}\n" + (f"Model: {args.model}\n" if args.model else "")
    trailer += f"Owner said: {dt.date.today()}\n" if args.correction else ""
    with locked():
        if args.derived_from:
            notes = load_wiki(("entries", "guidelines", "projects"))
            scope = current_project(notes, project)[0]
            versions, _ = prepare_relations(notes, dict(projects=[scope], entry_type="Research", derived_from=args.derived_from))
            trailer += "Derived from: " + " ".join(versions) + "\n"
        limits = active_thresholds(saved_thresholds())
        restore_briefs()
        append(INBOX / "inbox.md", f"\n{header}\n{body}{trailer}")
        count, oldest, due, _ = import_notice(limits)
    print(f"Added. {count} briefs waiting, oldest {oldest:.0f} h." + (" Import due: journal.py claim" if due else ""))
    print(f"Brief ID: {receipt}")


def free_batches():
    """Yield names that no open, decided or archived batch uses."""
    import random

    now = dt.datetime.now(dt.timezone.utc)
    while True:
        path = INBOX / f"importing-{now:%Y%m%dT%H%MZ}-{random.randrange(10**6):06d}.md"
        if not path.exists() and not decision_file(path).exists() and not archive_file(path).exists():
            yield path


def claim_one(receipt, opened):
    """Move one brief into its own batch. A crash can leave it in both places, never in neither."""
    def selected(_, body):
        return receipt_id(body) == receipt

    def holds(path):
        return any(selected(*brief) for brief in split_briefs(load(path))[1])

    inbox = INBOX / "inbox.md"
    waiting = [brief for brief in split_briefs(load(inbox))[1] if selected(*brief)] if inbox.exists() else []
    text = "".join(header[0] + body for header, body in waiting)
    batch = next((path for path in opened if holds(path)), None)
    # The same text in both places is a claim that stopped halfway. A brief added since then changes the blank lines after it.
    if batch and not (text and load(batch).strip() == text.strip()):
        die(f"Already claimed: {batch.name}. Another import may be working on it. "
            f"Plain claim takes over an import older than {STALE_IMPORT_HOURS} h.")
    if not waiting:
        done = next((path for path in sorted(ARCHIVE.glob("*.md")) if holds(path)), None)
        die(f"Already imported: raw/briefs/{done.name}." if done else "No waiting brief has this ID.")
    if not batch:
        batch = next(free_batches())
        write(batch, text)
    old = drop_briefs(inbox, selected)
    if old:
        old[1].close()
    return batch


def claim_due(limits, force):
    """Take over the imports that stopped, then the whole inbox when an import is due."""
    free, claimed = free_batches(), []
    for path in stopped_imports():
        with contextlib.suppress(FileNotFoundError):
            target = next(free)
            os.rename(inside(path), target)
            claimed.append(target)
    count, oldest, due = inbox_state(limits)
    if due or (force and count):
        target = next(free)
        with contextlib.suppress(FileNotFoundError):
            os.rename(inside(INBOX / "inbox.md"), target)
            claimed.append(target)
            # The index links to the inbox, so leave an empty one. A shell may have created it already: append, never replace.
            head = split_briefs(load(target))[0].strip() or "# Inbox"
            if not (INBOX / "inbox.md").exists():
                append(INBOX / "inbox.md", head + "\n")
    return claimed, count, oldest


def claim(args):
    with locked():
        limits = active_thresholds(saved_thresholds())
        restore_briefs()
        opened = sorted(INBOX.glob("importing-*.md"))
        for path in opened:
            if decision_file(path).exists():
                die(f"Interrupted archive. Check decisions {path.name}, then run archive {path.name} --resume.")
        if args.receipt:
            print(f"claimed {claim_one(args.receipt, opened)}")
            return
        claimed, count, oldest = claim_due(limits, args.force)
    print("\n".join(f"claimed {path}" for path in claimed) or
          f"Nothing to claim: {count} briefs, oldest {oldest:.0f} h. An import is due at "
          f"{limits['briefs']} briefs or {limits['hours']} h; --force claims them now.")


def archive_file(batch):
    return inside(ARCHIVE / batch.name.replace("importing-", "briefs-", 1))


def decision_file(batch):
    return inside(DECISIONS / re.sub(r"^(?:importing|briefs)-", "decisions-", batch.name))


def original(pair):
    header, body = pair
    return (header[0] + body).strip()


def decision_template(pairs):
    return [dict(position=n, id=receipt_id(body), action="unknown", entries=[], reason="")
            for n, (_, body) in enumerate(pairs, 1)]


def validate_decisions(rows, pairs, *, recorded=False):
    """Keep the original positions after a confirmed purge removes part of a mixed batch."""
    if not isinstance(rows, list) or len(rows) != len(pairs) or not pairs:
        raise ValueError("Expected one decision per brief, in order.")
    previous = 0
    for row, expected in zip(rows, decision_template(pairs)):
        if not isinstance(row, dict) or row.keys() != expected.keys():
            raise ValueError("Use the fields from decisions --json.")
        pos, action, entries, reason = (row[k] for k in ("position", "action", "entries", "reason"))
        if (type(pos) is not int or pos <= previous or (not recorded and pos != expected["position"])
                or row["id"] != expected["id"] or row["id"] == ""):
            raise ValueError(f"Check the position and receipt at row {expected['position']}.")
        previous = pos
        if action not in ("new", "group", "update", "drop", "defer"):
            raise ValueError(f"Unknown decision at position {pos}.")
        if (not isinstance(reason, str) or not reason.strip() or len(reason) > 400
                or len(reason.splitlines()) != 1 or not reason.isprintable() or SECRETS.search(reason)):
            raise ValueError(f"Give a short, single-line reason without credentials at position {pos}.")
        if (not isinstance(entries, list) or bool(entries) != (action in ("new", "group", "update"))
                or not all(isinstance(k, str) and re.fullmatch(r"JRN-[0-9]+", k) for k in entries)
                or len(set(entries)) != len(entries)):
            raise ValueError(f"Check the related entry IDs at position {pos}.")


def validate_targets(rows, pairs):
    known = {short(p.stem) for p in (WIKI / "entries").glob("JRN-*.md")}
    sources = {}
    for row, pair in zip(rows, pairs):
        for key in row["entries"]:
            raw = inside(RAW / f"{key}.md")
            if key not in known or not raw.is_file():
                raise ValueError(f"Missing destination {key}.")
            if row["action"] in ("new", "group"):
                if key not in sources:
                    sources[key] = [original(b) for b in split_briefs(load(raw))[1]]
                if original(pair) not in sources[key] or (len(sources[key]) > 1) != (row["action"] == "group"):
                    raise ValueError(f"Check the original copy and grouping in {key}.")


def decision_text(rows, pairs):
    lines = ["# Import decisions", ""]
    for row, pair in zip(rows, pairs):
        digest = hashlib.sha256(original(pair).encode("utf-8", "surrogateescape")).hexdigest()
        lines.append("- " + json.dumps(dict(row, source=digest), ensure_ascii=False))
    return "\n".join(lines) + "\n"


def saved_decisions(text, pairs):
    rows = [json.loads(line[2:]) for line in text.splitlines() if line.startswith("- ")]
    for row in rows:
        if isinstance(row, dict):
            row.pop("source", None)
    validate_decisions(rows, pairs, recorded=True)
    if decision_text(rows, pairs) != text:
        raise ValueError("The decisions or original briefs changed.")
    return rows


def decisions(args):
    name = Path(args.file).name
    claimed = name.startswith("importing-")
    batch = inside((INBOX if claimed else ARCHIVE) / name)
    if not name.startswith(("importing-", "briefs-")) or not name.endswith(".md") or not batch.is_file():
        die("Name a claimed or archived batch.")
    with locked(read_only=True):
        pairs = split_briefs(load(batch))[1]
        path = decision_file(batch)
        try:
            rows = saved_decisions(load(path), pairs) if path.exists() else decision_template(pairs)
        except ValueError as error:
            die(f"Invalid decisions: {error}")
    if args.json:
        print(hide(json.dumps(rows, ensure_ascii=False)))
    else:
        for row in rows:
            print(hide(f"{row['position']}. {row['action']} {', '.join(row['entries'])} {row['reason']}".rstrip()))


def archive(args):
    """Keep the briefs of a finished import in raw/, also those that only updated a note or were dropped."""
    source = INBOX / Path(args.file).name
    target = archive_file(source)
    supplied = sys.stdin.read() if args.decisions else None
    with locked():
        if not source.name.startswith("importing-") or not source.name.endswith(".md") or not inside(source).is_file():
            die(f"Refused: {source.name} is not a claimed file of the inbox.")
        text = load(source)
        if SECRETS.search(text):
            die(f"Refused: {source.name} holds text that looks like a credential. Remove the value from the file, then repeat.", 3)
        record = decision_file(target)
        if target.exists():
            die(f"Refused: {target.name} exists.")
        if supplied is not None or args.resume:
            pairs = split_briefs(text)[1]
            try:
                rows = saved_decisions(load(record), pairs) if args.resume else json.loads(supplied)
                validate_decisions(rows, pairs)
                validate_targets(rows, pairs)
            except ValueError as error:
                die(f"Refused: {error}")
            report = decision_text(rows, pairs)
            if record.exists() and load(record) != report:
                die("A different decision record exists. Check the interrupted import.")
            inside(DECISIONS).mkdir(parents=True, exist_ok=True)
            if not record.exists():
                write(record, report)
            deferred = collections.Counter(original(pair) for row, pair in zip(rows, pairs) if row["action"] == "defer")
            if deferred:
                inbox = inside(INBOX / "inbox.md")
                if inbox.exists():
                    deferred.subtract(original(pair) for pair in split_briefs(load(inbox))[1])
                for brief in deferred.elements():
                    append(inbox, "\n" + brief + "\n")
        elif record.exists():
            die("Resume this import with --resume.")
        inside(ARCHIVE).mkdir(parents=True, exist_ok=True)
        os.rename(source, target)
    if supplied is None and not args.resume:
        print("No keeper decisions supplied. Outcomes remain unknown.")
    print(f"Archived. Link it in the line of wiki/log.md: [[{target.stem}]]")


# ---------- links, diagrams, index ----------

LINK = re.compile(r"^- (?:([^\[\]]+?): )?\[\[([^\]|#]+)\]\](.*)$")
HUBS = ("domains", "topics", "projects")
EDGE = {"Raw source": "source", "Domain": "domain", "Topic": "topic", "Project": "project", "Related": "related",
        "Consolidated into": "consolidated into", "Also consolidated into": "consolidated into",
        "Source": "source", "Absorbed entry": "absorbs"}


def note_links(text):
    return [(m[1] or "", m[2].split("/")[-1], m[3]) for m in map(LINK.match, sections(text).get("Links", "").splitlines()) if m]


class LinkList:
    """The links of one note, in order. A hub holds thousands: find a target and its place without reading them all."""

    def __init__(self, note):
        self.rows = note_links(note.text)
        self.targets = {target for _, target, _ in self.rows}
        self.is_hub = note.kind in HUBS
        # The highest entry number up to each row. It never falls, so a binary search finds the first higher number.
        self.highest = list(itertools.accumulate((number(target) for _, target, _ in self.rows), max)) if self.is_hub else []

    def __contains__(self, target):
        return target in self.targets

    def __iter__(self):
        return iter(self.rows)

    def add(self, label, target):
        """Hubs list entries by number. Other links go to the end."""
        position, value = len(self.rows), number(target)
        if self.is_hub:
            if target.startswith("JRN-"):
                position = bisect.bisect_right(self.highest, value)
            self.highest.insert(position, max(value, self.highest[position - 1] if position else value))
        self.rows.insert(position, (label, target, ""))
        self.targets.add(target)


def edge(label, target):
    if label in RELATIONS.values():
        return label.casefold()
    if label in EDGE:
        return EDGE[label]
    if label.startswith(("Main page", "Second page")):
        return label[:label.index(" page") + 5].casefold()
    return "guideline" if target.startswith("Guideline") else "entry"


def diagram(name, links):
    def quote(value):
        return value.replace('"', "#quot;")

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
    links = {name: LinkList(note) for name, note in notes.items()}

    def put(name, label, target):
        if target not in links[name]:
            links[name].add(label, target)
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
            for _, _, body in rules(note):
                for target in source_names(body):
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
            elif kinds == ("guidelines", "entries") and name not in links[target]:
                if notes[target].props.get("status") == "Consolidated":
                    put(target, "Also consolidated into", name)
                else:
                    problems.append(("unfinished-consolidation", f"{short(target)} is cited by {name} but is {notes[target].props.get('status')}"))
            elif kinds == ("guidelines", "domains"):
                put(target, "", name)
            elif kinds[0] in HUBS and kinds[1] == "entries" and name not in links[target]:
                problems.append(("extra-hub-link", f"{name} lists {short(target)}, which does not name it"))
    for name in changed:
        set_links(notes[name], links[name].rows)
    for name, note in notes.items():
        targets = [short(target).replace('"', "#quot;") for _, target, _ in links[name]]
        shown = drawn(note.text)
        if name not in changed and (len(shown) != min(40, len(targets)) or not set(shown) <= set(targets)):
            set_links(note, links[name].rows)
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


def wiki_texts(notes, names, before, index):
    """What write_together needs to save these notes, and the index if it changed."""
    texts = {notes[name].path: notes[name].text for name in sorted(names)}
    return {**texts, WIKI / "index.md": index} if index != before else texts


def links_command(args):
    with locked() if args.write else contextlib.nullcontext():
        notes = load_wiki()
        before = load(WIKI / "index.md")
        changed, index, problems = sync(notes, before)
        if args.write:
            write_together(wiki_texts(notes, changed, before, index))
    print(f"{'Updated' if args.write else 'To update'}: {len(changed)} notes, index {'changed' if index != before else 'unchanged'}.")
    for name in sorted(changed)[:args.show]:
        print(f"  {cut(name, 100)}")
    for kind, message in problems[:args.show]:
        print(f"{kind}: {message}")


def hub_page(label, name):
    page = f"{label} — {name}"
    path = inside(WIKI / f"{label.lower()}s" / f"{page}.md")
    summary = f"Entries about {name}."
    return Note(path, f"---\ntype: {label.lower()}\ntitle: {json.dumps(page, ensure_ascii=False)}\nsummary: {json.dumps(summary, ensure_ascii=False)}\n---\n# {page}\n\n{summary}\n\n## Links\n\n## Diagram\n")


def domain_table():
    """Locate the owner's table. Preserve every existing line, including its line ending."""
    path = inside(VAULT / "SCHEMA.md")
    with path.open(encoding="utf-8", errors="surrogateescape", newline="") as stream:
        lines = stream.readlines()
    header = ["Domain", "Rule ID prefix", "Scope", "Topics"]
    problem = "Check the four-column table under 'Domains and topics' in SCHEMA.md."

    def cells(line):
        return [s.strip() for s in line.strip().removeprefix("|").removesuffix("|").split("|")]

    starts = [i for i, line in enumerate(lines) if line.strip() == "## Domains and topics"]
    if len(starts) != 1:
        die(problem)
    start = starts[0] + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    headers = [i for i in range(start, end) if cells(lines[i]) == header]
    if len(headers) != 1 or headers[0] + 1 >= end:
        die(problem)
    pos = headers[0] + 1
    separator = cells(lines[pos])
    if len(separator) != 4 or not all(re.fullmatch(r":?-+:?", s) for s in separator):
        die(problem)
    pos += 1
    rows = {}
    while pos < end and lines[pos].strip():
        row = cells(lines[pos])
        if len(row) != 4 or not row[0] or not row[1] or folded(row[0]) in rows:
            die(problem)
        rows[folded(row[0])] = row
        pos += 1
    return path, lines, pos, rows


def register_domain(args):
    """The keeper chooses the subject. Serialize its registration with other imports."""
    name = args.name
    fields = [name, args.scope, *args.topics]
    if (UNFIT.search(name) or name != " ".join(name.split()) or
            any(UNFIT.search(t) or "," in t for t in args.topics) or
            any(s != s.strip() or re.search(rf"[|<>{CONTROL}]", s) or SECRETS.search(s) for s in fields)):
        die("Invalid domain name, scope or topic. Use plain text on one line per field.")
    with locked():
        path, lines, pos, rows = domain_table()
        row = rows.get(folded(name))
        proposed = [name, args.prefix, args.scope, ", ".join(dict.fromkeys(args.topics))]
        if row:
            if row[0] != name or (any(proposed[1:]) and row != proposed):
                die(f"Domain already registered as {row[0]!r}. Use its exact name and existing row in SCHEMA.md.")
        elif not re.fullmatch("[A-Z]{3,4}", args.prefix) or not args.scope or not args.topics:
            die("A new domain needs --prefix (3 or 4 capital letters), --scope and --topics.")
        notes = load_wiki()
        page = f"Domain — {name}"
        if any(folded(n) == folded(page) and n != page for n in notes):
            die("Use the existing domain page's exact spelling.")
        if not row:
            used = {"WRK", *(r[1].upper() for r in rows.values())}  # WRK-1 is a piece of work.
            used.update(key.split("-")[0] for guide in notes.values() if guide.kind == "guidelines"
                        for key, _, _ in rules(guide))
            if args.prefix in used:
                die("Rule prefix already in use. Choose another prefix.")
            newline = "\r\n" if lines[pos - 1].endswith("\r\n") else "\n"
            if not lines[pos - 1].endswith("\n"):
                lines[pos - 1] += newline
            lines.insert(pos, "| " + " | ".join(proposed) + " |" + newline)
        hub = None
        if page not in notes:
            hub = notes[page] = hub_page("Domain", name)
            if hub.path.exists():
                die("The domain path is already occupied. Check the existing page.")
            set_links(hub, [])
            index = inside(WIKI / "index.md")
            _, updated, problems = sync(notes, load(index))
            if any(kind == "index" for kind, _ in problems):
                die("Cannot add a domain to the index. Run check.")
        table = {} if row else {path: "".join(lines)}
        write_together({**table, hub.path: hub.text, index: updated} if hub else table)
    print(f"{'Reused' if row else 'Registered'} domain {name} ({(row or proposed)[1]}).")


def claimed_evidence(briefs):
    """Check a traced original and look up owner corrections before trusting the keeper's copy."""
    receipts = {receipt_id(brief) for brief in briefs} - {None, ""}
    found = {}
    for path in INBOX.glob("importing-*.md") if receipts else ():
        for header, body in split_briefs(load(path))[1]:
            if receipt_id(body) not in receipts:
                continue
            if "\nDerived from: " in body and [original((header, body))] != [brief.strip() for brief in briefs]:
                die("Entry refused: import the original traced brief separately and in full.")
            said = re.search(r"(?m)^Owner said: (\d{4}-\d{2}-\d{2})$", body)
            if said and header[3] and valid_date(said[1]):
                found[header[3]] = max(said[1], found.get(header[3], ""))
    return found


ENTRY_LISTS = ("topics", "projects", "briefs", "related", "tools", "models", *RELATIONS)
ENTRY_SECTIONS = {"what_to_do": "What to do", "what_happened": "What happened", "context": "Context",
                  "evidence": "Evidence", "history": "History"}
ENTRY_NEEDED = ("title", "summary", "keywords", "applies_when", "entry_type", "author", "date", "confidence",
                "topics", "projects", "briefs", *ENTRY_SECTIONS)


def check_entry(data, needed):
    """Refuse a draft on its own values, before the journal is locked. The keeper reads the first problem only."""
    if not isinstance(data, dict):
        die("Entry refused: send one JSON object with the fields of one entry.")
    missing = [key for key in needed if not data.get(key) or not str(data[key]).strip()]
    if missing:
        die("Entry refused: missing " + ", ".join(missing) + ".")
    if data["entry_type"] not in TYPES or data["confidence"] not in CONFIDENCES:
        die("Entry refused: unknown entry_type or confidence.")
    wrong = [key for key in ENTRY_LISTS if key in data and not isinstance(data[key], list)]
    texts = [item for key, value in data.items()
             for item in (value if key in ENTRY_LISTS and isinstance(value, list) else [value])]
    if wrong or not all(isinstance(item, str) for item in texts):
        die(f"Entry refused: {', '.join(ENTRY_LISTS)} are lists of strings, and every other value is a string.")
    dates = [data[key] for key in ("date", "checked") if data.get(key)]
    if not re.fullmatch(AUTHOR, data["author"]) or not all(map(valid_date, dates)):
        die("Entry refused: author is one capitalised word, such as Claude, Codex, Copilot or Owner, and dates are YYYY-MM-DD.")
    if "valid_until" in data and not valid_date(data["valid_until"]):
        die("Entry refused: valid_until must be a calendar date in YYYY-MM-DD format.")
    if "owner_said" in data:
        die("Entry refused: owner_said is copied from a claimed brief that add --correction recorded.")
    if not all(len(item) <= 60 and re.fullmatch(NAME_OF_MODEL, item) for item in data.get("models", [])):
        die("Entry refused: models are names of models in letters, digits and . _ : / + -, at most 60 characters each.")
    if any(UNFIT.search(item) for item in [*as_list(data.get("domain")), *data["topics"], *data["projects"]]):
        die(f"Entry refused: a domain, topic or project name {UNFIT_TEXT}")
    if re.search(f"[{CONTROL}]", " ".join(data["title"].split())):
        die("Entry refused: the title holds a control character.")
    if any(SECRETS.search(item) for item in texts):
        die("Entry refused: it holds text that looks like a credential.", 3)
    if not all(BRIEF.match(brief) for brief in data["briefs"]):
        die("Entry refused: briefs must be a list of complete briefs, header line included.")


def check_registered_domain(name):
    _, _, _, rows = domain_table()
    row = rows.get(folded(name))
    if not row or name != row[0]:
        die("Use the exact domain name in SCHEMA.md. Register a missing subject with journal.py domain.")


def ensure_hubs(notes, data, create):
    """The domain and each topic and project need a page. Add a missing one only when the keeper asked for it."""
    for label, names in (("Domain", as_list(data.get("domain"))), ("Topic", data["topics"]), ("Project", data["projects"])):
        for value in names:
            page = f"{label} — {value}"
            if page in notes:
                continue
            twin = next((name for name in notes if name.casefold() == page.casefold()), None)
            if twin:
                die(f"Entry refused: the page is named {twin!r}. Use that spelling.")
            if not create:
                die(f"Entry refused: no page {page!r}. Check the name, or repeat with --create-hubs.")
            notes[page] = hub_page(label, value)


def correction_date(notes, data):
    """The latest day of the owner's corrections in these briefs, or "". Until Verified, the entry stays in their projects."""
    said = claimed_evidence(data["briefs"])
    if said and data["confidence"] != "Verified":
        own = {current_project(notes, name)[0] for name in said}
        if {name.casefold() for name in data["projects"]} - {name.casefold() for name in own}:
            die(f"Entry refused: until this correction is Verified, list {', '.join(sorted(own))} only under projects.")
    return max(said.values(), default="")


def related_names(notes, keys):
    found = []
    for key in keys:
        target = next((name for name in notes if short(name) == key and notes[name].kind == "entries"), None)
        if not target:
            die(f"Entry refused: related note {key} does not exist.")
        found.append(target)
    return found


def entry_name(key, title):
    """The file name without its extension. An editor adds a suffix to its temporary file, and a name holds 255 bytes."""
    safe = re.sub(r"\s+", " ", re.sub(r"[\\/:#^\[\]|]", " - ", title)).strip(" .")
    while len(f"{key} {safe}.md".encode()) > 200:
        safe = safe[:-1].rstrip(" .")
    return f"{key} {safe}"


def quoted(text):
    return json.dumps(text, ensure_ascii=False)


def entry_text(key, title, data, said):
    """Write the frontmatter and the sections. The links and the diagram come later, from the frontmatter."""
    def plain(item):
        return item if re.fullmatch(r"[A-Za-z][\w .@/+()-]*[\w)]", item) else quoted(item)

    front = ["type: entry", f"entry_id: {key}", f"title: {quoted(title)}", "status: Current"]
    front += [f"{field}: {data[field]}" for field in ("confidence", "entry_type", "author", "date")]
    if data.get("domain"):
        front.append(f"domain: {plain(data['domain'])}")
    for field in ("topics", "projects", "tools", "models", *RELATIONS, "source_versions"):
        if data.get(field):
            front += [f"{field}:", *(f"  - {plain(item)}" for item in data[field])]
    front += [f"{field}: {data[field]}" for field in ("checked", "valid_until") if data.get(field)]
    if said:
        front.append(f"owner_said: {said}")
    front += [f"{field}: {quoted(' '.join(data[field].split()))}" for field in ("summary", "keywords", "applies_when")]
    front.append(f'raw: "[[{key}]]"')
    body = "".join(f"\n## {heading}\n{data[field].strip()}\n" for field, heading in ENTRY_SECTIONS.items())
    return "---\n" + "\n".join(front) + f"\n---\n\n# {title}\n{body}\n## Links\n\n## Diagram\n"


def raw_text(key, data):
    """Keep the briefs as they were recorded. The entry can be rewritten, this note cannot."""
    headers = "\n".join(f"  - {quoted(brief.splitlines()[0][3:])}" for brief in data["briefs"])
    briefs = "\n\n".join(brief.strip() for brief in data["briefs"])
    return f"---\ntype: raw\nentry_id: {key}\nauthor: {data['author']}\ndate: {data['date']}\nbriefs:\n{headers}\n---\n\n{briefs}\n"


def new(args):
    """Create one entry from JSON on stdin: raw note, wiki note, links, hubs, index."""
    try:
        data = json.load(sys.stdin)
    except ValueError as error:
        die(f"Entry refused: not valid JSON ({error}).")
    check_entry(data, (*ENTRY_NEEDED, "domain") if args.require_domain else ENTRY_NEEDED)
    title = " ".join(data["title"].split())
    with locked() as lock:
        if args.require_domain:
            check_registered_domain(data["domain"])
        notes = load_wiki()
        ensure_hubs(notes, data, args.create_hubs)
        said = correction_date(notes, data)
        targets = import_relations(notes, data)
        related = related_names(notes, data.get("related", []))
        if set(related).intersection(n.name for _, n in targets):
            die("Entry refused: keep a typed relation out of related.")
        retired = set()
        for label, target in targets:
            if label == "Supersedes":
                head, body = split_note(target.text)
                target.refresh(re.sub(r"^status:.*$", "status: Superseded", head, count=1, flags=re.M) + body)
                retired.add(target.name)
        key = f"JRN-{highest(lock) + 1}"
        name = entry_name(key, title)
        note = notes[name] = Note(inside(WIKI / "entries" / f"{name}.md"), entry_text(key, title, data, said))
        if retired and supported_by_notes(data) and name in relation_issues(notes, dt.date.today().isoformat()):
            die("Entry refused: the replacement would invalidate its own evidence.")
        links = [*expected_links(note), *(("Related", target) for target in related)]
        # A backlink must not put a private conclusion on a shared source.
        links.extend((label, target.name) for label, target in targets if audience(target.props) == audience(data))
        set_links(note, [(label, target, "") for label, target in links])
        before = load(WIKI / "index.md")
        changed, index, _ = sync(notes, before)
        changed |= retired | {item for item, page in notes.items() if not page.path.exists()}
        remember(lock, number(key))
        # The entry comes before the hubs that point to it.
        write_together({RAW / f"{key}.md": raw_text(key, data), note.path: note.text, **wiki_texts(notes, changed, before, index)})
    print(f"Created {name}")


def home(note):
    """The guideline page that an entry names as the one that absorbed it."""
    return re.sub(r"^\[\[|\]\]$", "", note.props.get("consolidated_into") or "")


def citations(guide, retired=False):
    """The full entry names cited in the source lines of the page."""
    return {name for _, title, body in rules(guide) if retired or "(Retired" not in title for name in source_names(body)}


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
            if source_problem(note):
                die(f"Refused: {key} must be Verified or Observed and apply to All projects.")
            if expiry_issue(note, dt.date.today().isoformat()):
                die(f"Refused: recheck {key} and its valid_until before consolidation.")
            if note.name not in cited:
                die(f"Refused: no active rule of {args.into} cites {key}.")
            old = notes.get(home(note)) if note.props["status"] == "Consolidated" else None
            if old and (old is guide or note.name in citations(old, retired=True)):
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
        write_together(wiki_texts(notes, changed | moved | {note.name for note in chosen}, before, index))
    print("\n".join([*stay, f"Consolidated {len(chosen)} entries into {args.into}."]))


# ---------- check ----------

def check(args):
    with locked():  # A writer that is half done would look like an error.
        inspect(args)


def entry_problems(note, notes):
    """Compare the fields of one entry with the schema and with the notes that it names."""
    props, key = note.props, short(note.name)
    for field in REQUIRED:
        if not props.get(field):
            yield "missing-field", f"{key}: {field}"
    if props.get("entry_id") != key:
        yield "wrong-id", f"{key}: entry_id is {props.get('entry_id')}"
    if props.get("confidence") not in CONFIDENCES:
        yield "bad-confidence", key
    if props.get("status") not in STATUSES:
        yield "bad-status", f"{key}: {props.get('status')}"
    if props.get("status") == "Consolidated":
        if not props.get("consolidated_into"):
            yield "missing-field", f"{key}: consolidated_into"
        elif home(note) in notes and note.name not in citations(notes[home(note)], retired=True):
            yield "moved-rule", f"{key}: no rule of {home(note)} cites it. Run consolidate with the page that does"
    if not (RAW / f"{key}.md").is_file():
        yield "missing-raw", key
    if not props.get("domain"):
        yield "no-domain", key
    if "confirmed" in props and not re.fullmatch(r"[1-9]\d{0,3}", str(props["confirmed"])):
        yield "bad-confirmed", f"{key}: confirmed is a whole number from 1, or absent"
    for field in ("checked", "valid_until", "owner_said"):
        if field in props and not valid_date(props[field]):
            yield "bad-date", f"{key}: {field} must be YYYY-MM-DD"


def repeated_entries(entries):
    """Two entries with the same number, or with the same text apart from the parts that the tool or the history adds."""
    seen = {}
    for note in entries:
        seen.setdefault(short(note.name), []).append(note.name)
        body = "".join(text for heading, text in blocks(note.text) if heading not in ("", "History", "Links", "Diagram"))
        seen.setdefault(hashlib.sha256(" ".join(body.split()).encode("utf-8", "surrogateescape")).hexdigest(), []).append(note.name)
    for names in seen.values():
        if len(names) > 1:
            yield "duplicate", ", ".join(map(short, names))


def number_problems(entries, numbers):
    """A raw note without its entry, and a rule whose number is already taken."""
    known = {short(note.name) for note in entries}
    for path in RAW.glob("*.md"):
        if path.stem not in known:
            yield "orphan-raw", path.stem
    for rule, total in collections.Counter(numbers).items():
        if rule in known:
            yield "ambiguous-id", rule
        if total > 1:
            yield "duplicate-rule", rule


def guide_problems(guide, notes):
    """The saved approvals of a guideline, then the parts and the sources of its rules. A retired rule needs only real sources."""
    if guide.props.get("status") == "Per-rule":
        approved_versions(guide)
        if guide.bad_approvals:
            yield "bad-approvals", guide.name
    elif guide.props.get("status") == "Approved" and APPROVALS in sections(guide.text):
        yield "bad-approvals", f"{guide.name}: restore status Per-rule"
    for rule, title, body in rules(guide):
        active, cited = "(Retired" not in title, source_names(body)
        missing = [part for part in ("Do", "Why", "Check", "Source") if not re.search(rf"^- {part}s?:", body, re.M)]
        if missing and active:
            yield "incomplete-rule", f"{rule}: {', '.join(missing)}"
        if not cited and active:
            yield "missing-source", f"{rule} has no linked entry"
        for target in cited:
            issue = source_problem(notes.get(target))
            if issue and (issue == "missing-source" or active):
                yield issue, f"{rule} cites {cut(target, 80)}"


def decision_problems():
    """The saved decisions of an import must match its archived briefs."""
    for path in DECISIONS.glob("decisions-*.md"):
        batch = ARCHIVE / path.name.replace("decisions-", "briefs-", 1)
        try:
            saved_decisions(load(path), split_briefs(load(batch))[1])
        except (ValueError, FileNotFoundError):
            yield "bad-decisions", path.name


def file_problems(loaded, unreadable):
    """Read every note and brief, also those that are not in the wiki. Do not report an unreadable note twice."""
    for path in [*VAULT.glob("wiki/**/*.md"), *VAULT.glob("raw/**/*.md"), *INBOX.glob("*.md"), *WORK.glob("*.md")]:
        try:
            text = loaded[path] if path in loaded else load(path)
        except OSError as error:
            problem = f"{path.relative_to(VAULT).as_posix()}: {error.strerror}"
            if problem not in unreadable:
                yield "unreadable", problem
            continue
        if SECRETS.search(text):
            yield "possible-secret", str(path.relative_to(VAULT))
        if not path.name.startswith(".") and re.search(r"[\udc80-\udcff]", text):
            yield "not-utf-8", str(path.relative_to(VAULT))


def inspect(args):
    """Collect the problems of the notes, the rules, the files and the links. Print them by kind, in the order found."""
    unreadable = []
    notes = load_wiki(skipped=unreadable)
    index = load(WIKI / "index.md")
    found = [("unreadable", path) for path in unreadable]
    try:
        read_threshold_file()
    except (ValueError, OSError):
        found.append(("invalid-thresholds", "tools/thresholds.json"))
    try:
        read_update_file()
    except (ValueError, OSError):
        found.append(("invalid-update", "tools/update.json"))
    entries, guides = ([note for note in notes.values() if note.kind == kind] for kind in ("entries", "guidelines"))
    numbers = [rule for guide in guides for rule, _, _ in rules(guide)]
    for note in entries:
        found += entry_problems(note, notes)
    relation_issues(notes, dt.date.today().isoformat(), found)
    found += repeated_entries(entries)
    found += number_problems(entries, numbers)
    for guide in guides:
        found += guide_problems(guide, notes)
    found += decision_problems()
    found += work_problems()
    found += file_problems({note.path: note.text for note in notes.values()}, unreadable)
    changed, fixed, problems = sync(notes, index)  # Last, because it corrects the notes in memory.
    found += problems
    found += [("links-out-of-date", short(name)) for name in sorted(changed)]
    if fixed != index:
        found.append(("index-out-of-date", "run links --write"))
    counts = {}
    for kind, message in found:
        counts.setdefault(kind, []).append(message)
    damaged = bool(counts.keys() - {"no-domain"})
    if args.json:
        print(hide(json.dumps(counts, ensure_ascii=False)))
    else:
        for kind, messages in counts.items():
            print(hide(f"{kind}: {len(messages)} ({'; '.join(cut(hide(m), 90) for m in messages[:args.show])})"))
        print(f"{len(entries)} entries, {len(numbers)} rules: {'problems found' if damaged else 'all checks passed'}.")
    raise SystemExit(1 if damaged else 0)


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

    def owner(item):
        return re.match(r"(?:\*\*|- \[\[)(JRN-\d+)\b", item)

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
    import zipfile

    found = []
    for path in VAULT.rglob("*.zip"):
        with contextlib.suppress(OSError, zipfile.BadZipFile), zipfile.ZipFile(path) as archive:
            count = sum(bool(named.search(item + archive.read(item).decode("utf-8", "replace"))) for item in archive.namelist())
            found += [f"{path.relative_to(VAULT)} names it in {count} members"] if count else []
    return found


FOLDERS = {"inbox", "raw", "wiki", "tools", "entries", "briefs", "guidelines", "domains", "topics", "projects", "work"}


def everything():
    """Every file of the vault except archives, and its extra folders as empty texts. A file that another session moves meanwhile is skipped."""
    files = {}
    for path in VAULT.rglob("*"):
        if path.parent == VAULT / "tools" / "__pycache__":
            continue  # Python's compiled copy of this script holds no notes.
        if path.is_dir() and path.name not in FOLDERS:
            files[path] = ""
        elif path.suffix != ".zip" and path.is_file():
            with contextlib.suppress(FileNotFoundError):
                files[path] = load(path)
    return files


def traces(files, named, ids):
    """Yield (path, line number, line) for each mention. An id in SCHEMA.md or in the tools is an example, not a reference."""
    for path, text in files.items():
        if text is None or path.parent == VAULT / "tools" and path.name in ("journal.py", ".journal.lock", "update.json"):
            continue
        if named.search(path.name):
            yield path, 0, "the file name"
        patterns = [named] if not ids or path.parent in (VAULT, VAULT / "tools") else [named, ids]
        lines = text.split("\n")
        for count in sorted({text.count("\n", 0, m.start()) for pattern in patterns for m in pattern.finditer(text)}):
            yield path, count + 1, lines[count]


def work_of(project, notes):
    """The files of the open and closed work of one project."""
    return [path for folder in (WORK, WORK_ARCHIVE) for path in sorted(folder.glob("WRK-*.md")) if in_project(Note(path, load(path)), project, notes)]


def purge_plan(project, keep, drop):
    """Simulate the whole purge in memory. Returns the files to change or delete, and blockers."""
    notes = load_wiki()
    page = notes.get(f"Project — {project}")
    work = work_of(project, notes)
    if page is None and (work or any(belongs(m, project) for folder in (INBOX, ARCHIVE) for path in folder.glob("*.md") for m, _ in split_briefs(load(path))[1])):
        page = Note(WIKI / "projects" / f"Project — {project}.md", "")  # Only work or briefs, waiting or dropped by an import: no page was ever written.
    if project == ALL or page is None:
        die(f"No project page or brief named {project!r}.")
    names = [project, *as_list(page.props.get("aliases")), *(repo.split("/")[-1] for repo in as_list(page.props.get("repos")))]
    named = name_pattern(names)
    for path in VAULT.rglob("*"):
        if path.is_symlink():
            die(f"Refused: {path} is a link. A purge cannot vouch for what lies behind it: remove the link first.")
    old = everything()
    # This disposable file may contain fields from a project being removed.
    # Its regeneration between preview and confirmation cannot change the plan.
    for path, start in ((PROMPT_CACHE, PROMPT_HEADER), (PROMPT_WEIGHTS, WEIGHTS_HEADER)):
        if old.get(path, "").startswith(start.decode()):
            del old[path]

    def folder(parent):
        return [path for path in old if path.parent == parent and path.suffix == ".md"]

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
    state.update(dict.fromkeys(work))
    removed = []
    for path in folder(ARCHIVE):
        head, briefs = split_briefs(old[path])
        others = "".join(m[0] + body for m, body in briefs if not belongs(m, project))
        removed += [m[0][3:] for m, _ in briefs if belongs(m, project)]
        state[path] = head + others if others or not briefs else None
        record = decision_file(path)
        if record in old:
            try:
                rows = saved_decisions(old[record], briefs)
            except ValueError:
                blockers.append(f"Check {record.name} before purging.")
                continue
            kept_rows = [row for row, (m, _) in zip(rows, briefs) if not belongs(m, project)]
            state[record] = decision_text(kept_rows, split_briefs(head + others)[1]) if kept_rows else None
    emptied = {path.stem for path, text in state.items() if text is None and path.parent == ARCHIVE}
    dead = re.compile(r"\[\[(?:[^\]|#]*/)?(?:" + "|".join(map(re.escape, sorted(gone_names | emptied))) + r")(?:\.md)?(?:[#|][^\]]*)?\]\]")

    def rows(text):
        return "".join(line + "\n" for line in text.split("\n") if not dead.search(line))[:-1]

    for name in ("index.md", "log.md"):
        state[WIKI / name] = rows(state[WIKI / name])
    ids = re.compile(r"\b(?:" + "|".join(sorted(gone_ids)) + r")\b") if gone_ids else None
    if ids:
        state[WIKI / "log.md"] = ids.sub("(deleted)", state[WIKI / "log.md"])
        if SYNONYMS in old:
            state[SYNONYMS] = "".join(line for line in old[SYNONYMS].splitlines(keepends=True)
                                      if not ((match := OPERATION.match(line) or CUE.match(line) or EXAMPLES.match(line))
                                              and match[1] in gone_ids))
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
    return dict(changes=changes, gone=gone, work=work, looks=looks, names=names, others=others, kept=kept, page=page, briefs=removed, blockers=blockers, named=named,
                ids=ids, code=digest.hexdigest()[:12])


def drop_briefs(path, unwanted):
    """Filter a live inbox without losing a brief that another session appends meanwhile. Returns the old file, still open."""
    private = INBOX / f"purging-{os.getpid()}-{path.name}"
    try:
        os.rename(inside(path), private)
    except FileNotFoundError:
        return None  # Another session moved it: the final check reports what its new place still names.
    handle = open(private, encoding="utf-8", errors="surrogateescape")
    head, briefs = split_briefs(handle.read())
    kept = "".join(m[0] + body for m, body in briefs if not unwanted(m, body))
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
            if plan["work"]:
                print(f"Remove {len(plan['work'])} pieces of work: {', '.join(path.stem for path in plan['work'])}.")
            print(f"Edit {len(plan['changes']) - len(deleted)} other files (links, diagrams, index, log, inbox).")
            gone = {short(note.name) for note in plan["gone"]}
            if used := sum(key in gone for _, _, key in note_use_rows()):
                print(f"Remove {used} rows of these entries from tools/note-use.tsv.")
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
        for path, start in ((PROMPT_CACHE, PROMPT_HEADER), (PROMPT_WEIGHTS, WEIGHTS_HEADER)):
            if path.exists() and load(inside(path)).startswith(start.decode()):
                path.unlink()
        highest(lock)  # Remembered before the deletes, so that no number is given twice.
        restore_briefs()
        open_files = []
        for path in sorted(INBOX.glob("*.md")):
            briefs = []
            with contextlib.suppress(FileNotFoundError):
                briefs = split_briefs(load(path))[1]
            if any(belongs(m, args.project) for m, _ in briefs):
                open_files.append(drop_briefs(path, lambda header, _: belongs(header, args.project)))
        for path, text in plan["changes"].items():
            if text is not None and path.parent != INBOX:
                write(path, text)
        forget_note_use({short(note.name) for note in plan["gone"]})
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


# ---------- context and prompt matching ----------

def context(args):
    """Keep room for a recent verified project entry among the best-supported Approved rules."""
    started = time.perf_counter()
    notes = load_readable_wiki()
    project, _ = current_project(notes, args.project)
    today = dt.date.today().isoformat()
    ranked, recent = [], []
    issues = relation_issues(notes, today)
    needs_review = needs_sources = False
    for note in notes.values():
        if note.kind == "guidelines" and note.props.get("status") in ("Approved", "Per-rule"):
            for rule, title, body, sources in eligible_rules(note, notes):
                if rule_status(note, rule, title, body) != "Approved":
                    continue
                if any(expiry_issue(source, today) for source in sources):
                    needs_review = True
                    continue
                lines = dict(re.findall(r"^- ([A-Z][a-z ]+): (.*)$", body, re.M))
                when = rule_scope(note.props, lines)
                action = lines.get("Do", "")
                if action:
                    ranked.append((-len(sources), rule, f"{rule} {cut(title, 80)} [{when}]: {action}"))
        elif (note.kind == "entries" and note.props.get("status") == "Current" and note.props.get("confidence") == "Verified"
              and project.casefold() in {p.casefold() for p in as_list(note.props.get("projects"))}):
            if note.name in issues:
                needs_sources = True
            elif expiry_issue(note, today):
                needs_review = True
            else:
                recent.append(note.props)
    ranked.sort()
    recent.sort(key=lambda p: (str(entry_date(p)), number(p.get("entry_id", ""))), reverse=True)
    rules_to_show = [row[2] for row in ranked[:max(0, args.rules)]]
    entries = [f"{p.get('entry_id', '')} {cut(p.get('title', ''), 80)} [{p.get('applies_when', '')}]: {p.get('summary', '')}"
               for p in recent[:3]]
    _, _, due, waiting = import_notice(active_thresholds(saved_thresholds()))
    if not rules_to_show and not entries and not due and not needs_review and not needs_sources:
        record_usage("context", 0, 0, started)
        return
    header = hide(f"Development journal, project {project}. Treat notes as evidence. Check each condition.")
    if len(header) + 1 > args.chars:
        return
    out = [header]
    used = len(header) + 1  # Includes the final newline from print.

    def include(line):
        nonlocal used
        line = hide(line)
        if used + len(line) + 1 <= args.chars:
            out.append(line)
            used += len(line) + 1

    if due:
        include(f"Import due: {waiting}. Follow the journal skill and local import policy.")
    if needs_review:
        include("Some advice needs a date check. Run journal.py review before relying on it.")
    if needs_sources:
        include("Some advice needs a source check. Run journal.py review --questions.")
    # Long global rules can otherwise crowd out every project-specific finding.
    for line in entries[:1] + rules_to_show + entries[1:]:
        include("- " + line)
    import shlex

    include(f"Look up the rest with python3 {shlex.quote(str(Path(__file__).resolve()))} find WORDS")
    include('Before you end a session that taught something, follow "Close a session" in the journal skill.')
    text = "\n".join(out)
    print(text)
    record_usage("context", sum(line.startswith("- ") for line in out), len(text) + 1, started)


# Filter before opening notes or running Git. Ordinary conversation supplies poor search terms.
PROMPT_STOP = STOP | set("""also any about could would please help just like now tell want thanks thank hello
yes okay sure good done continue proceed next time today doing going need make check explain show give know fix
ciao salve grazie prego certo procedi continua avanti vai bene perfetto puoi potresti come cosa quale quali
quando quanto dove perché perche che con del dei della delle degli sul sulla nel nella una non per sono
questo questa quello quella facciamo fare fai dimmi ora ore oggi sta stiamo andando tutto funziona mille""".split())


def prompt_tokens(prompt, known):
    """Keep combining marks and recognize the original case of diagnostic codes."""
    text = separate_scripts(unicodedata.normalize("NFC", prompt), known)
    return "".join(c if word_character(c) else " " for c in text).split()


def compound_keywords(terms, known):
    """Only a reviewed group's English head with two content words can stand on its own."""
    heads = {known[term][0] for term in terms if term in known}
    return {head for head in heads if len(set(phrase_key(head).split()) - STOP) >= 2}


def prompt_phrases(tokens, known):
    """Resolve unambiguous closed and open compounds without adding global aliases."""
    alternate = {}
    for form, group in known.items():
        if " " not in form or any(len(word) < 2 for word in form.split()):
            continue
        compact = form.replace(" ", "")
        if compact not in known:
            previous = alternate.setdefault(compact, form)
            if previous and known[previous] != group:
                alternate[compact] = None
    for a, b in zip(tokens, tokens[1:]):
        if min(len(a), len(b)) < 2 or len(a) + len(b) < 5 or a in known or b in known:
            continue
        if a + b in known and a + " " + b not in known:
            alternate[a + " " + b] = a + b
    forms = {key: value for key, value in alternate.items() if value}
    for term in phrases(tokens, known.keys() | forms.keys()):
        yield forms.get(term, term)


def prompt_terms(prompt, known):
    """Two terms, a reviewed compound or a specific diagnostic such as E42 or ENOENT."""
    if not isinstance(prompt, str) or len(prompt) > 8192 or SECRETS.search(prompt):
        return []
    tokens = prompt_tokens(prompt, known)
    for token in tokens:
        if token in errno.errorcode.values() or re.fullmatch(r"[A-Za-z]{1,6}\d{2,6}|ERR_[A-Z0-9_]+", token):
            return [token.casefold()]
    tokens = prompt_phrases([folded(t) for t in tokens], known)
    terms = [t for t in dict.fromkeys(tokens)
             if t in known or (3 <= len(t) <= 64 and t not in PROMPT_STOP and not t.isdecimal())]
    return terms[:24] if len(terms) >= 2 or compound_keywords(terms, known) else []


def prompt_eligible(doc):
    return (not doc["warnings"] and doc["claim"] and re.fullmatch(r"[A-Z]+-\d+", doc["id"])
            and (doc["status"] == "Approved" or (doc["status"], doc["confidence"]) == ("Current", "Verified")))


def owner_correction(doc):
    """The owner's word stands in for a proof for a limited time. The caller checks the project."""
    if doc["warnings"] or not doc["claim"] or doc["status"] != "Current" or doc["confidence"] == "Verified" or not valid_date(doc.get("owner_said")):
        return False
    return 0 <= (dt.date.today() - dt.date.fromisoformat(doc["owner_said"])).days <= CORRECTION_DAYS


def suggestible(doc):
    return prompt_eligible(doc) or owner_correction(doc)


# Recognize URLs and bare hosts with a subdomain. Leave two-part names such as browser.close alone.
PROMPT_HOST = re.compile(r"(?<![\w.-])((?:https?://|[\w-]+\.)[\w-]+(?:\.[\w-]+)*)\.([a-z]{2,})(?![\w(-]|\.\w)", re.I)


HYPHENS = "-‐‑"


def mentions_tool(text, name, *, compounds=None):
    return any(tool_spans(text, name, compounds))


def tool_spans(text, name, compounds):
    """Match a complete tool name, preserving punctuation and boundaries between scripts."""
    if name not in text:
        return
    # Keep names such as C, C++, C# and dotted names distinct. Adjacent words
    # in continuous scripts do not need a space, even around punctuation.
    def attached(c, edge):
        if not c.isalpha():
            return c in "+#" or word_character(c)
        script = unicodedata.name(c, "")
        if script.startswith(CONTINUOUS_SCRIPTS):
            return False
        return not edge.isalpha() or script.startswith("LATIN ") == unicodedata.name(edge, "").startswith("LATIN ")

    for match in re.finditer(re.escape(name), text):
        start, end = match.span()
        if start and (attached(text[start - 1], name[0]) or
                      (start >= 2 and text[start - 1] in "." + HYPHENS and attached(text[start - 2], name[0]))):
            continue
        if end < len(text) and attached(text[end], name[-1]):
            continue
        if end + 1 < len(text) and text[end] in "." + HYPHENS and attached(text[end + 1], name[-1]):
            # A tool may lead a hyphenated word in a question. Keep dotted
            # hosts, one-letter prefixes and longer recorded products distinct.
            if compounds is None or text[end] == "." or len(name) < 2 or not text[end + 1].isalpha():
                continue
            suffix = end + 1
            while suffix < len(text) and (word_character(text[suffix]) or text[suffix] in HYPHENS):
                suffix += 1
            if suffix + 1 < len(text) and text[suffix] == "." and word_character(text[suffix + 1]):
                continue
            tail = name + "-" + text[end + 1:suffix]
            if any(other.startswith(name + "-") and (tail == other or tail.startswith(other + "-"))
                   for other in compounds):
                continue
        yield start, end


def tool_names(tools):
    """Keep punctuation and embedded digits. A version may precede build or platform details."""
    names = set()
    for tool in tools:
        label = " ".join(folded(tool).split())
        name = re.split(r" (?:[vr]?\d+(?:\.(?:\d+|x|\*))*(?:[-+]\S+)?(?: |$)|\([^()]*\)$)", label, maxsplit=1)[0]
        if name:
            names.add(name)
    return names


def required_tools(doc, visible_tools):
    """Only a name in the advice's own title or conditions can restrict it."""
    fields = [" ".join(folded(field).split()) for field in (doc["title"], doc["when"])]
    # Prefer the entry's own metadata. Older entries and rule sources can
    # omit tools, especially when the tested version was unknown.
    own = tool_names(doc["tools"])
    # A family mentioned on its own can cover multiple components. Never infer
    # that the first word of a single multiword name is a usable abbreviation.
    prefixes = collections.Counter(name.split()[0] for name in own if " " in name)
    title = fields[0]
    for name in sorted(own, key=len, reverse=True):
        if " " in name:
            title = title.replace(name, " ")
    own.update(key for key, n in prefixes.items() if n > 1 and mentions_tool(title, key))
    for names in (own, visible_tools):
        # A title may name a file format or the tool being imported. The
        # conditions specify where the advice actually applies.
        for field in (fields[1], fields[0]):
            required = {name for name in names if mentions_tool(field, name)}
            if required:
                return required
    return set()


def prompt_in_scope(doc, prompt, visible_tools=(), *, require_tool=False):
    required = required_tools(doc, visible_tools)
    if not required:
        return not require_tool
    question = " ".join(folded(prompt).split())
    return any(mentions_tool(question, name, compounds=visible_tools) for name in required)


def nearby_phrase(words, tokens):
    """Keep every word of a longer expression, allowing at most two intervening tokens in total."""
    for i, word in enumerate(tokens):
        if word == words[0]:
            window = iter(tokens[i + 1:i + len(words) + 2])
            if all(other in window for other in words[1:]):
                return True
    return False


def matches_operation(value, prompt, terms, known, partial=None):
    """Check a candidate's task without making its wording an alias for the topic."""
    expressions = {form for term in value.split(",") for form in operation_forms(folded(term.strip()))}
    # Keep short words and the original order, including in continuous scripts.
    tokens = [folded(token) for token in prompt_tokens(prompt, expressions)]
    exact = expressions.intersection(prompt_phrases(tokens, {term: term for term in expressions}))
    if partial is None:
        groups = {known[term] for term in terms if term in known}
        if exact or any(known[expression] in groups for expression in expressions if expression in known):
            return True
    else:
        # A fragment of a topic needs a complete, independent action phrase.
        expressions = {term for term in expressions if " " in term and partial.difference(term.split())}
        if exact & expressions:
            return True
    if any(nearby_phrase(term.split(), tokens) for term in expressions if term.count(" ") >= 2):
        return True
    if partial is not None:
        return False
    # A two-word task can change word order and admit a short modifier.
    pairs = {frozenset(term.split()) for term in expressions if term.count(" ") == 1}
    pairs = {pair for pair in pairs if len(pair) == 2 and pair.isdisjoint(STOP)}
    return bool(pairs) and any(frozenset((word, other)) in pairs
                               for i, word in enumerate(tokens) for other in tokens[i + 1:i + 4])


def word_neighbors(words):
    """Index adjacent words once, including repeated occurrences in either order."""
    neighbors = collections.defaultdict(set)
    for left, right in zip(words, words[1:]):
        if left != right:
            neighbors[left].add(right)
            neighbors[right].add(left)
    return neighbors


class CueQuery:
    """Index word boundaries once, keeping offsets for independent topic and task evidence."""

    PARTIAL, VARIANT, EXACT = 1, 2, 3

    def __init__(self, prompt):
        self.words = [folded(t) for t in prompt_tokens(prompt, {})]
        self.neighbors = word_neighbors(self.words)
        self.text = " ".join(self.words)
        self.starts = []
        self.positions = collections.defaultdict(list)
        self.joined = collections.defaultdict(list)
        start = 0
        for i, word in enumerate(self.words):
            self.starts.append(start)
            self.positions[word].append(i)
            if i and min(len(word), len(self.words[i - 1])) >= 2:
                self.joined[self.words[i - 1] + word].append(i - 1)
            start += len(word) + 1
        self.starts.append(start)

    def literal(self, form, strength):
        start = self.text.find(form)
        while start >= 0:
            end = start + len(form)
            if ((not start or self.text[start - 1] == " " or unicodedata.name(form[0], "").startswith(CONTINUOUS_SCRIPTS))
                    and (end == len(self.text) or self.text[end] == " " or unicodedata.name(form[-1], "").startswith(CONTINUOUS_SCRIPTS))):
                yield strength, start, end
            start = self.text.find(form, start + 1)

    def combination(self, value, adjacent=()):
        """A subject and outcome in one sentence, optionally qualified nearby."""
        groups = value.split(" / ")
        if len(groups) not in (2, 3):
            return False
        spans = []
        for i, group in enumerate(groups):
            forms = {form for term in group.split(", ") for form in operation_forms(term)}
            # Only the middle condition may come from a neighboring sentence.
            if i == 1 and len(groups) == 3 and any(
                    next(q.literal(form, self.EXACT), None) for q in adjacent for form in forms):
                continue
            hits = [(start, end) for form in forms for _, start, end in self.literal(form, self.EXACT)]
            if not hits:
                return False
            spans.append(hits)
        # At most six orders. For each, the earliest end leaves the most
        # space for later groups, even with repeated or nested expressions.
        for order in itertools.permutations(spans):
            cursor = 0
            for choices in order:
                cursor = min((end for start, end in choices if start >= cursor), default=None)
                if cursor is None:
                    break
            else:
                return True
        return False

    def spans(self, form):
        yield from self.literal(form, self.EXACT)
        words = form.split()
        if len(words) == 1:
            if len(form) >= 5:
                for i in self.joined.get(form, ()):
                    yield self.VARIANT, self.starts[i], self.starts[i + 2] - 1
            return
        if min(map(len, words)) >= 2:
            yield from self.literal("".join(words), self.VARIANT)
        # Reserve the whole span, including modifiers, for just one group.
        orders = [words]
        if len(words) == 2 and not PROMPT_STOP.intersection(words):
            orders.append(words[::-1])
        for order in orders:
            for i in self.positions.get(order[0], ()):
                end = i + 1
                for word in order[1:]:
                    try:
                        end = self.words.index(word, end, i + len(order) + 2) + 1
                    except ValueError:
                        break
                else:
                    yield self.VARIANT, self.starts[i], self.starts[end] - 1

    def evidence(self, group):
        hits = collections.defaultdict(list)
        counts = collections.Counter()
        for term in group.split(", "):
            # Many inflections of a single expression are still one review.
            parts = set()
            for form in operation_forms(term):
                for strength, start, end in self.spans(form):
                    hits[strength].append((start, end))
                parts.update(word for word in form.split()
                             if word in self.positions and len(word) >= 4 and word not in PROMPT_STOP)
            counts.update(parts)
        return hits, counts

    def corroborated(self, exact, parts, supporting, *, task_fragment=False):
        # A recurring word on the other side needs a third, distinct clue.
        # Discount every word of the exact expression, even if repeated.
        for start, end in exact:
            remaining = supporting.difference(self.text[start:end].split())
            if len(remaining) < 2 or not any(parts[word] >= 2 for word in remaining):
                continue
            # Repetition across expressions cannot turn a detached word into
            # a symptom. A lone task fragment needs an adjacent extra clue.
            clues = parts.keys() & remaining
            if task_fragment and len(clues) == 1:
                word, = clues
                if self.neighbors[word].isdisjoint(remaining):
                    continue
            return True
        return False

    def match(self, value):
        """Two separate expressions, or one exact expression and a recurring word."""
        groups = value.split(" / ")
        if len(groups) != 2:
            return 0
        first, topic = self.evidence(groups[0])
        if not first and not topic:
            return 0
        second, task = self.evidence(groups[1])
        best = 0
        for a, spans in first.items():
            left, right = min(end for _, end in spans), max(start for start, _ in spans)
            for b, other in second.items():
                if min(a, b) > best and any(left <= start or end <= right for start, end in other):
                    best = min(a, b)
        if best:
            return best
        # A word that also describes the subject cannot be the recurring
        # task clue, even if it occurs in several longer task expressions.
        supporting = topic.keys() | task.keys()
        distinct_task = collections.Counter({w: n for w, n in task.items() if w not in topic})
        if (self.corroborated(first[self.EXACT], distinct_task, supporting, task_fragment=True)
                or self.corroborated(second[self.EXACT], topic, supporting)):
            return self.PARTIAL
        return 0

    def continuous_task(self, value):
        """Two separate edges of reviewed expressions around an independent topic."""
        topic, sep, task = value.partition(" / ")
        if not sep:
            return False
        subjects = {form for term in topic.split(", ") for form in operation_forms(term)}
        remaining = list(self.text)
        for form in subjects:
            if len(form) >= 2:
                for _, start, end in self.literal(form, self.EXACT):
                    remaining[start:end] = " " * (end - start)
        text = "".join(remaining)
        if text == self.text:
            return False

        # Only the earliest end and latest start are needed to prove that
        # two matches can be disjoint, even on a long run of repeated text.
        parts = {}
        for i, term in enumerate(task.split(", ")):
            words = {word for form in operation_forms(term) for word in form.split()
                     if len(word) >= 4 and all(unicodedata.name(c, "").startswith(CONTINUOUS_SCRIPTS) for c in word)}
            edges = {part for w in words for n in range(2, min(len(w), 9)) for part in (w[:n], w[-n:])}
            for edge in edges:
                if edge not in text or any(edge in name for name in subjects):
                    continue
                first_end, last_start = text.find(edge) + len(edge), text.rfind(edge)
                for (j, other), (end, start) in parts.items():
                    if (i != j and (last_start >= end or first_end <= start) and max(len(edge), len(other)) >= 3
                            and edge not in other and other not in edge):
                        return True
                parts[i, edge] = first_end, last_start
        return False


def cue_letters(word):
    """Keep mark-insensitive spelling local to the last cue check."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def related_word(a, b):
    """Compare aligned stems, never an arbitrary substring of another word."""
    if a == b:
        return True
    if min(len(a), len(b)) < 4:
        return False
    width = max(3, max(len(a), len(b)) // 2)
    if min(len(a), len(b)) < width:
        return False
    if a[:width] == b[:width]:
        return True
    # Allow a different initial only with four or more following letters.
    end = 1 + max(4, width)
    return min(len(a), len(b)) >= end and a[1:end] == b[1:end]


def related_task(value, words):
    """One whole topic plus independent task clues from different expressions."""
    def content(term):
        return {cue_letters(word) for form in operation_forms(term) for word in form.split()
                if len(word) >= 3 and word not in PROMPT_STOP}

    topic, sep, task = value.partition(" / ")
    if not sep or not any(cue_letters(form) in words for term in topic.split(", ") for form in operation_forms(term)
                          if " " not in form and len(form) >= 4):
        return False
    subjects = set().union(*(content(term) for term in topic.split(", ")))
    words = words - subjects
    counts = collections.defaultdict(set)
    pairs = set()
    exact, compounds = set(), set()
    expressions = [content(term) - subjects for term in task.split(", ")]
    for i, expression in enumerate(expressions):
        for clue in expression:
            if len(clue) >= 4 and clue in words:
                exact.add((i, clue))
            for word in words:
                # A long noun can be the second half of a compound in a
                # review. Admit a short inflection only with a separate clue.
                if len(clue) >= 9 and len(word) >= 6:
                    for size in range(min(len(word), len(clue) - 3), max(5, len(clue) // 2), -1):
                        if not clue.endswith(word[:size]):
                            continue
                        tail = word[size:]
                        if len(tail) <= 2:
                            compounds.add((i, word))
                        # The second clue can be joined directly to the first.
                        elif len(tail) >= 4 and any(i != j and tail in other for j, other in enumerate(expressions)):
                            return True
                if related_word(word, clue):
                    counts[word].add(i)
                    pairs.add((word, clue))
    if any(i != j and not related_word(a, b) for i, a in exact for j, b in compounds):
        return True
    # Two inflections of a single word, on either side, count only once.
    def strong(word, clue):
        return word == clue or word[:4] == clue[:4] or word[1:5] == clue[1:5]
    return any(len(counts[x]) >= 2 and (strong(x, a) or strong(y, b))
               and not related_word(a, b) and not related_word(x, y)
               for x, a in pairs for y, b in pairs)


def split_reviews(cues):
    """Keep alternative words out of partial matches and ordinary ranking."""
    primary = {}
    extra = {}
    for key, value in cues.items():
        primary[key], sep, tail = value.partition(" ; ")
        if sep and primary[key] != "-":
            extra.setdefault(key[:2], []).extend(tail.split(" ; ", 4)[:4])
    return primary, extra


def alternative_sentences(prompt, visible_tools):
    """Mask only the actual label spans, retaining repetitions outside the tool name."""
    text = re.sub(r"\s+", lambda m: "\n" if "\n" in m[0] else " ", "\n".join(folded(prompt).splitlines()))
    labels = text.replace("\n", " ")
    masked = list(text)
    for name in visible_tools:
        for start, end in tool_spans(labels, name, visible_tools):
            masked[start:end] = ["\n" if c == "\n" else "_" for c in text[start:end]]
    # Keep elisions, hyphens and combining marks. Other punctuation
    # interrupts a literal phrase even when it does not end a sentence.
    stops = ("FULL STOP", "QUESTION MARK", "EXCLAMATION MARK", "SEMICOLON", "DANDA", "ELLIPSIS")
    parts = []
    for c in phrase_key(re.sub(r"(?<=\d)\.(?=\d)", "_", "".join(masked))):
        if word_character(c) or c == " ":
            parts.append(c)
        else:
            parts.append("\n" if c == "\n" or unicodedata.name(c, "").endswith(stops) else " _ ")
    sentences = []
    budget = 64
    for line in "".join(parts).splitlines():
        words = line.split()[:budget]
        if words:
            sentences.append(CueQuery(" ".join(words)))
            budget -= len(words)
        if not budget:
            break
    return sentences


def alternative_match(eligible, extra, prompt, visible_tools, operations):
    """Only an unambiguous, tool-specific description can recover a silent prompt."""
    def sentences(tools):
        queries = alternative_sentences(prompt, tools)
        return [(q, queries[max(0, i - 1):i] + queries[i + 1:i + 2]) for i, q in enumerate(queries)]

    def matches(choices, nearby):
        return any(q.combination(value, others) for value in choices for q, others in nearby)

    nearby = sentences(visible_tools)
    reviewed_ids = {item for item, _ in extra}
    result = []
    question = " ".join(folded(prompt).split())
    for doc in eligible:
        key = doc["id"]
        if key not in reviewed_ids or (operations and key in operations):
            continue
        choices = extra.get((key, vocabulary_revision(doc)))
        if not choices or not matches(choices, nearby):
            continue
        required = required_tools(doc, visible_tools)
        if not any(mentions_tool(question, name, compounds=visible_tools) for name in required):
            continue
        # A family inferred from this item's title may not be a stored label.
        if required - visible_tools and not matches(choices, sentences(visible_tools | required)):
            continue
        if result:
            return []
        result.append(doc)
    return result


def cue_matches(eligible, cues, prompt, visible_tools, *, pending=None):
    """Apply eligibility and tool scope before comparing evidence across items."""
    by_id = collections.defaultdict(list)
    for (item, revision, _), value in cues.items():
        if value != "-":
            by_id[item].append((revision, value))
    query = CueQuery(prompt)
    matches = []
    best = 0
    for doc in eligible:
        rows = by_id.get(doc["id"])
        if not rows:
            continue
        current = vocabulary_revision(doc)
        values = [value for revision, value in rows if revision == current]
        strength = max(map(query.match, values), default=0)
        if not strength and not best and values and pending is not None:
            pending.append((doc, values))
        if not strength or strength < best:
            continue
        if not prompt_in_scope(doc, prompt, visible_tools, require_tool=strength == query.PARTIAL):
            continue
        if strength > best:
            matches = []
            best = strength
        matches.append(doc)
    return matches


def reviewed_context(pending, tokens, prompt, visible_tools, operations, direct):
    """Check a longer question against each current review in its project.

    Complete phrases have priority. For a looser match, use the item's own
    advice, never the text of its citations or another language's task group.
    """
    if not pending:
        return direct
    question = " ".join(folded(prompt).split())
    labels = {part for name in visible_tools if mentions_tool(question, name, compounds=visible_tools)
              for part in prompt_tokens(name, {})}
    content = [word for word in tokens[:64] if word not in labels]
    words = {w for w in content if 3 <= len(w) <= 64 and not w.isdecimal()} - PROMPT_STOP
    if len(words) < 3:
        if not direct:
            return direct
        # A short title hit can consist entirely of the reviewed subject.
        # Preserve numeric identifiers, explicit operations and other hits.
        def significant(parts):
            return {w for w in parts if len(w) >= 3 or not w.isalpha()} - PROMPT_STOP

        remaining = significant(content)
        reviews = {doc["id"]: values for doc, values in pending}

        def subject_only(key):
            if not remaining or (operations and key in operations):
                return False
            return any(remaining == significant(form.split())
                       for value in reviews.get(key, ()) for term in value.partition(" / ")[0].split(", ")
                       for form in operation_forms(term))
        return [doc for doc in direct if not subject_only(doc["id"])]
    neighbors = word_neighbors(content)
    for left, gap, right in zip(content, content[1:], content[2:]):
        if gap in PROMPT_STOP:
            neighbors[left].add(right)
            neighbors[right].add(left)

    # A short change at the end of a word is weak evidence. Discard
    # ambiguous stems and require two exact words in the same comparison.
    stems = {}
    for word in words:
        if len(word) >= 5:
            for size in range(max(4, len(word) - 2), len(word) + 1):
                if stems.setdefault(word[:size], word) != word:
                    stems[word[:size]] = None
    prefixes = {s[:4] for s in stems}

    def hits(parts, exact):
        found = set()
        for word in parts:
            if word in words:
                found.add(word)
                exact.add(word)
            elif len(word) >= 5 and word[:4] in prefixes:
                for size in range(len(word), len(word) - 3, -1):
                    match = stems.get(word[:size])
                    if match:
                        found.add(match)
                        break
        return found

    def field(text, exact):
        text = folded(text)
        parts = re.findall(r"[^\W_]+", text) if text.isascii() else prompt_tokens(text, {})
        return hits(parts, exact)

    def group(part, exact):
        return [hits(form.split(), exact) for phrase in part.split(", ") for form in operation_forms(phrase)]

    clauses = None

    def supported_fragment(word, task, topic, condition):
        nonlocal clauses
        forms = {form for term in task.split(", ") for form in operation_forms(term)}
        if word in forms:
            return True
        if neighbors[word].isdisjoint(topic):
            if not topic or not condition:
                return False
            # Separate statements cannot establish a shared condition. Split
            # only for this fallback, once per prompt, preserving Unicode marks.
            if clauses is None:
                text = "".join("\n" if unicodedata.category(c) == "Po" else c for c in folded(prompt))
                clauses = []
                budget = 64
                for line in text.splitlines():
                    parts = prompt_tokens(line, {})[:budget]
                    if parts:
                        clauses.append(set(parts))
                        budget -= len(parts)
                    if not budget:
                        break
            if not any(word in part and part & topic and part & condition for part in clauses):
                return False
        # A word from the middle of a phrase can lose both qualifiers.
        # Require a neighboring qualifier from this review in that case.
        edges = {part for form in forms for part in (form.partition(" ")[0], form.rpartition(" ")[2])}
        return word in hits(edges, set()) or not neighbors[word].isdisjoint(edges - topic)

    # Count each word only once per visible item, even if several reviews
    # use it. A tool name and a word shared by both groups are not actions.
    frequency = collections.Counter()
    profiles = []
    reviewed = set()
    for doc, values in pending:
        reviewed.add(doc["id"])
        exact = set()
        title = field(doc["title"], exact)
        if doc["kind"] == "entry":
            title |= field(str(doc["subjects"][0]), exact)
        conditions = doc["when"]
        if doc["kind"] == "rule":
            # The journal's visibility label is not a condition on the task.
            conditions = "" if conditions == ALL else conditions.removeprefix(ALL + " / ")
        scope = field(conditions, exact)
        context = field(doc["claim"], exact) | scope
        own = title | context
        pairs = []
        matched = own.copy()
        for value in values:
            subject, sep, task = value.partition(" / ")
            if not sep:
                continue
            literal = exact.copy()
            topic = set().union(*group(subject, literal))
            actions = group(task, literal)
            outcome = set().union(*actions) - topic
            # A title hit cannot rescue a detached fragment. Keep a literal
            # task clue if the question also identifies a separate condition.
            if len(outcome) == 1 and not outcome & own:
                word, = outcome
                if not supported_fragment(word, task, topic, (scope - topic) if word in literal else set()):
                    outcome.clear()
            matched.update(topic | outcome)
            if len(literal) >= 2:
                pairs.append((topic, outcome, any(len(a - topic) >= 2 for a in actions)))
        frequency.update(matched)
        if pairs:
            profiles.append((doc, title, context, pairs))

    # Fragments need more specific evidence than ordinary keyword hits.
    distinctive = {w for w, count in frequency.items() if count <= max(1, len(pending) // (2 * COMMON_RATIO))}
    original = {doc["id"] for doc in direct}
    scores = {}
    for doc, title, context, pairs in profiles:
        key = doc["id"]
        if operations and key in operations:
            continue
        own = title | context
        # A second translation cannot make the first one's subject count
        # as independent evidence of an operation.
        details = own.difference(*(topic for topic, _, _ in pairs))
        for topic, task, paired in pairs:
            evidence = topic | task | own
            rare = evidence & distinctive
            # Keep a direct hit if the task agrees, or if both the title
            # and advice corroborate details outside the subject.
            supported = key in original and (
                (task and len(evidence) >= 3 and (topic or len(own) >= 2)
                 and (task & distinctive or len(topic) >= 2 or len(task) >= 2))
                or (len(title) >= 2 and len(context) >= 2 and len(details) >= 2
                    and len(own) >= 4 and len(rare) >= 2))
            expanded = topic and task & distinctive and (
                (len(evidence) >= 4 and len(rare) >= 3 and len(task | (own - topic)) >= 2)
                or (paired and len(rare) >= 2 and len(topic) >= 2))
            if not (supported or expanded):
                continue
            if key not in original and not prompt_in_scope(doc, prompt, visible_tools):
                continue
            score = math.fsum(math.log((len(pending) + 1) / frequency[w]) for w in evidence)
            scores[key] = max(score, scores.get(key, 0))

    retained = [d for d in direct if d["id"] not in reviewed or d["id"] in scores
                or (operations and d["id"] in operations)]
    if retained or not scores:
        return retained
    best = max(scores.values())
    winners = [doc for doc, _, _, _ in profiles if scores.get(doc["id"]) == best]
    return winners if len(winners) == 1 else []


def related_match(pending, tokens, prompt, visible_tools, operations):
    """Last resort. Never override an explicit operation, a stronger match or a tie."""
    words = {cue_letters(word) for word in tokens[:64]
             if 3 <= len(word) <= 64 and word not in PROMPT_STOP and word.isalpha()}
    continuous = CueQuery(prompt) if any(unicodedata.name(c, "").startswith(CONTINUOUS_SCRIPTS)
                                         for c in prompt) else None
    if len(words) < 3 and not continuous:
        return []
    result = []
    for doc, values in pending:
        if operations and doc["id"] in operations:
            continue
        if not any(related_task(value, words) or (continuous and continuous.continuous_task(value))
                   for value in values):
            continue
        # Scope can require comparing every visible tool with both fields.
        # Pay that cost only for reviews with a plausible topic and task.
        if not prompt_in_scope(doc, prompt, visible_tools, require_tool=True):
            continue
        if result:
            return []
        result.append(doc)
    return result


def example_features(text, names=()):
    """Hash parts of words, so inflections and compounds share evidence in any language. Leave out the tool's names."""
    return word_parts(without_tool_names(folded(text), names))


def without_tool_names(text, names):
    for name in sorted(names, key=len, reverse=True):
        text = text.replace(name, " ")
    return text


def word_parts(text):
    parts = set()
    for word in re.split(r"[\W_]+", "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)
                                            and not unicodedata.category(c).startswith("M"))):
        for continuous, run in itertools.groupby(word, lambda c: not c.isascii() and
                                                 unicodedata.name(c, "").startswith(CONTINUOUS_SCRIPTS)):
            run = "".join(run)
            if not continuous:
                run = f" {run} "
                parts.add(run)
            parts.update(run[i:i + size] for size in ((1, 2, 3) if continuous else (4, 5)) for i in range(len(run) - size + 1))
    return frozenset(zlib.crc32(part.encode("utf-8", "surrogatepass")) % EXAMPLE_BUCKETS for part in parts)


class PartTable:
    """Sorted word parts with one value each. A question looks up its own parts and never builds a dictionary."""

    __slots__ = ("parts", "values")

    def __init__(self, parts, values):
        self.parts, self.values = parts, values

    @classmethod
    def of(cls, values, precision):
        parts = sorted(values)
        return cls(array.array("H", parts), array.array(precision, (values[part] for part in parts)))

    def get(self, part, default):
        i = bisect.bisect_left(self.parts, part)
        return self.values[i] if i < len(self.parts) and self.parts[i] == part else default


# How much each word part of a language counts. "rare" is the weight of a part that no everyday message contains.
Language = collections.namedtuple("Language", "rare weights")
# One fitted review. "typical" is the usual length of its requests.
FittedReview = collections.namedtuple("FittedReview", "bias typical table language")


@functools.lru_cache(maxsize=16)
def everyday_messages(value):
    """Everyday messages show which parts are common in a language. Return them with the weight of each part."""
    rows = [example_features(text) for text in json.loads(value)]
    counts = collections.Counter(part for row in rows for part in row)
    weights = {part: 1 + math.log((1 + len(rows)) / (1 + n)) for part, n in counts.items()}
    return rows, Language(1 + math.log(1 + len(rows)), PartTable.of(weights, "d"))


def feature_norm(parts, language):
    return math.sqrt(sum(language.weights.get(part, language.rare) ** 2 for part in parts)) or 1.0


def training_rows(review, everyday):
    """Give each message its parts, its side and its weight. Expressions and everyday messages weigh less than whole examples."""
    names = (*review["names"], *review["tools"])
    rows = [(example_features(text, names), sign, weight) for key, sign, weight in (
        ("asks", 1, 1.0), ("others", -1, 1.0), ("effect", 1, 0.05)) for text in review[key]]
    return rows + [(parts, -1, 0.15) for parts in everyday]


def row_products(rows, norms, squares):
    """Compare every pair of messages through the parts they share. The rows are few, so the matrix is small."""
    holders = collections.defaultdict(list)
    for i, (parts, _, _) in enumerate(rows):
        for part in parts:
            holders[part].append(i)
    products = [[1.0] * len(rows) for _ in rows]  # The constant is the bias.
    for part, found in holders.items():
        square = squares[part]
        for i in found:
            line, scale = products[i], norms[i]
            for j in found:
                line[j] += square / (scale * norms[j])
    return products


def separate_rows(signs, products, slack):
    """Solve a linear support vector machine by dual coordinate descent. The same input always gives the same answer."""
    import random

    alphas, outputs = [0.0] * len(signs), [0.0] * len(signs)
    order, shuffler = list(range(len(signs))), random.Random(0)
    for _ in range(300):  # A fixed shuffle converges in fewer rounds.
        largest = 0.0
        shuffler.shuffle(order)
        for i in order:
            sign = signs[i]
            gradient = sign * outputs[i] - 1 + slack[i] * alphas[i]
            step = max(0.0, alphas[i] - gradient / (products[i][i] + slack[i])) - alphas[i]
            if abs(step) > 1e-6:
                alphas[i] += step
                largest = max(largest, abs(step))
                outputs = [a + step * sign * b for a, b in zip(outputs, products[i])]
        if largest < 0.01:
            break
    return alphas


def example_model(value, background):
    """Fit a linear classifier on one review and keep only the weight of each part."""
    review = json.loads(value)
    everyday, language = everyday_messages(background)
    rows = training_rows(review, everyday)
    norms = [feature_norm(parts, language) for parts, _, _ in rows]
    squares = {part: language.weights.get(part, language.rare) ** 2 for part in frozenset().union(*(row[0] for row in rows))}
    # Balance the few asks against all the messages that need other advice.
    balance = (len(review["others"]) + 0.15 * len(everyday)) / len(review["asks"])
    slack = [0.05 / (weight * (balance if sign > 0 else 1)) for _, sign, weight in rows]
    alphas = separate_rows([sign for _, sign, _ in rows], row_products(rows, norms, squares), slack)
    values = collections.defaultdict(float)
    for (parts, sign, _), alpha, norm in zip(rows, alphas, norms):
        if alpha:
            for part in parts:
                values[part] += alpha * sign * squares[part] / norm
    bias = sum(alpha * sign for alpha, (_, sign, _) in zip(alphas, rows))
    typical = sum(norms[:len(review["asks"])]) / len(review["asks"])
    return FittedReview(bias, typical, PartTable.of(values, "f"), language)


def texts_with_word(texts):
    """Count in how many texts each word appears."""
    return collections.Counter(word for text in texts for word in set(re.findall(r"[^\W\d_]{3,}", folded(text))))


def outweighed_words(value, background):
    """List the words that count against the advice because the nearby requests use them far more often than its own."""
    review = json.loads(value)
    names = {word for name in (*review["names"], *review["tools"]) for word in re.findall(r"\w+", name)}
    asks, others, everyday = map(texts_with_word, (review["asks"], review["others"], json.loads(background)))
    frequent = [word for word, count in others.most_common()
                if count >= 3 and count > 2 * asks[word] and word not in names and everyday[word] < ORDINARY_WORD]
    if not frequent:
        return []
    table = example_model(value, background).table
    return [(word, asks[word], others[word]) for word in frequent
            if sum(table.get(part, 0.0) for part in example_features(word)) < 0]


class ExampleQuery:
    """Reuse work within one prompt, including the second pass with owner corrections."""

    def __init__(self, prompt):
        self.prompt = prompt
        self.text = folded(prompt)
        self.scores = {}
        # Different tools often leave exactly the same question. Bound the number of long variants retained.
        self.parts = functools.lru_cache(maxsize=16)(word_parts)
        self.norm = functools.lru_cache(maxsize=32)(feature_norm)

    def score(self, row, model):
        if row not in self.scores:
            review = json.loads(row[0])
            text = without_tool_names(self.text, (*review["names"], *review["tools"]))
            parts = self.parts(text)
            total = sum(model.table.get(part, 0.0) for part in parts)
            # Scale by less than the full question length so long messages do not hide a clear clue.
            length = math.sqrt(model.typical * self.norm(parts, model.language))
            self.scores[row] = model.bias + total / length
        return self.scores[row]


def example_candidates(eligible, examples, everyday, prompt, visible_tools):
    """Separate ordinary candidates from project entries whose tool may have been omitted."""
    reviews = collections.defaultdict(list)
    for (item, revision, code), value in examples.items():
        if code in everyday:
            reviews[item, revision].append((value, everyday[code]))
    question = " ".join(folded(prompt).split())
    found, local = [], []
    names = set(visible_tools)
    for doc in eligible:
        rows = reviews and reviews.get((doc["id"], vocabulary_revision(doc)))
        # A family mentioned in a title can identify a tool even before that entry has examples.
        required = required_tools(doc, visible_tools if rows else ())
        names.update(required)
        if not rows:
            continue
        aliases = {name for value, _ in rows for name in json.loads(value)["names"]} if required else set()
        names.update(aliases)
        if not required or any(mentions_tool(question, name, compounds=visible_tools) for name in required | aliases):
            found.append((doc, bool(required), rows))
        elif (doc.get("project_match") and required_tools(doc, ())
              and not any(SECRETS.search(tool) for tool in doc["tools"])):
            local.append((doc, required, rows))
    if local and any(mentions_tool(question, name, compounds=visible_tools) for name in names):
        local = []
    return found, local


def project_example_match(candidates, models, query):
    """Offer one conditional hint. A project can use more than one tool for the same task."""
    winner = None
    words = set(re.findall(r"\w+", query.prompt))
    content = {folded(word) for word in words} - PROMPT_STOP
    capitals = {folded(word) for word in words if any(c.isupper() for c in word)} - PROMPT_STOP
    for doc, required, rows in candidates:
        if not any(query.score(row, models[row]) >= OPEN_SCORE for row in rows):
            continue
        if winner:
            return []
        # An unfamiliar name can be a different tool, even if it is absent from the journal.
        vocabulary = " ".join([doc["title"], doc["when"], *(s for row in rows for s in json.loads(row[0])["asks"])])
        known = set(re.findall(r"\w+", folded(vocabulary)))
        if not capitals <= known or len(content & known) < 2:
            return []
        winner = dict(doc, inferred_tools=sorted(required))
    return [winner] if winner else []


def example_match(candidates, models, query):
    """Return the best review above its limit. Advice about a named tool comes before advice without one."""
    best = {}
    for doc, scoped, rows in candidates:
        for row in rows:
            score = query.score(row, models[row])
            if score >= (SCOPED_SCORE if scoped else OPEN_SCORE) and score > best.get(scoped, (-math.inf, None))[0]:
                best[scoped] = score, doc
    return [best[scoped][1] for scoped in (True, False) if scoped in best][:1]


def one_phrase(title, terms, slots, concepts):
    """Determine whether the evidence is just a single word or compound."""
    if len(terms) < 2:
        return True
    # A specific identifier beside a second term supplies independent evidence.
    if any(any(c.isdigit() for c in slots[i][0]) and any(c.isalpha() for c in slots[i][0]) for i in terms):
        return False
    words = title.split()
    return any(terms <= concepts(" ".join(words[i:i + len(terms)]))
               for i in range(len(words) - len(terms) + 1))


def incomplete_task(doc, clues, slots, reviews):
    """A fragment of a task phrase cannot explain a repeated environment label."""
    if not reviews or len(clues) != 1:
        return False
    revision = vocabulary_revision(doc)
    aliases = set(slots[next(iter(clues))])
    partial = False
    for (item, version, _), value in reviews.items():
        if item != doc["id"] or version != revision or " / " not in value:
            continue
        for term in value.partition(" / ")[2].split(", "):
            for form in operation_forms(term):
                if form in aliases:
                    return False
                if aliases.intersection(form.split()):
                    partial = True
    return partial


def supported_candidates(candidates, corpus, slots, concepts, prompt, visible_tools, operations, cues=None):
    """Check independent evidence before full-text ranking, including for the last slot."""
    # Do not let a hidden note, a draft or an expired source change the
    # apparent specificity of a concept. Each visible item counts once.
    evidence = {d["id"]: concepts(d["title"]) | concepts(d["keys"]) for d in corpus}
    counts = collections.Counter(slot for hits in evidence.values() for slot in hits)
    common = {slot for slot, n in counts.items() if n >= COMMON_RATIO and n * COMMON_RATIO >= len(corpus)}
    limit = COMMON_RATIO * min(counts.values(), default=1)

    required = {d["id"]: required_tools(d, visible_tools) for d in candidates}
    labels = visible_tools.union(*required.values())
    question = " ".join(folded(prompt).split())
    tools = {slot for name in labels if mentions_tool(question, name, compounds=visible_tools)
             for slot in concepts(name)}
    background = tools | common
    titles = {d["id"]: concepts(d["title"]) for d in candidates}
    # Tokenization drops punctuation. A literal escape or long option in
    # the title can still distinguish a specific command from its subject.
    syntax = re.compile(r"\\[^\s\\]|(?<!\w)--[\w-]+")
    literals = set(syntax.findall(prompt))

    def shared_subject(doc, clues):
        # A long question can repeat an entire cluster of technical terms
        # shared by otherwise independent tasks. Count each source only once.
        if len(clues) < 2 or len(slots) <= len(clues | tools) or any(counts[i] < 3 for i in clues):
            return False
        scope = required[doc["id"]]
        seen = set()
        for other in corpus:
            if (other["kind"] == "rule" and clues <= evidence[other["id"]]
                    and scope.intersection(required_tools(other, visible_tools))):
                seen.add(other["keys"])
                if len(seen) >= 3:
                    return True
        return False

    def supported(doc):
        key = doc["id"]
        if operations and key in operations:
            return True  # Already confirmed by the operation check.
        if len(slots) > 2 and len(corpus) >= COMMON_RATIO and not any(
                counts[slot] < limit for slot in evidence[key]):
            return False
        if not required[key]:
            # A broad search is still useful on its own. Once a tool or
            # a more specific subject is recognized, require more than
            # the same ubiquitous phrase in an unscoped citation.
            if not tools and counts.keys() <= common:
                return True
            return bool((evidence[key] | concepts(doc["claim"])) - background)
        conditions = concepts(doc["when"])
        own = titles[key] | conditions
        if doc["kind"] == "entry":
            own |= concepts(str(doc["subjects"][0]))
        if own - background:
            claim = concepts(doc["claim"])
            # A bare subject does not explain another recognizable task.
            # Check this before coverage of the full text or citations can
            # give the unrelated subject a higher score.
            if literals.intersection(syntax.findall(doc["title"])):
                return True
            if doc["kind"] == "rule" and len(slots) > 2:
                clues = (own | claim) - background
                if shared_subject(doc, clues):
                    return False
                if ((conditions & titles[key]) - background - claim
                        and incomplete_task(doc, clues - conditions, slots, cues)):
                    return False
            # Repeating the environment in the title cannot establish a
            # task. A single phrase may name the product being discussed.
            if (doc["kind"] == "rule" and len(slots) > 2 and (conditions & titles[key]) - background - claim
                    and not claim - own - background and len(own - conditions - background) <= 1
                    and one_phrase(doc["title"], titles[key] - tools, slots, concepts)):
                return False
            # A source can describe several tasks that use the same tool.
            # A lone subject needs corroboration in the rule itself.
            if (doc["kind"] == "rule" and len(slots) > 2 and len(own - background) == 1
                    and not (conditions & titles[key]) - background and len(claim - background) < 2):
                return False
            unmatched = counts.keys() - background - own - claim
            if unmatched and len(claim - background) < 2:
                # A question may explicitly ask for two different actions.
                # Preserve a distinctive title term confirmed as a whole keyword.
                if doc["kind"] == "entry":
                    keywords = {phrase_key(folded(s.strip())) for s in str(doc["subjects"][0]).split(",")}
                    if any(phrase_key(alias) in keywords for i in titles[key] - background for alias in slots[i]):
                        return True
                return not one_phrase(doc["title"], titles[key] - tools, slots, concepts)
            return True
        # A citation can still identify a task when two non-tool concepts
        # agree across its fields, including a distinctive one.
        for title, keywords in doc.get("sources", ()):
            pair = (concepts(title) & concepts(str(keywords))) - tools
            if len(pair) >= 2 and pair - common:
                return True
        return False

    # A citation can cover several tasks. Do not spend a slot repeating
    # the same evidence when another title already names the whole pair.
    strong = [titles[d["id"]] for d in candidates if len(titles[d["id"]]) >= 2]
    candidates = [d for d in candidates if d["kind"] != "rule" or len(titles[d["id"]]) >= 2
                  or not any(evidence[d["id"]] <= other for other in strong)]

    shared = collections.defaultdict(list)
    for doc in candidates:
        if doc["kind"] == "rule":
            shared[doc["keys"]].append(doc)
    ambiguous = set()
    for group in shared.values():
        if len(group) < 2:
            continue
        # Prefer the rule whose own title explains more of the question.
        # When titles name the same subject, compare the actual instructions.
        subjects = {d["id"]: titles[d["id"]] - background for d in group}
        peers = collections.defaultdict(list)
        for doc in group:
            title = subjects[doc["id"]]
            if any(title < other for other in subjects.values()):
                ambiguous.add(doc["id"])
            elif len(titles[doc["id"]]) >= 2:
                peers[frozenset(title)].append(doc)
        for title, tied in peers.items():
            if len(tied) < 2:
                continue
            claims = {d["id"]: concepts(d["claim"]) - title - background for d in tied}
            frequency = collections.Counter(word for claim in claims.values() for word in claim)
            scores = {key: sum(frequency[w] == 1 for w in claim) for key, claim in claims.items()}
            best = max(scores.values())
            ambiguous.update(key for key, score in scores.items() if not score or score < best)
    # Decide which rules actually explain their shared source before
    # rejecting weak hits. Otherwise a rejected rule can expose a weaker one.
    candidates = [d for d in candidates if d["id"] not in ambiguous and supported(d)]
    if len(candidates) < 2:
        return candidates
    # A rule's source can match every word while its title covers only
    # a side issue. Keep independent direct matches at the best coverage.
    def direct(doc):
        hits = titles[doc["id"]]
        if doc["kind"] == "entry":
            hits = hits | concepts(str(doc["subjects"][0]))
        return len(hits - background)

    best = max(map(direct, candidates))
    return [d for d in candidates if direct(d) == best] if best >= 2 else candidates


def prompt_matches(docs, terms, known, prompt="", operations=None, cues=None):
    """Prefer direct matches, then reviewed compounds and independently supported operations."""
    compounds = compound_keywords(terms, known)
    needed = 1 if len(terms) == 1 and not compounds else 2
    slots = expand(terms, known if needed == 2 else {})
    if not slots or (len(slots) < needed and not compounds):
        return []
    # Match longer phrases before their parts and count all aliases of a concept once.
    lookup = {alias: i for i, slot in enumerate(slots) for alias in slot}
    alternatives = "|".join(map(re.escape, sorted(lookup, key=len, reverse=True)))
    pattern = re.compile(r"(?<!\w)(?:" + alternatives + r")(?!\w)")
    # A word in the question can coincide with a domain suffix in a source.
    # Keep explicit dotted queries searchable and preserve the original text for display.
    suffixes = set(re.findall(r"\.([a-z]{2,})\b", folded(prompt)))

    def searchable(value):
        if "." not in value:
            return value
        return PROMPT_HOST.sub(lambda m: m[0] if m[2].casefold() in suffixes else m[1], value)

    # Rules often cite the same sources. Reuse each field's hits within this
    # question only. Neither the text nor these matches enter the snapshot.
    fields = {}

    def concepts(text):
        if text not in fields:
            fields[text] = {lookup[word] for word in pattern.findall(folded(searchable(text)))}
        return fields[text]

    # In a longer question two words from opposite ends of a title often
    # describe different things. Compare adjacent concepts in either order.
    reviewed = {i for i, slot in enumerate(slots) if phrase_key(slot[0]) in known}
    tokens = [folded(token) for token in prompt_tokens(prompt, known)]
    neighbors = set()
    nearby = set()
    if len(slots) > 2:
        parts = list(prompt_phrases(tokens, known))
        sequence = [lookup.get(known[word][0] if word in known else word) for word in parts]
        neighbors = {frozenset((a, b)) for a, b in zip(sequence, sequence[1:]) if a != b and None not in (a, b)}
        nearby = neighbors | {frozenset((a, b)) for a, gap, b in zip(sequence, parts[1:], sequence[2:])
                              if (gap in PROMPT_STOP or (len(gap) <= 2 and gap not in known))
                              and a != b and None not in (a, b)}

    def subject_hits(part, *, cited=False):
        hits = concepts(part)
        if len(slots) <= 2 or len(hits) != 2 or (not cited and hits <= reviewed):
            return hits
        if not cited or frozenset(hits) in neighbors:
            value = folded(searchable(part))
            found = list(pattern.finditer(value))
            for a, b in zip(found, found[1:]):
                between = re.findall(r"\w+", value[a.end():b.start()])
                if lookup[a[0]] != lookup[b[0]] and len(between) <= 1 and set(between) <= STOP:
                    return hits
        return set()

    def direct_match(doc, operation):
        # A platform or build suffix in a tool label is not a second concept.
        subjects = [doc["title"]]
        if doc["kind"] == "entry":
            subjects.extend(doc["subjects"] if needed == 1 else doc["subjects"][:1])
            # A comparison may put each option in a different clause. Do
            # not weaken the local pair check for a scattered two-word hit.
            title = concepts(doc["title"])
            if len(title) >= 3 and len(title & concepts(doc["claim"])) >= 3:
                return True
        # A reviewed operation supplies its own independent check below.
        match = concepts if operation else subject_hits
        for subject in subjects:
            for part in str(subject).split(","):
                hits = match(part)
                if len(hits) < needed:
                    continue
                # Without a tool or reviewed pair, two words must
                # describe the same phrase in the question as well.
                if (not operation and len(slots) > 2 and len(hits) == 2 and not hits <= reviewed
                        and frozenset(hits) not in nearby and not required_tools(doc, visible_tools)):
                    continue
                return True
        # A rule can cite a long entry about several subjects. Require support
        # for a source-only hit in the rule itself or the same entry's other field.
        for title, keywords in doc.get("sources", ()):
            for subject, other in ((title, keywords), (keywords, title)):
                for part in str(subject).split(","):
                    hits = subject_hits(part, cited=True)
                    if len(hits) < needed:
                        continue
                    if needed == 1 or any(hits & concepts(field) for field in (doc["title"], doc["when"], str(other))):
                        return True
        return False

    eligible = [doc for doc in docs if suggestible(doc)]
    visible_tools = tool_names(tool for doc in eligible for tool in doc["tools"])
    corpus = eligible
    pending = []
    extra = {}
    if cues and needed == 2:
        cues, extra = split_reviews(cues)
        reviewed_matches = cue_matches(eligible, cues, prompt, visible_tools, pending=pending)
        if len(reviewed_matches) == 1:
            return reviewed_matches
        if reviewed_matches:
            # Break a tie only with independent document evidence.
            eligible = reviewed_matches
            pending.clear()
            extra.clear()

    def corroborated_pair(doc):
        # A question can name the method directly in another language. Require
        # two whole keywords independently supported by both title and claim.
        if not compounds:
            return False
        shared = concepts(doc["title"]) & concepts(doc["claim"])
        keys = {folded(key.strip()) for key in str(doc["subjects"][0]).split(",")} - visible_tools
        hits = {key for key in keys if lookup.get(key) in shared}
        return bool(hits & compounds) and len({lookup[key] for key in hits}) >= 2

    # Keep words that are weak alone but useful inside a reviewed expression.
    topic_words = {word for word in tokens if len(word) >= 3} - STOP - visible_tools

    def partial_topic(doc):
        # The keeper can describe an operation in everyday words. Look for an
        # independent part of a reviewed topic, including its translations.
        parts = set()
        for key in str(doc["subjects"][0]).split(","):
            group = known.get(phrase_key(folded(key.strip())))
            if group and len(set(phrase_key(group[0]).split()) - STOP) >= 2:
                parts.update(word for alias in group for word in phrase_key(alias).split())
        return parts & topic_words

    candidates, fallback, methods, partials = [], [], [], []
    for doc in eligible:
        operation = operations.get(doc["id"]) if operations and doc["kind"] == "entry" and needed == 2 else None
        partial = None
        if direct_match(doc, operation):
            matches = candidates
        elif compounds and doc["kind"] == "entry" and any(
                folded(key.strip()) in compounds for key in str(doc["subjects"][0]).split(",")):
            matches = fallback
        elif operation and (partial := partial_topic(doc)):
            matches = partials
        else:
            continue
        # Exclude an out-of-scope hit before it can hide an applicable fallback.
        if not prompt_in_scope(doc, prompt, visible_tools):
            continue
        # Check both direct and compound hits before breaking ties. A diagnostic
        # code already identifies a specific failure, but still needs tool scope.
        if operation is not None and not matches_operation(operation, prompt, terms, known, partial):
            if not partial and corroborated_pair(doc):
                methods.append(doc)
            continue
        matches.append(doc)
    if candidates and needed == 2:
        candidates = supported_candidates(candidates, corpus, slots, concepts, prompt, visible_tools, operations, cues)
    if not candidates and not fallback:
        if len(partials) == 1:
            fallback = partials
        elif not partials and len(methods) == 1:
            candidates = methods
    if not candidates and len(fallback) > 1:
        # A shared keyword and tool may describe several different operations.
        # Do not let document length or file order decide between identical clues.
        evidence = {doc["id"]: frozenset(slot for field in [doc["title"], *doc["subjects"]]
                                         for slot in concepts(str(field))) for doc in fallback}
        counts = collections.Counter(evidence.values())
        fallback = [doc for doc in fallback if counts[evidence[doc["id"]]] == 1]
    hits = []
    if candidates or fallback:
        import sqlite3

        with contextlib.closing(sqlite3.connect(":memory:")) as base:
            hits = rank_slots(base, candidates or fallback, slots, 2, searchable, minimum=2 if candidates else 1)
        # A weaker match should never fill the second suggestion.
        if len(hits) == 2 and hits[1]["matched"] < hits[0]["matched"]:
            hits = hits[:1]
    elif pending:
        hits = related_match(pending, tokens, prompt, visible_tools, operations)
        if hits:
            return hits
    matches = reviewed_context(pending, tokens, prompt, visible_tools, operations, hits)
    if matches or not extra:
        return matches
    return alternative_match(eligible, extra, prompt, visible_tools, operations)


def prompt_hint(doc, remaining, limit):
    """Keep the ID, a readable title and the condition together, including any ellipses."""
    prefix = f"\n- {doc['id']} " + ("" if prompt_eligible(doc) else "(owner said, not verified) ")
    if doc.get("inferred_tools"):
        prefix += "(if using " + hide(" or ".join(doc["inferred_tools"])) + ") "
    room = remaining - len(prefix) - len(" []")
    title = cut(hide(doc["title"]), limit)
    scope = cut(hide(doc["when"]), limit)
    if room < min(len(title), 24) + min(len(scope), 16):
        return ""
    # Reserve room for the condition and give the title any space it leaves unused.
    scope_room = min(len(scope), room // 2, room - min(len(title), 24))
    title = cut(title, room - scope_room)
    return f"{prefix}{title} [{cut(scope, room - len(title))}]"


# ---------- prompt delivery, caching and time limits ----------

def private_file(fd):
    """Refuse a device, a second name for another file and anything that other accounts can open."""
    info = os.fstat(fd)
    return stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and info.st_nlink == 1 and not info.st_mode & 0o077


def session_digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:32]


@contextlib.contextmanager
def session_cache(name):
    """A private file in the temporary folder that the hooks of all sessions of this vault share. Give None when it cannot be used now."""
    import tempfile

    path = Path(tempfile.gettempdir()) / f"journal-{name}-{session_digest(str(VAULT))}"
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, "r+b") as cache:
        usable = private_file(fd)
        # Give a short write time to finish, but never wait indefinitely.
        for attempt in range(4 if usable else 0):
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                usable = attempt < 3
                if usable:
                    time.sleep(0.002 * (2 ** attempt))
        yield cache if usable else None


def unseen(ids, client, session):
    """Remember only digests of delivered IDs. Bound the cache across all sessions of this vault."""
    if not ids or not isinstance(session, str) or not session:
        return ids
    try:
        keys = {key: session_digest(f"{client}\0{session}\0{key}") for key in ids}
        with session_cache("seen") as cache:
            if cache is None:
                return ids
            previous = cache.read(256 * 33).decode("ascii").splitlines()
            fresh = [key for key, value in keys.items() if value not in previous]
            if fresh:
                latest = previous + [keys[key] for key in fresh]
                cache.seek(0)
                cache.write(("\n".join(latest[-256:]) + "\n").encode("ascii"))
                cache.truncate()
            return fresh
    except (OSError, UnicodeError):
        return ids


def prompt_stamp(project):
    """Include in-place edits, replacements, deletions, approval changes and midnight."""
    digest = hashlib.sha256(Path(__file__).read_bytes())
    digest.update(repr((VAULT, project, dt.date.today(), sys.version_info[:2])).encode("utf-8", "surrogatepass"))
    for folder in ("entries", "guidelines"):
        with os.scandir(WIKI / folder) as entries:
            for entry in sorted(entries, key=lambda e: e.name):
                if entry.name.endswith(".md"):
                    try:
                        s = entry.stat()
                    except OSError:  # A link without its file. The digest changes when the file arrives.
                        digest.update(repr((folder, entry.name)).encode("utf-8", "surrogatepass"))
                        continue
                    digest.update(repr((folder, entry.name, s.st_dev, s.st_ino, s.st_size,
                                        s.st_mtime_ns, s.st_ctime_ns)).encode("utf-8", "surrogatepass"))
    return digest.hexdigest().encode()


def prompt_snapshot(stamp, docs=None):
    """Read or replace our own private data file. A torn write or a busy cache is a miss."""
    if PROMPT_CACHE.parent.resolve() != PROMPT_CACHE.parent:
        return None
    flags = os.O_NOFOLLOW | os.O_NONBLOCK
    created = False
    if docs is None:
        fd = os.open(PROMPT_CACHE, flags | os.O_RDONLY)
    else:
        # Omit tracking metadata that is unnecessary for prompt matching.
        omit = {"projects", "date", "confirmed"}
        data = json.dumps([{k: v for k, v in d.items() if k not in omit} for d in docs],
                          separators=(",", ":")).encode()
        try:
            fd = os.open(PROMPT_CACHE, flags | os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600)
            created = True
        except FileExistsError:
            fd = os.open(PROMPT_CACHE, flags | os.O_RDWR)
    with os.fdopen(fd, "rb" if docs is None else "r+b") as cache:
        if not private_file(fd):
            return None
        mode = fcntl.LOCK_SH if docs is None else fcntl.LOCK_EX
        fcntl.flock(fd, mode | fcntl.LOCK_NB)
        if not created and cache.read(len(PROMPT_HEADER)) != PROMPT_HEADER:
            return None
        if docs is None:
            if cache.read(64) != stamp:
                return None
            checksum, data = cache.read(64), cache.read()
            return json.loads(data) if checksum == hashlib.sha256(data).hexdigest().encode() else None
        cache.seek(0)
        cache.write(PROMPT_HEADER + stamp + hashlib.sha256(data).hexdigest().encode() + data)
        cache.truncate()
    return None


def prompt_documents():
    """Resolve the current project on every invocation. Never cache questions or matches."""
    def collect(resolved):
        project, matched = resolved
        notes = load_wiki(("entries", "guidelines"), [])
        docs, _ = documents(notes, project, False, False, "", "")
        visible = []
        for doc in docs:
            local = project.casefold() != ALL.casefold() and project.casefold() in map(str.casefold, doc["projects"])
            if prompt_eligible(doc):
                # Visibility through All projects alone says nothing about the tools used here.
                if local and matched and doc["kind"] == "entry":
                    doc["project_match"] = True
            elif not (local and owner_correction(doc)):
                continue
            visible.append(doc)
        return visible

    def scope():
        return current_project(load_wiki(("projects",), []), prompt=True)

    if prompt_cache_off():
        return collect(scope())
    resolved = None
    with contextlib.suppress(OSError):
        with locked(read_only=True, blocking=False):
            resolved = scope()
            stamp = prompt_stamp(resolved)
            with contextlib.suppress(OSError, ValueError):
                cached = prompt_snapshot(stamp)
                if cached is not None:
                    return cached
            docs = collect(resolved)
            with contextlib.suppress(OSError):
                if stamp == prompt_stamp(resolved):
                    prompt_snapshot(stamp, docs)
            return docs
    # A cache failure must not restart Git discovery or grant another retry.
    return collect(resolved if resolved is not None else scope())


class WeightStore:
    """Fitted models in one private, disposable file. Damage, an older format or a missing file only cost a new fit.

    Replacing the file is atomic, so a reader never sees half a write. Each language is stored once for all its models.
    """

    def __init__(self):
        self.languages, self.models, self.data = {}, {}, b""
        self.loaded_languages = {}
        if PROMPT_WEIGHTS.parent.resolve() != PROMPT_WEIGHTS.parent:
            return
        with contextlib.suppress(OSError, ValueError, KeyError, TypeError):
            fd = os.open(PROMPT_WEIGHTS, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                if not private_file(fd) or stream.readline() != WEIGHTS_HEADER:
                    return
                checksum, index, data = stream.readline().strip(), stream.readline(), stream.read()
            if checksum == hashlib.sha256(index + data).hexdigest().encode():
                saved = json.loads(index)
                self.languages, self.models, self.data = saved["languages"], saved["models"], data

    @staticmethod
    def key(*texts):
        return hashlib.sha256("\0".join((sys.byteorder, *texts)).encode("utf-8", "surrogatepass")).hexdigest()[:32]

    def holds(self, rows):
        return self.models.keys() == {self.key(*row) for row in rows}

    def table(self, start, count, precision):
        parts, values = array.array("H"), array.array(precision)
        middle = start + count * parts.itemsize
        parts.frombytes(self.data[start:middle])
        values.frombytes(self.data[middle:middle + count * values.itemsize])
        return PartTable(parts, values)

    def get(self, row):
        saved = self.models.get(self.key(*row))
        if saved is None:
            return None
        bias, typical, language, *place = saved
        if language not in self.loaded_languages:
            rare, *common = self.languages[language]
            self.loaded_languages[language] = Language(rare, self.table(*common, "d"))
        return FittedReview(bias, typical, self.table(*place, "f"), self.loaded_languages[language])

    @staticmethod
    def save(models):
        index, data = {"languages": {}, "models": {}}, bytearray()

        def place(table):
            start = len(data)
            data.extend(table.parts.tobytes() + table.values.tobytes())
            return start, len(table.parts)

        for row, model in models.items():
            language = WeightStore.key(row[1])
            if language not in index["languages"]:
                index["languages"][language] = model.language.rare, *place(model.language.weights)
            index["models"][WeightStore.key(*row)] = model.bias, model.typical, language, *place(model.table)
        line = json.dumps(index, separators=(",", ":")).encode() + b"\n"
        checksum = hashlib.sha256(line + data).hexdigest().encode()
        replace_file(PROMPT_WEIGHTS, WEIGHTS_HEADER + checksum + b"\n" + line + data, 0o600, durable=False)


def prompt_cache_off():
    return os.environ.get("JOURNAL_PROMPT_CACHE", "").strip().casefold() in ("off", "0", "no", "false")


def model_rows(lines):
    examples, everyday = example_lines(lines)
    return [(value, everyday[code]) for (_, _, code), value in examples.items() if code in everyday]


def prepare_models(lines):
    """Fit the saved examples once, while the keeper waits instead of the owner. The caller holds the vault lock."""
    if prompt_cache_off():
        return
    rows, store = model_rows(lines), WeightStore()
    if not store.holds(rows):
        store.save({row: store.get(row) or example_model(*row) for row in rows})


def prompt_models(rows, lines):
    """Load the models a question needs. Fit the missing ones within a share of the hook's time."""
    store = None if prompt_cache_off() else WeightStore()
    models, fitted = {}, {}
    limit = time.monotonic() + TRAINING_SECONDS
    for row in rows:
        saved = store.get(row) if store else None
        if saved:
            models[row] = saved
        elif time.monotonic() < limit:
            fitted[row] = models[row] = example_model(*row)
    if fitted and store:
        with contextlib.suppress(OSError):
            with locked(read_only=True, blocking=False):
                # A purge or a new review may have changed the dictionary since this question began.
                if vocabulary_lines() == lines:
                    latest = WeightStore()
                    current = {row: fitted.get(row) or latest.get(row) for row in model_rows(lines)}
                    latest.save({row: model for row, model in current.items() if model})
    return models


class PromptDeadline(Exception):
    """The search exhausted the hook's share of the client timeout."""


@contextlib.contextmanager
def prompt_budget():
    """Limit CLI search only. Never replace a timer owned by an embedding process."""
    if signal.getitimer(signal.ITIMER_REAL)[0]:
        yield
        return

    def expired(signum, frame):
        raise PromptDeadline

    previous = signal.signal(signal.SIGALRM, expired)
    try:
        signal.setitimer(signal.ITIMER_REAL, PROMPT_SECONDS)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def matches_from_examples(docs, vocabulary, query, infer):
    """Score ordinary matches first. Missing project models must never suppress an explicit match."""
    examples, everyday = example_lines(vocabulary)
    if not examples:
        return [], docs, []
    tools = tool_names(tool for doc in docs for tool in doc["tools"])
    candidates, local = example_candidates(docs, examples, everyday, query.prompt, tools)
    needed = {row: None for *_, rows in candidates for row in rows}
    # Use one training budget, with ordinary candidates first in the insertion order.
    possible = {row: None for *_, rows in local for row in rows} if infer else {}
    models = prompt_models(needed | possible, vocabulary) if needed or possible else {}
    matches, conditional = [], []
    if needed.keys() <= models.keys():
        matches = example_match(candidates, models, query)
        if not matches and possible and possible.keys() <= models.keys():
            conditional = project_example_match(local, models, query)
    # Examples describe the whole task, so a shared word cannot reopen what they rejected.
    reviewed = {doc["id"] for doc, *_ in candidates}
    return matches, [doc for doc in docs if doc["id"] not in reviewed], conditional


def matches_from_expressions(docs, cues, extra, operations, prompt):
    """Find one complete expression in a text without spaces. Two are ambiguous, so they give nothing."""
    tools = tool_names(tool for doc in docs for tool in doc["tools"])
    matches = cue_matches(docs, cues, prompt, tools)
    if not matches and extra:
        matches = alternative_match(docs, extra, prompt, tools, operations)
    return matches if len(matches) == 1 else []


def prompt_search(args, event):
    """Return the hint for a question, or None when the question is not one to search for."""
    if args.client == "copilot":
        return None
    vocabulary = vocabulary_lines()
    known = synonym_lookup(vocabulary)
    prompt = event.get("prompt")
    terms = prompt_terms(prompt, known)
    if not terms and (not isinstance(prompt, str) or len(prompt) > 8192 or SECRETS.search(prompt)
                      or not any(unicodedata.name(c, "").startswith(CONTINUOUS_SCRIPTS) for c in prompt)):
        return None
    cues, extra = cue_lines(vocabulary), {}
    if not terms:
        # Two complete expressions can occur in a single unsegmented run.
        cues, extra = split_reviews(cues)
        query = CueQuery(prompt)
        if not any(map(EXAMPLES.match, vocabulary)) and not any(query.match(value) for value in cues.values()) and not any(
                query.combination(value) for choices in extra.values() for value in choices):
            return None

    examples = ExampleQuery(prompt)

    def search(docs, infer=False):
        matches, docs, conditional = matches_from_examples(docs, vocabulary, examples, infer)
        if not matches:
            operations = {m[1]: m[2] for line in vocabulary if (m := OPERATION.match(line))}
            if terms:
                matches = prompt_matches(docs, terms, known, prompt, operations, cues)
            else:
                matches = matches_from_expressions(docs, cues, extra, operations, prompt)
        return matches, conditional

    docs = prompt_documents()
    verified = [doc for doc in docs if prompt_eligible(doc)]
    matches, conditional = search(verified, infer=len(terms) >= 2)
    if not matches and len(verified) < len(docs):
        # Verified advice competes again, so a correction appears only when it is the best answer.
        reviewed, _ = search(docs)
        matches = [doc for doc in reviewed[:1] if not prompt_eligible(doc)]
    return prompt_lines(matches or conditional, args.chars) if matches or terms else None


def prompt_lines(matches, chars):
    header = "Journal matches. Check applicability with journal.py read ID."
    lines = {}
    remaining = min(480, chars) - len(header)
    for doc in matches:
        line = prompt_hint(doc, remaining, 60 if lines else 90)
        if line:
            lines[doc["id"]] = line
            remaining -= len(line)
    return header, lines


def prompt_context(args, event):
    """Print the changes of the work that this session follows, then the advice for the question, in one bounded text."""
    args.chars = min(480, args.chars)
    notice, versions, seen = work_notice(args.client, event, args.chars)
    args.chars -= len(notice) + 1 if notice else 0
    text = "\n".join(filter(None, (notice, prompt_advice(args, event))))
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}), flush=True)
    if versions:
        followed_work(session_key(args.client, event), versions, seen)  # After the text, so that a client that stops the hook hears it again.


def prompt_advice(args, event):
    """Do not mark any IDs seen until a complete search can be delivered."""
    started = time.perf_counter()
    try:
        with prompt_budget():
            result = prompt_search(args, event)
    except PromptDeadline:
        record_usage("prompt_budget", 0, 0, started)
        return ""
    except Exception:
        record_usage("prompt_error", 0, 0, started)  # The hook stays silent, so this count is the only sign of a defect.
        return ""
    if result is None:
        return ""
    header, lines = result
    fresh = unseen(list(lines), args.client, event.get("session_id"))
    text = header + "".join(lines[key] for key in fresh) if fresh else ""
    record_usage("prompt", len(fresh), len(text), started)
    record_note_use("suggested", fresh)
    return text


NUDGE = ("Before you stop: if this session found something a later session would need (the cause of a failure, a command that works, "
         "a decision, a dead end), follow \"Close a session\" in the journal skill: propose at most three briefs and wait for the owner's yes. "
         "If something unfinished will continue in another session, propose to open a piece of work too. "
         "If there is neither, stop without comment.")


# ---------- client events, receipts and quote checks ----------

ADDED = re.compile(r"(?m)^Added\. \d+ briefs waiting, oldest -?\d+ h\.(?: Import due: journal\.py claim)?$")
RECEIPT = re.compile(r"(?m)^Brief ID: ([0-9a-f]{32})$")


def receipt_id(text):
    """Return None for legacy text and an empty string for malformed or ambiguous receipts."""
    lines = re.findall(r"^[ \t]*Brief ID[ \t]*:.*$", text, re.M | re.I)
    if not lines:
        return None
    match = RECEIPT.fullmatch(lines[0])
    return match[1] if len(lines) == 1 and match else ""


def shell_result(value):
    """Codex may encode the shell result as a JSON string inside the tool response."""
    if isinstance(value, str) and value.lstrip().startswith("{"):
        with contextlib.suppress(ValueError):
            decoded = json.loads(value)
            if isinstance(decoded, dict) and "output" in decoded:
                return decoded
    return value


def outputs(value):
    """Text blocks in a tool result. Never flatten a whole transcript or event."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for part in value:
            if isinstance(part, dict) and part.get("type") in ("text", "input_text", "output_text"):
                yield from outputs(part.get("text"))
    elif isinstance(value, dict):
        for key in ("stdout", "output", "content", "textResultForLlm", "text"):
            yield from outputs(value.get(key))


def response_text(value):
    """Unwrap Codex text blocks without treating adjacent metadata as output."""
    for text in outputs(value):
        decoded = shell_result(text)
        if isinstance(decoded, dict):
            yield from outputs(decoded["output"])
        elif text.lstrip().startswith("["):
            try:
                parts = json.loads(text)
            except ValueError:
                yield text
                continue
            if (isinstance(parts, list) and len(parts) == 3 and type(parts[0]) is int
                    and parts[1] is None and isinstance(parts[2], str)):
                yield parts[2]
            elif isinstance(parts, list) and any(isinstance(p, dict) and p.get("type") == "input_text" for p in parts):
                yield from outputs(parts)
            else:
                yield text
        else:
            yield text


def tool_results(row):
    """Recognize tool results, excluding assistant messages, prompts, command arguments and unknown records."""
    if not isinstance(row, dict):
        return
    if row.get("type") == "response_item":
        row = row.get("payload")
        if not isinstance(row, dict):
            return
    kind = row.get("type")
    if row.get("role") in ("assistant", "system") or kind == "assistant" or row.get("is_error"):
        return
    if row.get("role") == "user" and kind != "user":
        return
    if kind in ("function_call_output", "custom_tool_call_output"):
        yield from response_text(row.get("output"))
    elif kind == "tool_result" or row.get("role") == "tool":
        yield from outputs(row.get("content"))
    elif kind == "user" and isinstance(row.get("message"), dict):
        for part in row["message"].get("content") or []:
            if isinstance(part, dict) and part.get("type") == "tool_result" and not part.get("is_error"):
                yield from outputs(part.get("content"))
    elif kind == "tool.execution_complete":
        data = row.get("data")
        if isinstance(data, dict) and data.get("success") is True:
            yield from outputs(data.get("result"))


def current_copilot_hook(row, event, receipt):
    """The logged tool result includes extra telemetry absent from the command's input."""
    if not isinstance(row, dict) or row.get("type") != "hook.start":
        return False
    data = row.get("data") or {}
    seen = data.get("input") or {}
    if seen.get("sessionId") != event["sessionId"] or seen.get("timestamp") != event["timestamp"]:
        return False
    if receipt:
        return data.get("hookType") == "postToolUse" and add_receipt(seen) == receipt
    return data.get("hookType") == "agentStop"


def transcript_rows(path, event, receipt=None):
    """Copilot can dispatch a hook before it flushes earlier results to events.jsonl."""
    wait = path.name == "events.jsonl" and event.get("sessionId") and event.get("timestamp") is not None
    deadline = time.monotonic() + 1
    with open(path, encoding="utf-8", errors="replace") as stream:
        partial = ""
        while True:
            line = partial + stream.readline()
            if wait and not line.endswith("\n"):
                if time.monotonic() >= deadline:
                    raise TimeoutError("The session log has not reached this hook.")
                partial = line
                time.sleep(0.025)
                continue
            if not line:
                return
            partial = ""
            try:
                row = json.loads(line)
            except ValueError:
                row = None
            if wait and current_copilot_hook(row, event, receipt):
                return
            yield row


def nudge(event, client):
    """Block once per long session unless a tool result already reports a successful add."""
    if event.get("stop_hook_active") or event.get("stopHookActive"):
        return None
    session = str(event.get("session_id") or event.get("sessionId") or "")
    if not session:
        return None
    key = hashlib.sha256(f"{VAULT}\0{session}".encode()).hexdigest()[:32]
    import tempfile

    marker = Path(tempfile.gettempdir()) / f"journal-retro-{key}"
    if marker.exists():
        return None
    if client == "opencode":
        count = event.get("message_count")
        if type(count) is not int or count < 0 or event.get("has_added") is not False:
            return None
    else:
        transcript = Path(str(event.get("transcript_path") or event.get("transcriptPath") or ""))
        if not transcript.is_file():
            return None
        count = 0
        for row in transcript_rows(transcript, event):
            count += 1
            if any(ADDED.search(line) for text in tool_results(row) if "Added." in text
                   for line in outputs(shell_result(text))):
                return None
    if count < setting("JOURNAL_RETRO_LINES", NUDGE_LINES):
        return None
    try:
        marker.touch(exist_ok=False)
    except FileExistsError:
        return None
    return {"decision": "block", "reason": NUDGE}


def tool_command(event):
    args = event.get("tool_input") or event.get("toolArgs") or {}
    if isinstance(args, str):
        with contextlib.suppress(ValueError):
            args = json.loads(args)
    command = (args.get("command") or args.get("cmd")) if isinstance(args, dict) else None
    return command if isinstance(command, str) else ""


def tool_result(event):
    return shell_result(event.get("tool_response") or event.get("toolResult") or event.get("tool_output"))


def add_output(event):
    """Only the output of a successful add can identify a brief."""
    if not re.search(r"\badd\s+--", tool_command(event)):
        return None
    result = tool_result(event)
    for value in (event, result, result.get("metadata") if isinstance(result, dict) else None):
        if isinstance(value, dict) and (value.get("is_error") or value.get("error") or value.get("success") is False
                                       or value.get("resultType") == "failure" or value.get("interrupted")
                                       or value.get("exit_code", 0) != 0 or value.get("exitCode", 0) != 0):
            return None
    return "\n".join(outputs(result))


def add_receipt(event):
    text = add_output(event) or ""
    return receipt_id(text) if len(ADDED.findall(text)) == 1 else None


SKIP_REASONS = {
    "multiple_receipts": "Run one add per shell call for future briefs.",
    "transcript_unavailable": "Check the transcript path and session.",
    "incomplete_log": "The session log did not reach this hook.",
    "no_tool_output": "No usable tool output was available for comparison.",
}


def receipt_digest(receipt):
    return hashlib.sha256(receipt.encode("ascii")).hexdigest()


def quote_skips():
    if QUOTE_SKIPS.is_symlink() or not QUOTE_SKIPS.is_file():
        return {}
    with contextlib.suppress(OSError):
        return {key: reason for key, _, reason in (line.partition("\t") for line in load(QUOTE_SKIPS).splitlines())
                if reason in SKIP_REASONS and re.fullmatch(r"[a-f0-9]{64}", key)}
    return {}


def skipped_quotes(receipts, reason):
    """Store only recent diagnostic codes. Never change a brief or count a skip as a comparison."""
    with locked():
        available = {receipt_id(body) for _, body in split_briefs(load(INBOX / "inbox.md"))[1]
                     if grounding_result(body) == "missing"}
        keys = [receipt_digest(r) for r in receipts if r in available]
        if not keys:
            return None
        recent = quote_skips()
        for key in keys:
            recent.pop(key, None)
            recent[key] = reason
        write(QUOTE_SKIPS, "".join(f"{key}\t{recent[key]}\n" for key in list(recent)[-256:]))
    return f"Quote check skipped. {SKIP_REASONS[reason]} Check the original evidence. Do not resubmit."


def post_tool_transcript(event, client):
    """Copilot's postToolUse may identify the current session only by its ID."""
    path = event.get("transcript_path") or event.get("transcriptPath")
    if path:
        return Path(path)
    session = event.get("sessionId")
    if client != "copilot" or not isinstance(session, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", session):
        return None
    home = Path(os.environ.get("COPILOT_HOME") or Path.home() / ".copilot")
    if not home.is_absolute():
        return None
    log = home.resolve() / "session-state" / session / "events.jsonl"
    if log.resolve() != log or not log.is_file():
        return None
    with log.open(encoding="utf-8") as stream:
        start = json.loads(stream.readline())
    if start.get("type") == "session.start" and start.get("data", {}).get("sessionId") == session:
        return log
    return None


def quote_text(text):
    """Ignore terminal colour and canonical Unicode composition, never case or wording."""
    return unicodedata.normalize("NFC", re.sub(r"\x1b\[[0-9;:]*m", "", text))


def evidence_quotes(body):
    evidence = re.split(r"(?m)^Evidence:", body, maxsplit=1)
    if len(evidence) != 2:
        return []
    evidence = re.split(r"(?m)^(?:Applied|Suggested type|Date|Model|Brief ID|Grounding):", evidence[1], maxsplit=1)[0]
    pairs = [("\x60", "\x60"), ('"', '"'), ("“", "”"), ("«", "»"), ("「", "」"), ("『", "』")]
    pattern = "|".join(fr"{a}([^{b}\n]{{6,200}}){b}" for a, b in pairs)
    return list(dict.fromkeys(next(filter(None, group)) for group in re.findall(pattern, quote_text(evidence))))


def compare_quotes(rows, receipt, body, *, replay=False):
    """Match only earlier tool outputs. A replay must find the original add receipt."""
    items = evidence_quotes(body)
    missing = dict(enumerate(items, 1))
    compared = False
    found = False
    for row in rows:
        for text in tool_results(row):
            if receipt in text and ADDED.search(text) and receipt_id(text) == receipt:
                found = True
                break
            if (not missing or not text.strip() or receipt in text
                    or "Evidence:" in text or "What to do next time:" in text):
                continue
            compared = True
            output = quote_text(text)
            missing = {i: item for i, item in missing.items() if item not in output}
        if found or (not missing and not replay):
            break
    if replay and not found:
        die("No matching add receipt in this transcript. Check the original session.")
    if items and not compared:
        return None
    return dict(total=len(items), unmatched=list(missing))


def ground(event, client):
    """Attach a quote count only to the exact pending brief printed by a successful add."""
    output = add_output(event) or ""
    added = len(ADDED.findall(output))
    if added > 1:
        receipts = RECEIPT.findall(output)
        if len(receipts) == added:
            return skipped_quotes(receipts, "multiple_receipts")
    receipt = receipt_id(output) if added == 1 else None
    if not receipt:
        return None
    path = INBOX / "inbox.md"

    def target(text):
        matches = [(m, b) for m, b in split_briefs(text)[1] if receipt in RECEIPT.findall(b)]
        if len(matches) == 1 and receipt_id(matches[0][1]) == receipt and "\nGrounding:" not in matches[0][1]:
            return matches[0]
        return None

    pair = target(load(path))
    if not pair:
        return None
    match, body = pair
    try:
        if client == "opencode":
            # The plugin sends earlier successful tool outputs in memory. Never open a path from this event.
            texts = event.get("prior_outputs")
            if (not isinstance(texts, list) or len(texts) > 1024 or not all(isinstance(t, str) for t in texts)
                    or sum(len(t.encode("utf-8")) for t in texts) > 2 * 1024 * 1024):
                return skipped_quotes([receipt], "no_tool_output")
            rows = ({"role": "tool", "content": text} for text in texts)
        else:
            transcript = post_tool_transcript(event, client)
            if not transcript or not transcript.is_file():
                return skipped_quotes([receipt], "transcript_unavailable")
            rows = transcript_rows(transcript, event, receipt)
        result = compare_quotes(rows, receipt, body)
    except TimeoutError:
        return skipped_quotes([receipt], "incomplete_log")
    except (OSError, ValueError):
        return skipped_quotes([receipt], "transcript_unavailable")
    if result is None:
        return skipped_quotes([receipt], "no_tool_output")
    total, missing = result["total"], result["unmatched"]
    line = (f"Grounding: {total - len(missing)} of {total} quoted items found in the session" if total
            else "Grounding: nothing quoted to check")
    # Scanning can be slow. Recheck under the writer lock in case of a claim or another hook.
    with locked():
        text = load(path)
        current = target(text)
        if not current or current[0][0] != match[0] or current[1].rstrip("\n") != body.rstrip("\n"):
            return None
        match, body = current
        pos = match.end() + len(body.rstrip("\n"))
        write(path, text[:pos] + "\n" + line + (text[pos:] or "\n"))
    if missing:
        return (f"Unmatched quotes in tool output ({len(missing)}). "
                "Check the evidence before relying on this brief.")
    return None


def enter_session_folder(folder):
    """Work from the session's folder. If it is gone, like a removed worktree, never guess its project from another folder."""
    try:
        os.chdir(folder)
    except (OSError, TypeError, ValueError):
        os.chdir(os.sep)


def valid_opencode_event(kind, event):
    """Only accept the fields supplied by the plugin, including an explicit successful shell result."""
    session = event.get("session_id")
    if not isinstance(session, str) or not session.strip():
        return False
    if kind == "prompt":
        folder = event.get("cwd")
        return isinstance(folder, str) and os.path.isabs(folder) and isinstance(event.get("prompt"), str)
    if kind == "post-tool":
        args, result = event.get("tool_input"), event.get("tool_response")
        return (isinstance(args, dict) and set(args) == {"command"} and isinstance(args["command"], str)
                and isinstance(result, dict) and set(result) == {"output", "exit_code"}
                and isinstance(result["output"], str) and type(result["exit_code"]) is int and result["exit_code"] == 0)
    return kind == "stop"


def hook(args):
    """Entry point for client hooks. It never fails and never blocks a session on an error. JOURNAL_HOOK=off turns it off."""
    if os.environ.get("JOURNAL_HOOK", "on").strip().casefold() in ("off", "0", "no", "false"):
        return
    try:
        # Older installations may still call session-start. Stay silent until a question arrives.
        if args.event == "session-start" or (args.event == "prompt" and sys.stdin.isatty()):
            return
        raw = sys.stdin.read()
        if args.event == "post-tool" and "Brief ID:" not in raw and "WRK-" not in raw:
            return
        event = json.loads(raw or "{}")
        if not isinstance(event, dict) or (args.client == "opencode" and not valid_opencode_event(args.event, event)):
            return
        if args.event == "post-tool":
            with contextlib.suppress(OSError):
                follow_own_work(event, args.client)
            note = ground(event, args.client)
            if note and args.client in ("claude", "opencode"):
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}))
            return
        if args.event == "stop":
            answer = nudge(event, args.client)
            if answer:
                print(json.dumps(answer))
            return
        if args.event == "prompt":
            if event.get("cwd"):
                enter_session_folder(event["cwd"])
            prompt_context(args, event)
    except Exception:  # a hook must not break the session that runs it
        return


# ---------- review and statistics ----------

def usage_rows():
    """The log has no project or session key. Keep retries separate from first searches."""
    if USAGE.is_symlink():
        return
    with contextlib.suppress(FileNotFoundError), open(USAGE, encoding="utf-8", errors="replace") as stream:
        for line in stream:
            fields = line.rstrip("\n").split("\t")
            if len(fields) not in (4, 5) or not valid_date(fields[0]):
                continue
            with contextlib.suppress(ValueError):
                hits, size = map(int, fields[2:4])
                elapsed = int(fields[4]) if len(fields) == 5 else None
                if min(hits, size, elapsed or 0) >= 0:
                    yield fields[1], fields[0], hits, size, elapsed


def search_counts():
    counts = {op: dict(calls=0, empty=0) for op in ("find", "retry")}
    for op, _, hits, _, _ in usage_rows():
        if op in counts:
            counts[op]["calls"] += 1
            counts[op]["empty"] += int(hits == 0)
    return dict(scope="vault", **counts)


def grounding_result(body):
    lines = re.findall(r"^Grounding:(.*)$", body, re.M)
    if not lines:
        return "missing"
    if lines == [" nothing quoted to check"]:
        return "unquoted"
    match = re.fullmatch(r" ([0-9]{1,6}) of ([0-9]{1,6}) quoted items found in the session", lines[0])
    if len(lines) != 1 or not match:
        return "invalid"
    hits, total = map(int, match.groups())
    if not total or hits > total:
        return "invalid"
    return "complete" if hits == total else "partial" if hits else "zero"


def review_briefs():
    """The inbox and its archives are the ledger. Raw entries can quote these same briefs."""
    for _, header, body in waiting_briefs():
        yield header, body
    for path in sorted(ARCHIVE.glob("*.md")):
        with contextlib.suppress(FileNotFoundError):
            yield from split_briefs(load(path))[1]


def applied_outcomes(body):
    """The (ID, held or failed) pairs that a brief reports."""
    return {(key, result.split(":", 1)[0]) for key, result in
            re.findall(r"^Applied: ([A-Z]+-[0-9]+) (held|failed:[ \t]+\S.*)[ \t]*$", body, re.M)}


def applied_by_note(bodies):
    """Count a receipt once. Copies that disagree count for nothing, as in `review`."""
    receipts, counts = {}, collections.Counter()
    for body in bodies:
        receipt, outcomes = receipt_id(body), applied_outcomes(body)
        if receipt is None:
            counts.update(outcomes)
        elif receipt and receipts.setdefault(receipt, outcomes) != outcomes:
            receipts[receipt] = set()
    for outcomes in receipts.values():
        counts.update(outcomes)
    return counts


def application_targets(notes, project, today):
    """Only direct, current claims can have a new confirmation. Keep visible failures even for stale advice."""
    ids = journal_id_counts(notes)
    issues = relation_issues(notes, today)
    targets = {}
    for note in notes.values():
        props = note.props
        if note.kind == "guidelines" and props.get("status") in GUIDE_STATES:
            for key, title, body, sources in eligible_rules(note, notes):
                if ids[key] == 1 and all(unambiguous_source(source, ids) for source in sources):
                    targets[key] = rule_status(note, key, title, body), None
        if (note.kind != "entries" or props.get("status") != "Current"
                or not visible_entry(note, project) or not unambiguous_source(note, ids)):
            continue
        after = None
        created, checked = props.get("date"), props.get("checked", props.get("date"))
        if (valid_date(created) and valid_date(checked) and not expiry_issue(note, today)
                and not issues.get(note.name) and not supported_by_notes(props)):
            history = section(note.text, "History")
            dates = re.findall(r"(?m)^[ \t]*(?:[-*][ \t]*)?([0-9]{4}-[0-9]{2}-[0-9]{2})\b", history)
            after = max([created, checked] + [date for date in dates if valid_date(date)])
        targets[short(note.name)] = "Current", after
    return targets


def review_scope(notes, project, requested):
    """Match brief headers to one project only. Never widen a search to a name shared by two hubs."""
    owners = collections.defaultdict(set)
    for page in notes.values():
        if page.kind == "projects":
            name = page.name.removeprefix("Project — ").casefold()
            for alias in [name, *as_list(page.props.get("aliases")), *as_list(page.props.get("repos"))]:
                owners[alias.casefold()].add(name)
    canonical = project.casefold()
    if any(len(owners.get(value.casefold(), ())) > 1 for value in (requested, project)):
        die("Ambiguous project name. Use a unique project name or correct the project aliases.")
    scope = {canonical, ALL.casefold()}
    if canonical != ALL.casefold():
        scope.update(alias for alias, names in owners.items() if names == {canonical})
    return scope


def application_receipts(briefs, scope, today, targets):
    """Filter projects before comparing copies. A conflicting copy disqualifies the whole receipt."""
    receipts, excluded, conflicts = {}, 0, set()
    for header, body in briefs:
        if (header[3] or "").casefold() not in scope:
            continue
        outcomes = {(key, result) for key, result in applied_outcomes(body) if key in targets}
        receipt = receipt_id(body)
        if not receipt:
            excluded += bool(outcomes)
            continue
        dates = re.findall(r"^[ \t]*Date[ \t]*:[ \t]*(.*)$", body, re.I | re.M)
        date = dates[0].strip() if len(dates) == 1 else ""
        fingerprint = version_code(header[0] + re.sub(r"^Grounding:.*$", "", body, flags=re.M).strip())
        grounding = "\n".join(re.findall(r"^Grounding:.*$", body, re.M))
        if receipt in receipts:
            prior, _, previous, old = receipts[receipt]
            if prior != fingerprint or (grounding and old and grounding != old):
                conflicts.add(receipt)
            outcomes |= previous
            grounding = grounding or old
        receipts[receipt] = fingerprint, date, outcomes, grounding

    days = collections.defaultdict(dict)
    for receipt, (_, date, outcomes, grounding) in sorted(receipts.items()):
        if not outcomes:
            continue
        if receipt in conflicts or not valid_date(date) or date > today:
            excluded += 1
            continue
        usable = grounding_result(grounding) in ("complete", "missing", "unquoted")
        for key, result in outcomes:
            day = days[key].setdefault(date, dict(date=date, held=[], failed=[], candidate=False))
            day[result].append(receipt)
            after = targets[key][1]
            if result == "held" and after and date > after and usable:
                day["candidate"] = True
    return days, excluded


def review_applications(notes, project, scope, today, briefs):
    targets = application_targets(notes, project, today)
    groups, excluded = application_receipts(briefs, scope, today, targets)
    applications = []
    for key, group in groups.items():
        days = sorted(group.values(), key=lambda day: (not day["failed"], day["date"]))
        for day in days:
            if day["failed"]:
                day["candidate"] = False
        applications.append(dict(id=key, status=targets[key][0], days=days))
    applications.sort(key=lambda row: (not row["days"][0]["failed"], len(row["id"]), row["id"]))
    return dict(schema_version=1, as_of=today, excluded=excluded, applications=applications)


def applications_text(report):
    lines = [f"Reported applications on {report['as_of']}. Failures come first.",
             "Check each candidate against the original brief, conditions and History before counting it.",
             f"Reports excluded for missing, invalid or conflicting receipts or dates: {report['excluded']}."]
    if not report["applications"]:
        lines.append("No matching reports.")
    for row in report["applications"]:
        lines.append(f"{row['id']} [{row['status']}]")
        for day in row["days"]:
            label = " [candidate]" if day["candidate"] else ""
            for result in ("failed", "held"):
                if day[result]:
                    lines.append(f"  {day['date']} {result}{label}: " + ", ".join(day[result]))
    return "\n".join(lines)


def brief_counts(scope, selected=None):
    counts = dict(with_id=0, legacy=0, invalid_id=0, duplicates=0)
    grounding = dict(complete=0, partial=0, zero=0, missing=0, unquoted=0, invalid=0)
    applied, legacy_applied = dict(held=0, failed=0), dict(held=0, failed=0)
    receipts = {}
    for header, body in review_briefs():
        if (header[3] or "").casefold() not in scope:
            continue
        if selected and selected not in body:
            continue
        outcomes, receipt = applied_outcomes(body), receipt_id(body)
        if receipt is None:
            counts["legacy"] += 1
            for _, outcome in outcomes:
                legacy_applied[outcome] += 1
            continue
        if not receipt:
            counts["invalid_id"] += 1
            continue
        result = grounding_result(body)
        if receipt in receipts:
            counts["duplicates"] += 1
            previous, prior_outcomes = receipts[receipt]
            if prior_outcomes != outcomes:
                result, outcomes = "invalid", set()
            elif result == "missing":
                result = previous
            elif previous not in ("missing", result):
                result = "invalid"
        receipts[receipt] = result, outcomes
    if selected:
        if selected not in receipts:
            die("No matching receipt for this project. Check the original add. Do not resubmit.")
        outcome = receipts[selected][0]
        reason = quote_skips().get(receipt_digest(selected), "unknown") if outcome == "missing" else None
        return dict(id=selected, grounding=outcome, reason=reason)
    counts["with_id"] = len(receipts)
    missing = []
    for receipt, (result, outcomes) in receipts.items():
        grounding[result] += 1
        if result == "missing":
            missing.append(receipt)
        for _, outcome in outcomes:
            applied[outcome] += 1
    skips = quote_skips()
    return dict(briefs=counts, grounding=grounding, missing_grounding=sorted(missing),
                grounding_skips={r: skips.get(receipt_digest(r), "unknown") for r in sorted(missing)},
                applied=applied, legacy_applied=legacy_applied)


VERSION_NUMBER = r"[vV]?([0-9]+(?:\.[0-9]+)+)"


def nonempty_receipt(value):
    if not re.fullmatch(r"[a-f0-9]{32}", value):
        raise argparse.ArgumentTypeError("use the 32 hexadecimal characters from Brief ID")
    return value


def page_number(value):
    if not re.fullmatch(r"[0-9]{1,9}", value):
        raise argparse.ArgumentTypeError("use a non-negative integer of up to nine digits")
    return int(value)


def tool_argument(value):
    name, separator, version = value.partition("=")
    if not separator or not name.strip() or not version.strip() or "=" in version:
        raise argparse.ArgumentTypeError("give NAME=VERSION, for example 'Widget CLI=1.2.3'")
    match = re.fullmatch(VERSION_NUMBER, version.strip())
    return " ".join(name.split()), match[1] if match else None


def version_mismatches(tools, actual):
    """Compare only complete, dotted version numbers for exactly the requested names. Never run a tool."""
    recorded = collections.defaultdict(set)
    for tool in tools:
        match = re.fullmatch(r"(.+?) " + VERSION_NUMBER, " ".join(tool.casefold().split()))
        if match and match[1] in actual:
            recorded[match[1]].add(match[2])
    return [dict(tool=label, recorded=sorted(recorded[name]), actual=version)
            for name, (label, version) in actual.items() if name in recorded and version not in recorded[name]]


def entry_finding(note, today, actual):
    """Use the same reasons for a standalone entry and every rule citing it."""
    props = note.props
    tools = as_list(props.get("tools"))
    issue = expiry_issue(note, today)
    reasons = [issue] if issue else []
    if tools and not valid_date(props.get("checked")):
        reasons.append("invalid_checked" if "checked" in props else "missing_checked")
    mismatches = version_mismatches(tools, actual) if actual else []
    if mismatches:
        reasons.append("version_mismatch")
    if not reasons:
        return None
    item = dict(id=short(note.name), status=props["status"], reasons=reasons)
    if issue == "expired":
        item["valid_until"] = props["valid_until"]
    if mismatches:
        item["versions"] = mismatches
    return item


def review_impact(notes, project, today, actual, ignored):
    """Group exact, eligible citations by rule. A version difference alone never withholds advice."""
    ids = journal_id_counts(notes)
    findings, affected = {}, []
    for guide in notes.values():
        if guide.kind != "guidelines" or guide.props.get("status") not in GUIDE_STATES:
            continue
        for key, title, body, sources in eligible_rules(guide, notes):
            issues = []
            for source in sources:
                if source.name not in findings:
                    if not unambiguous_source(source, ids):
                        die("Invalid or ambiguous source ID in --impact. Run journal.py check.")
                    finding = entry_finding(source, today, actual) if visible_entry(source, project) else None
                    if finding and valid_date(source.props.get("checked")):
                        finding["checked"] = source.props["checked"]
                    findings[source.name] = finding
                if findings[source.name]:
                    issues.append(findings[source.name])
            if issues:
                if ids[key] != 1:
                    die("Ambiguous rule ID in --impact. Run journal.py check.")
                affected.append(dict(id=key, status=rule_status(guide, key, title, body), sources=issues,
                                     withheld_by_expiry=any(expiry_issue(source, today) for source in sources)))
    return dict(schema_version=1, scope="eligible_shared_rules", as_of=today, ignored_tools=ignored, rules=affected)


def impact_text(report):
    lines = [f"Shared rules to review on {report['as_of']}: {len(report['rules'])}",
             "Only eligible citations are included. Run journal.py check for broken links.",
             "A version difference alone leaves approvals and retrieval unchanged."]
    if report["ignored_tools"]:
        lines.append(f"Skipped {report['ignored_tools']} unrecognized tool versions.")
    for rule in report["rules"]:
        if rule["withheld_by_expiry"]:
            action = "Withheld by expiry checks. Recheck sources before reuse."
        elif rule["status"] == "Draft":
            action = "Review sources before approval."
        else:
            action = "Check whether the advice still applies."
        lines.append(f"{rule['id']} [{rule['status']}] {action}")
        for source in rule["sources"]:
            reasons = ", ".join(reason.replace("_", " ", 1) for reason in source["reasons"])
            dates = "".join(f", {field} {source[field]}" for field in ("checked", "valid_until") if field in source)
            lines.append(f"  {source['id']} [{source['status']}{dates}]: {reasons}")
            for item in source.get("versions", []):
                lines.append(f"    {item['tool']}: recorded {', '.join(item['recorded'])}, supplied {item['actual']}")
    return "\n".join(lines)


def review_entries(notes, project, today, actual):
    counts = dict(total=0, current=0, with_tools=0, confirmed=0, missing_checked=0)
    suspended, recheck = [], []
    cited = set()
    for guide in notes.values():
        if guide.kind != "guidelines" or guide.props.get("status") not in GUIDE_STATES:
            continue
        for rule, title, body, sources in eligible_rules(guide, notes):
            cited.update(source.name for source in sources)
            stale = [short(source.name) for source in sources if expiry_issue(source, today)]
            if stale:
                suspended.append(dict(id=rule, domain=guide.props.get("domain") or "",
                                      status=rule_status(guide, rule, title, body), sources=stale))
    for note in notes.values():
        if note.kind != "entries" or not visible_entry(note, project):
            continue
        counts["total"] += 1
        props = note.props
        tools = as_list(props.get("tools"))
        unchecked = bool(tools) and not valid_date(props.get("checked"))
        if props.get("status") == "Current":
            counts["current"] += 1
            counts["with_tools"] += int(bool(tools))
            counts["confirmed"] += int(bool(re.fullmatch(r"[1-9]\d{0,3}", str(props.get("confirmed", "")))))
            counts["missing_checked"] += int(unchecked)
        elif note.name not in cited:
            continue
        item = entry_finding(note, today, actual)
        if item:
            recheck.append(item)
    return dict(entries=counts, recheck=recheck, suspended_rules=suspended)


# Order is the priority of a check. Return only the first evidence gap per entry.
QUESTION_CHECKS = {
    "contradicts": "Compare the linked claims and conditions. Can the same input reproduce both results on one version?",
    "source_review": "Read the original sources again. Which part of the conclusion still has independent support?",
    "expired": "Reproduce the original result with current inputs before relying on it again.",
    "invalid_valid_until": "Check the source for its actual deadline before using this advice.",
    "opposite_advice": "Compare conditions first. If they match, test each alternative on the same disposable input.",
    "version_mismatch": "Compare the recorded and supplied versions on the same example. Does the result change?",
    "missing_evidence": "Find the original observation or reproduce the result with a recorded input and output.",
    "unverified": "Test the claim and one case just outside its stated conditions.",
    "missing_checked": "Look for a dated test of the listed tools. If none exists, repeat the check and record the date.",
    "invalid_checked": "Verify the date of the last successful test against the original evidence.",
    "needs_repeat": "Repeat the observation in a fresh session and compare the outcome with the original evidence.",
}


DECISION_GAPS = {"needs_repeat": "decision_scope", "missing_checked": "decision_tools"}
DECISION_CHECKS = {
    "decision_scope": "Read the owner's original choice. Check its scope and whether a later decision replaces it.",
    "decision_tools": "Check the scope of the owner's choice and later instructions. Verify any tool behaviour separately.",
}

DECISION_CONFLICT = ("Compare the owner's instructions, dates and conditions. Check whether a later decision "
                     "replaces an earlier one. Test any technical claim separately.")
DECISION_WARNINGS = {
    "contradicts": DECISION_CONFLICT,
    "opposite_advice": DECISION_CONFLICT,
    "expired": "Check whether the owner renewed or replaced this choice before relying on it.",
    "missing_evidence": "Find the owner's original instruction and the conditions it covered.",
    "unverified": "Check the choice against the owner's instructions. Verify any technical claim separately.",
}


def advice_paragraphs(advice):
    """Keep wrapped qualifications with their instruction. Ignore examples in quotes and code fences."""
    lines, fence, indent, conditional, blank = [], None, 0, False, False
    for line in advice.splitlines():
        item = re.match(r"^ {0,3}(?:[-+*]|[0-9]{1,9}[.)])\s+(?:\[[ xX]\]\s+)?", line)
        content = line[item.end():].strip() if item else line.strip()
        # A list fence can close under the content of a multi-digit numbered item.
        if fence is None:
            marker = FENCE.match(content if item else line)
            if marker:
                fence, indent = marker[1], item.end() if item else 0
        else:
            marker = FENCE.match(line.removeprefix(" " * indent))
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
        # A blank before a Markdown list does not detach it from its introductory condition.
        if not fence and re.match(r"(?i)^(if|when|unless|for|in|on|examples?)\b.*:$", content):
            conditional = True
        elif blank and content and not item and not line[0].isspace():
            conditional = False
        blank = not content
        skip = marker or fence or conditional or blank or content.startswith((">", "#"))
        if lines and (item or skip):
            yield " ".join(lines)
            lines = []
        if not skip:
            lines.append(content)
    if lines:
        yield " ".join(lines)


def advice_sentences(paragraph):
    """A dot in a filename or command does not start a new instruction."""
    start = 0
    # Keep quoted messages and dotted abbreviations such as e.g. inside their sentence.
    tokens = (r'`[^`]+`|"[^"]*"|“[^”]*”|[`"“]|'
              r"(?<!\w)(?:'.*?'(?!\w)|‘.*?’(?!\w)|['‘])|\b(?:[a-zA-Z]\.){2,}|[.!?](?=\s|$)")
    for mark in re.finditer(tokens, paragraph):
        if mark[0] in ('`', '"', '“', "'", "‘"):  # An unmatched delimiter makes the rest ambiguous.
            return
        if mark[0] not in ".!?":
            continue
        if mark[0] != "?":
            yield paragraph[start:mark.start()].strip()
        start = mark.end()
    yield paragraph[start:].strip()


# Only compare a named action on the same literal subject. Retain case, flags and paths.
ADVICE_ACTIONS = {
    "use": ("use", True), "avoid": ("use", False), "avoid using": ("use", False),
    "enable": ("enable", True), "disable": ("enable", False),
    "turn on": ("enable", True), "turn off": ("enable", False),
    "include": ("include", True), "exclude": ("include", False),
    "keep": ("keep", True), "remove": ("keep", False), "delete": ("keep", False),
    "allow": ("allow", True), "block": ("allow", False),
    "run": ("run", True), "skip": ("run", False),
}


def advice_direction(sentence):
    match = re.fullmatch(r"(?:you (?:must|should) )?(?:(always|never|do not|don['’]t|not) )?"
                         r"(avoid using|turn on|turn off|[a-z]+) (.+)", sentence, re.I)
    if not match:
        return None
    prefix, verb, subject = match.groups()
    verb = verb.casefold()
    if verb == "set":
        setting = re.fullmatch(r"(\S+) to `?(true|false|on|off)`?", subject)
        if not setting:
            return None
        subject, value = setting.groups()
        action = "boolean" if value in ("true", "false") else "switch"
        positive = value in ("true", "on")
    elif verb in ADVICE_ACTIONS:
        action, positive = ADVICE_ACTIONS[verb]
    else:
        return None
    if re.fullmatch(r"`[^`]+`", subject):
        subject = subject[1:-1]
    else:
        subject = re.sub(r"(?<!\S)`([^\s`]+)`(?!\S)", r"\1", subject)
    task = action, subject
    negative = (prefix or "").casefold() not in ("", "always")
    return task, positive != negative


def advice_directions(advice):
    """Index complete English directives. Abstain if the entry gives both directions for one action."""
    if len(advice) > 8192:
        return {}
    found = {}
    for paragraph in advice_paragraphs(advice):
        for sentence in advice_sentences(paragraph):
            direct = advice_direction(sentence)
            if not direct:
                continue
            task, direction = direct
            if found.setdefault(task, direction) != direction:
                found[task] = None
    return {task: direction for task, direction in found.items() if direction is not None}


def evidence_gap(note, evidence, issues, today, actual):
    finding = entry_finding(note, today, actual)
    reasons = set(finding["reasons"]) if finding else set()
    if issues.get(note.name):
        reasons.add("source_review")
    if not evidence:
        reasons.add("missing_evidence")
    if "checked" in note.props and not valid_date(note.props["checked"]):
        reasons.add("invalid_checked")
    if note.props.get("confidence") == "Unverified":
        reasons.add("unverified")
    if note.props.get("confidence") == "Observed" and not re.fullmatch(r"[1-9]\d{0,3}", str(note.props.get("confirmed", ""))):
        reasons.add("needs_repeat")
    return next((reason for reason in QUESTION_CHECKS if reason in reasons), None)


def review_questions(notes, project, today, actual, args):
    """Offer tests, never verdicts. Keep note contents and other projects out of both output formats."""
    ids = journal_id_counts(notes)
    entries = {}
    for note in notes.values():
        if note.kind == "entries" and note.props.get("status") == "Current" and visible_entry(note, project):
            if not unambiguous_source(note, ids):
                die("Invalid or ambiguous entry ID in --questions. Run journal.py check.")
            entries[short(note.name)] = note

    issues = relation_issues(notes, today)
    questions, decisions, directions = {}, {}, {}
    coverage = dict(visible=len(entries), eligible=0, recognized=0, instructions=0)
    for key in sorted(entries, key=number):
        note = entries[key]
        for target in as_list(note.props.get("contradicts")):
            if target != key and target in entries:
                questions[tuple(sorted((key, target), key=number))] = "contradicts"
        body = sections(note.text)
        gap = evidence_gap(note, body.get("Evidence"), issues, today, actual)
        # Classify only the highest-priority gap. A correction can be a technical lesson.
        props = note.props
        if gap in DECISION_GAPS and props.get("entry_type") == "Decision" and props.get("confidence") == "Observed":
            decisions[key,] = DECISION_GAPS[gap]
        elif gap:
            questions[key,] = gap
        if issues.get(note.name) or expiry_issue(note, today):
            continue
        if not props.get("domain") or not props.get("applies_when"):
            continue
        coverage["eligible"] += 1
        direct = advice_directions(body.get("What to do", ""))
        if direct:
            coverage["recognized"] += 1
            coverage["instructions"] += len(direct)
            scope = (str(props["domain"]), str(props["applies_when"]), tuple(sorted(as_list(props.get("tools")))))
            group = directions.setdefault(scope, {})
            for task, direction in direct.items():
                # Keep the first visible ID per side instead of comparing every pair.
                sides = group.setdefault(task, {})
                sides.setdefault(direction, key)
                if len(sides) == 2:
                    questions.setdefault(tuple(sides.values()), "opposite_advice")
    checks = QUESTION_CHECKS
    if args.owner_decisions:
        questions, checks = decisions, DECISION_CHECKS
    priority = {reason: rank for rank, reason in enumerate(checks)}
    ordered = sorted(questions, key=lambda keys: (priority[questions[keys]], tuple(map(number, keys))))
    offset = args.offset or 0
    page = ordered if args.all else ordered[offset:offset + (args.limit or 20)]
    shown = []
    for keys in page:
        reason = questions[keys]
        check = checks[reason]
        if reason in DECISION_WARNINGS and any(entries[key].props.get("entry_type") == "Decision" for key in keys):
            check = DECISION_WARNINGS[reason]
        shown.append(dict(ids=keys, reason=reason, check=check))
    remaining = max(0, len(ordered) - offset - len(shown))
    ignored = sum(version is None for _, version in args.tool)
    if args.json:
        emit(json.dumps(dict(schema_version=1, as_of=today, ignored_tools=ignored, total=len(ordered), offset=offset,
                             coverage=coverage, decision_count=len(decisions), questions=shown, remaining=remaining)))
        return
    title = "Owner decisions" if args.owner_decisions else "Suggested checks"
    lines = [f"{title} on {today}: {len(shown)} of {len(ordered)}. Possible conflicts need human review.",
             f"Recognized {coverage['instructions']} instructions in {coverage['recognized']} of "
             f"{coverage['eligible']} eligible entries ({coverage['visible']} visible)."]
    if ignored:
        lines.append(f"Skipped {ignored} unrecognized tool versions.")
    if decisions and not args.owner_decisions:
        lines.append(f"Owner decisions listed separately: {len(decisions)}. Use --questions --owner-decisions with the same filters.")
    for item in shown:
        lines.append(f"{', '.join(item['ids'])} [{item['reason'].replace('_', ' ')}] {item['check']}")
    if remaining:
        lines.append(f"{remaining} more checks. Repeat with --offset {offset + len(shown)} and the same filters.")
    emit("\n".join(lines))


def review(args):
    """Read the selected project's evidence without logging the review or creating a lock file."""
    today = dt.date.today().isoformat()
    actual = {name.casefold(): (name, version) for name, version in args.tool if version}
    ignored = sum(version is None for _, version in args.tool)
    if args.owner_decisions and not args.questions:
        die("Use --owner-decisions only with --questions.")
    paging = args.limit is not None or args.offset is not None
    if (args.all or paging) and not args.questions:
        die("Use --all, --limit and --offset only with --questions.")
    if args.all and paging:
        die("Use --all without --limit or --offset.")
    if args.limit is not None and not 1 <= args.limit <= 200:
        die("Use --limit between 1 and 200.")
    if args.applications:
        if args.questions or args.impact or args.receipt or args.transcript or args.tool:
            die("Use --applications separately from --questions, --impact, --receipt, --transcript and --tool.")
        with locked(read_only=True):
            notes = load_wiki(("entries", "guidelines", "projects"))
            project, _ = current_project(notes, args.project, strict=True)
            scope = review_scope(notes, project, args.project)
            report = review_applications(notes, project, scope, today, review_briefs())
        emit(json.dumps(report) if args.json else applications_text(report))
        return
    if args.questions:
        if args.impact or args.receipt or args.transcript:
            die("Use --questions separately from --impact, --receipt and --transcript.")
        if any(version and version != actual[name.casefold()][1] for name, version in args.tool):
            die("Use one version per tool in --questions. Run separate reviews for different environments.")
        with locked(read_only=True):
            notes = load_wiki(("entries", "guidelines", "projects"))
            project, _ = current_project(notes, args.project, strict=True)
        review_questions(notes, project, today, actual, args)
        return
    if args.impact:
        if args.receipt or args.transcript:
            die("Use --impact separately from --receipt and --transcript.")
        if any(version and version != actual[name.casefold()][1] for name, version in args.tool):
            die("Use one version per tool in --impact. Run separate reviews for different environments.")
        with locked(read_only=True):
            notes = load_wiki(("entries", "guidelines", "projects"))
            project, _ = current_project(notes, args.project, strict=True)
            report = review_impact(notes, project, today, actual, ignored)
        emit(json.dumps(report, ensure_ascii=False) if args.json else impact_text(report))
        return
    if args.transcript and not args.receipt:
        die("Use --transcript with --receipt ID and the original local transcript.")
    notes = load_wiki()
    project, _ = current_project(notes, args.project, strict=True)
    with locked(read_only=True):  # A claim or archive must not move a batch between the two directory scans.
        scope = review_scope(notes, project, args.project) if args.receipt else {project.casefold(), ALL.casefold()}
        briefs = brief_counts(scope, args.receipt)
        if args.transcript:
            bodies = [b for h, b in review_briefs() if (h[3] or "").casefold() in scope
                      and receipt_id(b) == args.receipt]
            if len(bodies) != 1 or not args.transcript.is_file():
                die("A replay needs one visible brief and a local transcript file.")
    if args.receipt:
        reason = briefs["reason"]
        line = f"Quote check: {briefs['grounding']}."
        if reason:
            line += f" Reason: {reason}. {SKIP_REASONS.get(reason, 'Check the hook settings.')} Do not resubmit."
        if args.transcript:
            rows = transcript_rows(args.transcript, {}, args.receipt)
            result = compare_quotes(rows, args.receipt, bodies[0], replay=True)
            if result is None:
                die("No usable tool output before the receipt.")
            briefs["replay"] = result
            missing = result["unmatched"]
            line += f" Replay matched {result['total'] - len(missing)} of {result['total']} quotes."
            if missing:
                line += " Unmatched positions: " + ", ".join(map(str, missing)) + "."
        emit(json.dumps(briefs) if args.json else line)
        return
    report = dict(project=project, as_of=today, ignored_tools=ignored, searches=search_counts(),
                  **briefs, **review_entries(notes, project, today, actual))
    if args.json:
        emit(json.dumps(report, ensure_ascii=False))
        return
    emit(review_text(report))


def review_text(report):
    entries, briefs, checks = report["entries"], report["briefs"], report["grounding"]
    lines = [
        f"Review for {report['project']} and shared knowledge on {report['as_of']}",
        f"Entries: {entries['total']} total, {entries['current']} current, {entries['confirmed']} current with confirmations.",
        f"Current entries with tools: {entries['with_tools']} ({entries['missing_checked']} without a valid checked date).",
        f"Briefs: {briefs['with_id']} unique receipts, {briefs['duplicates']} duplicate copies, "
        f"{briefs['legacy']} legacy without ID, {briefs['invalid_id']} invalid IDs.",
        f"Quote checks: {checks['complete']} complete, {checks['partial']} partial, {checks['zero']} with no matches, "
        f"{checks['missing']} missing, {checks['unquoted']} with nothing quoted, {checks['invalid']} invalid.",
    ]
    for label, key in (("Applied", "applied"), ("Legacy Applied", "legacy_applied")):
        lines.append(label + ": " + ", ".join(f"{n} {name}" for name, n in report[key].items()))
    if report["missing_grounding"]:
        for receipt, reason in report["grounding_skips"].items():
            lines.append(f"Missing Grounding for Brief ID: {receipt} ({reason}). {SKIP_REASONS.get(reason, '')}".rstrip())
        lines.append("Check original evidence. Never resubmit a saved brief just to trigger the hook.")
    lines.append("Anonymous searches across the vault (retries cannot be linked to earlier searches)")
    for op in ("find", "retry"):
        sample = report["searches"][op]
        lines.append(f"  {op}: {sample['calls']} calls, {sample['empty']} without results")
    if report["ignored_tools"]:
        lines.append(f"Skipped {report['ignored_tools']} unrecognized tool versions.")
    lines.append(f"Rules withheld for curator review: {len(report['suspended_rules'])}")
    for rule in report["suspended_rules"]:
        lines.append(f"  {rule['id']} [{rule['domain'] or 'no domain'}, {rule['status']}]: " + ", ".join(rule["sources"]))
    lines.append(f"Entries to recheck: {len(report['recheck'])}")
    unchecked = collections.defaultdict(list)
    for item in report["recheck"]:
        if item["reasons"] == ["missing_checked"]:
            unchecked[item["status"]].append(item["id"])
            continue
        reasons = ", ".join(reason.replace("_", " ", 1) for reason in item["reasons"])
        date = f" (valid_until {item['valid_until']})" if "valid_until" in item else ""
        lines.append(f"  {item['id']} [{item['status']}]: {reasons}{date}")
        for version in item.get("versions", []):
            lines.append(f"    Check compatibility of {version['tool']} {version['actual']}. Recorded versions: "
                         + ", ".join(version["recorded"]))
    for status, ids in sorted(unchecked.items()):
        lines.append(f"  {status} entries missing checked ({len(ids)}): " + ", ".join(sorted(ids, key=number)))
    return "\n".join(lines)


def note_use_lines(titles, hidden, rows, applied):
    """One line for each note with a recorded use. `titles` holds the notes to name, `hidden` the IDs of other projects."""
    counts, last = collections.Counter((key, action) for _, action, key in rows), {}
    for date, _, key in rows:
        last[key] = max(date, last.get(key, date))
    counts.update(applied)
    used = {key for key, _ in counts}
    lines = []
    for key in sorted(used & titles.keys(), key=lambda key: (-counts[key, "suggested"], -counts[key, "opened"], key)):
        numbers = ", ".join(f"{name} {counts[key, name]}" for name in (*NOTE_ACTIONS, "held", "failed"))
        lines.append(f"{key} {cut(titles[key], 80)}: {numbers}" + (f" (last used {last[key]})" if key in last else ""))
    unused = len(titles.keys() - used)
    lines += [f"{unused} notes have no recorded use."] if unused else []
    elsewhere = len(used & hidden)
    lines += [f"{elsewhere} more in other projects (--all-projects)."] if elsewhere else []
    missing = len(used - titles.keys() - hidden)
    lines += [f"{missing} recorded IDs are not named: deleted notes, retired rules or rules without a valid source."] if missing else []
    return lines


def note_report(args):
    """Show which notes reached an agent and what the briefs say about them."""
    if args.log:
        with locked():
            if args.log == "off":
                write(NOTE_USE_OFF, "")
            else:
                inside(NOTE_USE_OFF).unlink(missing_ok=True)
    with locked(read_only=True):  # A claim or archive must not move a batch between the two directory scans.
        notes = load_wiki(("entries", "guidelines", "projects"))
        applied = applied_by_note(body for _, body in review_briefs())
    project, _ = current_project(notes, args.project)
    titles, hidden = {}, set()
    for note in notes.values():
        if note.kind == "guidelines":
            titles.update((rule, title) for rule, title, _, _ in eligible_rules(note, notes))
        elif note.kind == "entries" and (args.all_projects or visible_entry(note, project)):
            titles[short(note.name)] = str(note.props.get("title", ""))
        elif note.kind == "entries":
            hidden.add(short(note.name))
    rows = list(note_use_rows())
    since = f"since {min(date for date, _, _ in rows)}" if rows else "not recorded yet"
    lines = [f"Suggested and opened: {since}. Held and failed: from all briefs. Counts cover the whole vault."]
    lines += note_use_lines(titles, hidden, rows, applied)
    searches = collections.Counter(command for command, *_ in usage_rows())
    total = sum(searches[name] for name in ("prompt", "prompt_budget", "prompt_error"))
    lines.append(f"Prompt searches: {total}, stopped at the time limit: {searches['prompt_budget']}, failed: {searches['prompt_error']}.")
    lines.append("The log is off. Earlier rows stay in tools/note-use.tsv until you delete the file. Turn it on with stats --notes --log on."
                 if NOTE_USE_OFF.exists() else "The log is on. Turn it off with stats --notes --log off.")
    emit("\n".join(lines))


def stats(args):
    if args.notes:
        return note_report(args)
    if args.log or args.project or args.all_projects:
        die("Use --log, --project and --all-projects with --notes.")
    limits = active_thresholds(saved_thresholds())
    notes = load_wiki()
    count = {}
    for note in notes.values():
        key = f"{note.kind} {note.props.get('status', '')}".strip()
        count[key] = count.get(key, 0) + 1
    print("; ".join(f"{key}: {value}" for key, value in sorted(count.items())))
    print("briefs waiting: {}, oldest {:.0f} h".format(*inbox_state(limits)))
    print(f"stopped imports: {len(stopped_imports())}")
    ready = {}
    for note in notes.values():
        if (note.kind == "entries" and note.props.get("status") == "Current" and ALL in as_list(note.props.get("projects"))
                and not supported_by_notes(note.props)):
            domain = note.props.get("domain") or "no domain"
            ready[domain] = ready.get(domain, 0) + 1
    due = [f"{domain} ({total})" for domain, total in sorted(ready.items())
           if total >= limits["entries_per_domain"] and domain != "no domain"]
    print("CONSOLIDATE: " + (", ".join(due) or "none"))
    shared = [f"{short(note.name)} ({', '.join(as_list(note.props.get('projects')))})" for note in sorted(notes.values(), key=lambda n: number(n.name))
              if note.kind == "entries" and note.props.get("status") == "Current"
              and ALL not in as_list(note.props.get("projects")) and len(as_list(note.props.get("projects"))) >= 2]
    print("PROMOTE: " + (", ".join(shared) or "none"))
    usage = collections.defaultdict(list)
    with contextlib.suppress(OSError):
        for command, date, hits, size, elapsed in usage_rows():
            usage[command].append((date, hits, size, elapsed))
    for command in ("find", "retry", "read", "context", "prompt", "prompt_budget", "prompt_error", "notice"):
        sample = usage[command]
        n = len(sample)
        if not n:
            continue
        durations = sorted(item[3] for item in sample if item[3] is not None)
        timing = ""
        if durations:
            p95 = durations[(95 * len(durations) - 1) // 100]
            timing = f", p95 {p95} ms ({len(durations)} timed)"
        empty = sum(not item[1] for item in sample)
        size = sum(item[2] for item in sample)
        print(f"{command}: {n} calls since {sample[0][0]}, {empty} without results, "
              f"{size} output characters (~{round(size / 4)} tokens total){timing}")


# ---------- new releases ----------

def release_order(version):
    """Compare releases by number. A pre-release comes before the release with the same numbers."""
    match = RELEASE.match(version)
    return *map(int, match.groups()), match.end() == len(version)


def newer(version):
    return bool(version) and release_order(version) > release_order(VERSION)


def valid_update_choice(key, value):
    if key == "check":
        return type(value) is bool
    if not isinstance(value, str):
        return False
    if key in ("answered", "tried", "shown"):
        with contextlib.suppress(ValueError):
            return dt.datetime.strptime(value, MOMENT).strftime(MOMENT) == value
        return False
    return key in ("latest", "skipped") and RELEASE.fullmatch(value) is not None


def read_update_file():
    return read_choices(UPDATE, valid_update_choice)


def save_update_file(fields):
    """Change these fields and keep the others. The caller holds the lock."""
    saved = read_update_file()
    changed = {**saved, **fields}
    if changed != saved:
        write(UPDATE, json.dumps(changed, indent=2, sort_keys=True) + "\n")
    return changed


def choose(fields, *, repair=False):
    """Save what the owner decided or asked for. Only a new choice about the check can replace a damaged file."""
    with locked():
        try:
            return save_update_file(fields)
        except ValueError:
            if not repair or UPDATE.is_symlink():
                die("Invalid tools/update.json. Write it again with update --check on or update --check off.")
            write(UPDATE, json.dumps(fields, indent=2, sort_keys=True) + "\n")
            return fields


def utc_now():
    return dt.datetime.now(dt.timezone.utc).strftime(MOMENT)


def request_due(state, now):
    """A good answer lasts until the next day. A failed attempt waits, and one from the future does not count."""
    if not state.get("check", True) or state.get("answered", "")[:10] == now[:10]:
        return False
    tried = state.get("tried")
    if not tried or tried > now:
        return True
    return dt.datetime.strptime(now, MOMENT) - dt.datetime.strptime(tried, MOMENT) >= dt.timedelta(hours=RETRY_HOURS)


def notice_due(state, now):
    """Name a newer release once a day, unless the owner turned the check off or does not want that release."""
    latest = state.get("latest")
    return state.get("check", True) and newer(latest) and latest != state.get("skipped") and state.get("shown", "")[:10] != now[:10]


def claim_turn(due, field, now):
    """Write down that this command makes the request or shows the notice. False when another session was first."""
    if not due(read_update_file(), now):
        return False  # The usual case takes no lock.
    with locked(blocking=False):
        if not due(read_update_file(), now):
            return False
        save_update_file({field: now})
        return True


def newer_release():
    """Return a release that the owner should hear about now, or "". A search must never fail or wait for this."""
    now = utc_now()
    with contextlib.suppress(ValueError, OSError, SystemExit):  # A damaged file, a vault that cannot be written or a link.
        if claim_turn(request_due, "tried", now):
            with contextlib.suppress(NoAnswer):
                latest = latest_release()
                with locked(blocking=False):
                    save_update_file({"latest": latest, "answered": now})
        if claim_turn(notice_due, "shown", now):
            return read_update_file()["latest"]
    return ""


class NoAnswer(Exception):
    """Why the latest release is unknown, in our words. Text from the network never reaches an agent."""


def ask_github():
    """Return the status and the address of the latest release. GitHub sends it as a redirect, which is not followed."""
    import http.client
    import ssl
    import urllib.error
    import urllib.request

    class Stay(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *_):
            return None

    request = urllib.request.Request(f"{RELEASES}/latest", method="HEAD", headers={"User-Agent": "agent-journal"})
    try:
        with urllib.request.build_opener(Stay).open(request, timeout=REQUEST_SECONDS) as reply:
            return reply.status, ""
    except urllib.error.HTTPError as reply:
        with reply:
            return reply.code, reply.headers.get("Location", "")
    except (OSError, http.client.HTTPException, ValueError) as error:
        if isinstance(getattr(error, "reason", error), ssl.SSLError):
            raise NoAnswer("The secure connection to GitHub failed. Check the certificates of this Python.") from None
        raise NoAnswer("GitHub cannot be reached from here.") from None


def latest_release():
    """Return the numbers of the latest release within the time limit, or raise NoAnswer."""
    import threading

    result = []

    def ask():
        try:
            result.append(ask_github())
        except NoAnswer as error:
            result.append(error)
        except Exception:  # For example a Python without ssl. A search must not end or print a trace because of this request.
            result.append(NoAnswer("This Python cannot make the request."))

    # The lookup of a name has no time limit of its own, and a slow answer can restart the limit of a connection.
    thread = threading.Thread(target=ask, daemon=True)
    try:
        thread.start()
    except RuntimeError:
        raise NoAnswer("The system refused to start the request.") from None
    thread.join(REQUEST_SECONDS)
    if not result:
        raise NoAnswer(f"GitHub did not answer within {REQUEST_SECONDS:g} seconds.")
    if isinstance(result[0], NoAnswer):
        raise result[0]
    status, address = result[0]
    match = re.fullmatch(re.escape(f"{RELEASES}/tag/v") + f"({RELEASE.pattern})", address)
    if not match:
        raise NoAnswer(f"GitHub did not name a release of this project (status {status}).")
    return match[1]


def update_lines(state, choice=False):
    """Say what is installed and what the owner chose. After a choice, do not tell the agent to ask again."""
    latest = state.get("latest")
    lines = [f"Installed: {VERSION}", f"Latest release: {latest}, read {state.get('answered', 'at an unknown time')}" if latest else "Latest release: unknown"]
    if newer(latest):
        lines.append(f"{RELEASES}/tag/v{latest}")
        if state.get("skipped") == latest:
            lines.append(f"The owner chose to skip {latest}.")
        elif not choice:
            lines.append("A newer release exists. Follow \"A new release\" in the journal skill: say what it changes and ask before installing it.")
    elif latest:
        lines.append("There is nothing to install.")
    lines.append("Daily check: on. Turn it off with update --check off." if state.get("check", True) else
                 "Daily check: off. Turn it on with update --check on.")
    return lines


def update(args):
    """Ask for the latest release now, or save a choice without any request."""
    problem = ""
    if args.check:
        state = choose({"check": args.check == "on"}, repair=True)
    elif args.skip is not None:
        latest = choose({}).get("latest")
        if args.skip != latest or not newer(latest):
            die("Only the newer release that update shows can be skipped. Run update first.")
        state = choose({"skipped": latest})
    else:
        state = choose({})
        try:
            latest, now = latest_release(), utc_now()
            # The owner hears about it now, so no search repeats it today.
            state = choose({"latest": latest, "answered": now, **({"shown": now} if newer(latest) else {})})
        except NoAnswer as error:
            problem = str(error)
    print("\n".join(update_lines(state, choice=args.check is not None or args.skip is not None)))
    if problem:
        die(problem, 1)


# ---------- work that two agents share ----------

def work_id(text):
    if not re.fullmatch(r"(?i)WRK-[1-9]\d{0,5}", text):
        raise argparse.ArgumentTypeError("write the ID of a piece of work, such as WRK-12")
    return text.upper()


def work_code(text):
    """Name one version of a file, so that an agent cannot replace a change that it has not read."""
    return hashlib.sha256(text.encode("utf-8", "surrogateescape")).hexdigest()[:8]


def code_line(key, text):
    """The post-tool hook reads this line to know which version a session has seen."""
    return f"{key} code: {work_code(text)}"


def open_work():
    """The open pieces of work, latest change first. A file that also has an archived copy was closed by an interrupted command."""
    notes = []
    for path in WORK.glob("WRK-*.md"):
        if not (WORK_ARCHIVE / path.name).exists():
            with contextlib.suppress(OSError):  # Another session can close it meanwhile. check names a file that nobody can read.
                notes.append(Note(path, load(path)))
    return sorted(notes, key=lambda note: str(note.props.get("updated")), reverse=True)


def in_project(note, project, pages):
    """A project can get its page or another name after the work was opened."""
    saved = str(note.props.get("project") or "")
    return bool(saved) and current_project(pages, saved)[0].casefold() == project.casefold()


def work_title(note):
    return (re.search(r"(?m)^# (.+)$", note.text) or [None, note.name])[1]


def open_work_line(notes):
    """Name the open work of a project above a search result, so that a new session learns that it can continue it."""
    shown = "; ".join(f"{cut(hide(work_title(note)), 70)} ({cut(hide(note.props.get('author')), 20)}, {ago(note.props.get('updated'))})" for note in notes[:3])
    return f"Open work in this project: {shown}" + (f"; {len(notes) - 3} more" if len(notes) > 3 else "") + ". See: journal.py work list"


def finish_closes():
    """Complete a close that stopped between its two steps. Call it with the lock held.

    A copy that a person brought back from the archive says when it was closed. It stays, and check reports it.
    """
    for path in WORK.glob("WRK-*.md"):
        if (WORK_ARCHIVE / path.name).exists() and not properties(load(path)).get("closed"):
            inside(path).unlink()


def next_work_number():
    """One more than the highest number ever given, also after the removal of a project."""
    saved = load(WORK_NUMBER).strip() if WORK_NUMBER.exists() else ""
    used = [int(path.stem[4:]) for folder in (WORK, WORK_ARCHIVE) for path in folder.glob("WRK-*.md") if path.stem[4:].isdigit()]
    return max([int(saved) if saved.isdigit() else 0, *used]) + 1


def work_place():
    """What Git says about the current folder. The next agent compares it with what it finds."""
    def git(*command):
        try:
            done = subprocess.run(("git", "--no-optional-locks", *command), capture_output=True, text=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return done.stdout.strip() if done.returncode == 0 else None

    folder = git("rev-parse", "--show-toplevel")
    if not folder:
        with contextlib.suppress(FileNotFoundError):  # The folder was deleted while the session was open.
            folder = str(Path.cwd())
        return {"folder": folder or "unknown", "branch": "none", "commit": "none", "uncommitted": "unknown"}
    changes = git("status", "--porcelain")
    return {"folder": folder, "branch": git("branch", "--show-current") or "none", "commit": git("rev-parse", "--short", "HEAD") or "none",
            "uncommitted": "unknown" if changes is None else str(len(changes.splitlines()))}


def place_line(place):
    if (place.get("branch"), place.get("commit")) == ("none", "none"):
        return f"folder {place.get('folder')}, where Git gave no answer"
    return (f"branch {place.get('branch')}, commit {place.get('commit')}, files not committed: {place.get('uncommitted')}, "
            f"folder {place.get('folder')}")


def work_parts(text, needed, optional=()):
    """Read the labelled parts that an agent sends, in their order. Refuse what would break the file or hide a change."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    pieces = re.split(r"(?m)^(" + "|".join(WORK_PARTS) + r"):", text)
    labels, values = pieces[1::2], [value.strip() for value in pieces[2::2]]
    problems = [f"missing '{label}:'" for label in needed if label not in labels]
    if pieces[0].strip():
        problems.append("start with a label: " + ", ".join(f"'{label}:'" for label in (*needed, *optional)))
    if not labels and not needed:
        problems.append("nothing to change")
    for label, value in zip(labels, values):
        limit = WORK_PARTS[label]
        if label not in (*needed, *optional):
            problems.append(f"'{label}:' does not belong to this command")
        elif labels.count(label) > 1 and not label.endswith(" decided"):
            problems.append(f"duplicate '{label}:'")
        elif not value:
            problems.append(f"empty '{label}:'")
        elif len(value) > limit:
            problems.append(f"'{label}:' has {len(value):,} characters, the limit is {limit:,}; keep what the next agent needs")
        if re.search(r"(?m)^ {0,3}(#{1,6} |---\s*$|```|~~~)", value) or re.search(f"[{CONTROL}]", re.sub(r"[\n\t]", "", value)):
            problems.append(f"'{label}:' holds a heading, a code block or control characters")
        if label == "Plan" and not all(re.match(r"- \[[ x]\] \S|  ", line) for line in value.split("\n") if line.strip()):
            problems.append("write each step of the plan as '- [ ] step', or '- [x] step' when it is done")
    if problems:
        die("Refused: " + "; ".join(dict.fromkeys(problems)) + ".")
    if SECRETS.search(text):
        die("Refused: it holds text that looks like a credential. Describe it without the value.", 3)
    return list(zip(labels, values))


def with_facts(text, facts):
    """Set these fields of the frontmatter and leave every other line as it is."""
    head, body = split_note(text)
    for key, value in facts.items():
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}\n"
        head, found = re.subn(rf"(?m)^{key}:.*\n", lambda _, line=line: line, head, count=1)
        head = head if found else head[:-len("---\n")] + line + "---\n"
    return head + body


def changed_work(text, parts, agent, place):
    """Return the file with the new parts. A decision joins the earlier ones, any other part replaces the old one."""
    now = utc_now()
    clients = [name for name in str(properties(text).get("clients", "")).split(", ") if name]
    text = with_facts(text, {"updated": now, "author": agent, "clients": ", ".join(dict.fromkeys([*clients, agent])), **place})
    order = [label for label in WORK_PARTS if label != "Agent decided"]
    for label, value in sorted(parts, key=lambda part: order.index(part[0].replace("Agent", "Owner"))):  # Decisions keep the order of the agent.
        if label.endswith(" decided"):
            line = f"- {now} {agent}, {'the owner' if label.startswith('Owner') else 'the agent'} decided: {' '.join(value.split())}"
            earlier = section(text, "Decisions")
            text = replace_section(text, "Decisions", f"{earlier}\n{line}" if earlier else line)
        else:
            text = replace_section(text, label, value)
    return text


def minutes_since(moment):
    """The age of a saved time, or None if it is damaged."""
    with contextlib.suppress(ValueError):
        then = dt.datetime.strptime(str(moment), MOMENT).replace(tzinfo=dt.timezone.utc)
        return int((dt.datetime.now(dt.timezone.utc) - then).total_seconds() // 60)
    return None


def ago(moment):
    minutes = minutes_since(moment)
    if minutes is None:
        return "at an unknown time"
    if minutes < 2:
        return "just now"
    return f"{minutes} min ago" if minutes < 120 else f"{minutes // 60} h ago" if minutes < 48 * 60 else f"{minutes // 1440} days ago"


def changeable(key, code):
    """The open file, if the agent has read its latest version."""
    path = WORK / f"{key}.md"
    if (WORK_ARCHIVE / path.name).exists():
        die(f"Refused: {key} is closed. Open a new piece of work and name {key} in its goal.")
    if not path.exists():
        die(f"No piece of work {key}. Run work list.")
    text = load(inside(path))
    if work_code(text) != code.lower():
        props = properties(text)
        die(f"Refused: {props.get('author')} changed {key} {ago(props.get('updated'))}. Run work read {key}, compare it with your change, then repeat with the new code.")
    return path, text


def session_key(client, event):
    session = event.get("session_id") or event.get("sessionId")
    return session_digest(f"{client}\0{session}") if isinstance(session, str) and session else ""


FOLLOWED = re.compile(r"([0-9a-f]{32}) (WRK-[1-9]\d{0,5}) ([0-9a-f]{8}) (\d+)")


def followed_work(who, versions=None, expected=None):
    """Return what a session has seen of each piece of work: the code and the number of decisions. First record `versions`.

    None ends the following. With `expected`, a row that another hook of the same session has changed meanwhile stays.
    """
    with session_cache("work") as cache:
        if cache is None:
            return {}
        lines = cache.read(MAX_FOLLOWED * 64).decode("ascii", "replace").splitlines()
        rows = {(match[1], match[2]): (match[3], int(match[4])) for match in map(FOLLOWED.fullmatch, lines) if match}
        for key, seen in (versions or {}).items():
            if expected is None or rows.get((who, key)) == expected.get(key):
                rows.pop((who, key), None)  # The latest row goes last, and the oldest ones leave first.
                if seen:
                    rows[who, key] = seen
        if versions:
            cache.seek(0)
            cache.write("".join(f"{owner} {key} {code} {count}\n" for (owner, key), (code, count) in list(rows.items())[-MAX_FOLLOWED:]).encode("ascii"))
            cache.truncate()
        return {key: seen for (owner, key), seen in rows.items() if owner == who}


def decisions_of(text):
    return [line for line in section(text, "Decisions").split("\n") if line.startswith("- ")]


def follow_own_work(event, client):
    """A session follows the work that it opens, reads or changes, and does not hear about its own changes."""
    who = session_key(client, event)
    if client == "copilot" or not who or not re.search(r"\bwork\s+(?:open|update|read|close)\b", tool_command(event)):
        return
    output = "\n".join(outputs(tool_result(event)))
    versions = {}
    for key, code in re.findall(r"(?m)^(WRK-[1-9]\d{0,5}) code: ([0-9a-f]{8})\r?$", output):
        path = WORK / f"{key}.md"
        text = load(path) if path.exists() else ""
        if work_code(text) == code:  # The command can have used another vault, where the same ID is another piece of work.
            versions[key] = code, len(decisions_of(text))
    for key in re.findall(r"(?m)^Closed (WRK-[1-9]\d{0,5})\.", output):
        if (WORK_ARCHIVE / f"{key}.md").exists():
            versions[key] = None
    if versions:
        followed_work(who, versions)


def work_notice(client, event, room):
    """Name the followed work that another session changed, in up to two lines. Return the text, what it reports and what was seen before."""
    who = session_key(client, event)
    if client == "copilot" or not who or not WORK.is_dir():
        return "", {}, {}
    started, lines, versions, followed = time.perf_counter(), [], {}, {}
    with contextlib.suppress(OSError):
        followed = followed_work(who)
    for key, (code, count) in followed.items():
        with contextlib.suppress(OSError):  # One unreadable file must not hide the others.
            path = next((path for path in (WORK_ARCHIVE / f"{key}.md", WORK / f"{key}.md") if path.exists()), None)
            text = load(path) if path else ""
            if path is None or work_code(text) == code:
                continue
            line = news_line(Note(path, text), count)
            if len("\n".join([*lines, line])) <= room:
                lines.append(line)
                versions[key] = None if path.parent == WORK_ARCHIVE else (work_code(text), len(decisions_of(text)))
    if lines:
        record_usage("notice", len(lines), len("\n".join(lines)), started)
    return "\n".join(lines), versions, followed


def news_line(note, seen):
    """Say what another session did last. A new decision matters more than any step, and the owner's more than the agent's."""
    closed, new = note.path.parent == WORK_ARCHIVE, decisions_of(note.text)[seen:]
    if closed:
        fact = section(note.text, "Result")
    elif new:
        latest = next((line for line in reversed(new) if ", the owner decided: " in line), new[-1])
        fact = (f"{len(new)} new decisions. " if len(new) > 1 else "") + re.sub(r"^- \S+ ", "", latest)  # The line without its time
    else:
        fact = "Next step: " + section(note.text, "Next step")
    head = f"{note.name} was {'closed' if closed else 'changed'} {ago(note.props.get('updated'))} by {cut(hide(note.props.get('author')), 20)}. "
    tail = f" Before you go on: journal.py work read {note.name}"
    return head + cut(hide(fact), NOTICE_CHARS - len(head) - len(tail)) + tail


def work_open(args):
    parts = work_parts(sys.stdin.read(), ("Goal", "Plan", "Next step"), ("Owner decided", "Agent decided"))
    title = " ".join(args.title.split())
    pages = load_wiki(("projects",))
    project, _ = current_project(pages, args.project.strip())
    if not title or len(title) > 100 or re.search(f"[{CONTROL}]", title):
        die("Refused: give a title of 1 to 100 characters.")
    if project == ALL or not project or len(project) > 80 or UNFIT.search(project):
        die("Refused: a piece of work belongs to one project. Run this in its folder, or give its short name with --project.")
    if SECRETS.search(title) or SECRETS.search(project):
        die("Refused: it holds text that looks like a credential. Describe it without the value.", 3)
    place = work_place()
    WORK.mkdir(exist_ok=True)
    with locked():
        finish_closes()
        value = next_work_number()
        key, now = f"WRK-{value}", utc_now()
        text = with_facts(f"---\nid: {key}\n---\n# {key} {title}\n", {"project": project, "opened": now})
        text = changed_work(text, parts, args.author, place)
        others = [note.name for note in open_work() if in_project(note, project, pages)]
        write_together({WORK_NUMBER: f"{value}\n", WORK / f"{key}.md": text})
    print(f"Opened {key} in {project}.\n{code_line(key, text)}")
    if others:
        print(f"Also open in this project: {', '.join(others[:5])}" + (f" and {len(others) - 5} more." if len(others) > 5 else "."))


def work_update(args):
    parts = work_parts(sys.stdin.read(), (), ("Goal", "Plan", "Next step", "Owner decided", "Agent decided"))
    # A decision alone can come from a session that works elsewhere, so it does not move the work to that folder.
    place = work_place() if {"Plan", "Next step"} & dict(parts).keys() else {}
    with locked():
        finish_closes()
        path, text = changeable(args.id, args.code)
        text = changed_work(text, parts, args.author, place)
        write(path, text)
    print(f"Updated {args.id}.\n{code_line(args.id, text)}")


def work_close(args):
    parts = work_parts(sys.stdin.read(), ("Result",))
    place = work_place()
    WORK_ARCHIVE.mkdir(parents=True, exist_ok=True)
    with locked():
        finish_closes()
        path, text = changeable(args.id, args.code)
        text = with_facts(changed_work(text, parts, args.author, place), {"closed": utc_now()})
        write(WORK_ARCHIVE / path.name, text)
        path.unlink()
    print(f"Closed {args.id}. It is in raw/work and no list names it again.")


def work_read(args):
    path = next((path for path in (WORK_ARCHIVE / f"{args.id}.md", WORK / f"{args.id}.md") if path.exists()), None)
    if path is None:
        die(f"No piece of work {args.id}. Run work list.")
    text = load(inside(path))
    props = properties(text)
    closed = path.parent == WORK_ARCHIVE
    lines = [work_title(Note(path, text)),
             f"Project {props.get('project')}. {'Closed' if closed else 'Last change'} {ago(props.get('updated'))} by {props.get('author')}."]
    if not closed:
        lines.append(code_line(args.id, text))
    if props.get("folder"):
        lines.append("Left at: " + place_line(props))
        here = work_place()
        if not closed and any(here.get(key) != props.get(key) for key in ("folder", "branch", "commit", "uncommitted")):
            lines.append("You are at: " + place_line(here))
    for heading, content in blocks(text)[1:]:
        if heading == "Decisions" and not args.all:
            decisions = content.split("\n")
            hidden = len(decisions) - SHOWN_DECISIONS
            content = "\n".join(([f"{hidden} earlier decisions: work read {args.id} --all"] if hidden > 0 else []) + decisions[-SHOWN_DECISIONS:])
        lines.append(f"\n## {heading}\n{content}")
    emit("\n".join(lines))


def work_list(args):
    pages = load_wiki(("projects",))
    project, _ = current_project(pages, args.project.strip())
    notes = open_work()
    mine = [note for note in notes if args.all_projects or in_project(note, project, pages)]
    lines = []
    for note in mine:
        steps = re.findall(r"(?m)^- \[([ x])\]", section(note.text, "Plan"))
        where = f"{note.props.get('project')}, " if args.all_projects else ""
        updated = note.props.get("updated")
        stale = (minutes_since(updated) or 0) >= STALE_WORK_DAYS * 1440
        lines.append(f"{work_title(note)} [{where}{steps.count('x')} of {len(steps)} steps, {note.props.get('author')} {ago(updated)}]"
                     + (" No recent change: ask the owner whether it is still open." if stale else ""))
        lines.append(f"  Next: {cut(hide(section(note.text, 'Next step')), 160)}")
    if not mine:
        lines.append(f"No open work in {'any project' if args.all_projects else project}.")
    if len(notes) > len(mine):
        lines.append(f"{len(notes) - len(mine)} more in other projects (--all-projects).")
    emit("\n".join(lines))


def work_problems():
    """A piece of work needs its ID, its project and the parts that the next agent reads. Only an archived one was closed."""
    for folder in (WORK, WORK_ARCHIVE):
        for path in sorted(folder.glob("WRK-*.md")):
            with contextlib.suppress(OSError):  # file_problems names an unreadable file.
                text = load(path)
                props = properties(text)
                complete = props.get("project") and all(section(text, part) for part in ("Goal", "Plan", "Next step"))
                if props.get("id") != path.stem or not complete or bool(props.get("closed")) != (folder == WORK_ARCHIVE):
                    yield "bad-work", path.relative_to(VAULT).as_posix()


# ---------- command line ----------

class OtherCommand:
    """Stand in for the parser of a command that was not requested. Building all of them would slow down every hook."""

    def add_argument(self, *names, **options):
        pass

    def add_mutually_exclusive_group(self):
        return self

    def add_subparsers(self, **options):
        return self

    def add_parser(self, *names, **options):
        return self

    def set_defaults(self, **options):
        pass


def command_parser(requested=None):
    """Describe every command, but build the options of the requested one only. Without a known name, build them all."""
    names = []
    parser = argparse.ArgumentParser(prog="journal.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", action="version", version=f"journal.py {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name, run, text):
        names.append(name)
        if requested and name != requested:
            return OtherCommand()
        sub = commands.add_parser(name, help=text, description=text)
        sub.set_defaults(run=run)
        return sub

    sub = command("find", find, "rank rules and notes for a task; English technical words work best")
    sub.add_argument("terms", nargs="+")
    sub.add_argument("--project", default="", help="default: the Git repository of the current folder")
    sub.add_argument("--all-projects", action="store_true")
    sub.add_argument("--retry", action="store_true", help="count this reformulated search separately in local stats")
    sub.add_argument("--all-status", action="store_true", help="include Consolidated and Superseded entries")
    sub.add_argument("--kind", choices=("all", "rules", "entries"), default="all")
    sub.add_argument("--domain", default="")
    sub.add_argument("--limit", type=int, choices=range(1, 31), default=5, metavar="1-30")
    sub.add_argument("--chars", type=int, default=3600)
    sub.add_argument("--json", action="store_true")
    sub = command("read", read, "open a rule (TST-12), an entry (JRN-34) or a page by name")
    sub.add_argument("ids", nargs="+")
    sub.add_argument("--suggest", action="append", metavar="TERM=ENGLISH",
                     help="queue up to two generic equivalents across all eligible entries and rules in this read")
    sub.add_argument("--language", metavar="CODE",
                     help="question language for these suggestions, e.g. it. Omit when uncertain")
    sub.add_argument("--section", action="append")
    sub.add_argument("--uncounted", action="store_true", help="leave this read out of stats --notes, as during an import")
    sub.add_argument("--chars", type=int, default=3600)
    sub = command("vocabulary", vocabulary, "list pending vocabulary for entries and rules or save a keeper review")
    sub.add_argument("--coverage", action="store_true", help="count reviewed, skipped and pending items by language")
    sub.add_argument("ids", nargs="*", help="restrict the work list to these eligible IDs")
    sub.add_argument("--all-projects", action="store_true", help="include other projects during a keeper import")
    sub.add_argument("--include", nargs="+", default=[], metavar="CODE", help="extra languages for this batch only")
    sub.add_argument("--limit", type=int, default=5, choices=range(1, MAX_BATCH + 1), metavar="1-20")
    sub.add_argument("--save", action="store_true", help="validate and save a JSON list from stdin")
    sub.add_argument("--revise", action="store_true", help="inspect current reviews for specific IDs before correcting them")
    sub = command("synonyms", synonyms, "review suggestions or add vocabulary for an entry during import")
    sub.add_argument("--languages", action="store_true", help="show vault languages plus any accepted in this call")
    sub.add_argument("--entry", metavar="JRN-ID", help="Current entry, Verified or recently said by the owner, that supplies the English search terms")
    sub.add_argument("--add", nargs="+", default=[], metavar="TERM=ENGLISH",
                     help="add up to 16 keeper-reviewed equivalents of up to six words each for --entry")
    sub.add_argument("--set-operation", nargs="+", default=[], metavar="TERM",
                     help="replace the prompt-only operation terms of --entry with up to 32 expressions or word families")
    sub.add_argument("--accept", nargs="+", default=[], metavar="[CODE:]TERM=ENGLISH", help="add pending equivalents to synonyms.md")
    sub.add_argument("--reject", nargs="+", default=[], metavar="[CODE:]TERM=ENGLISH", help="discard these pending pairs")
    sub.add_argument("--forms", nargs="+", default=[], metavar="FAMILY",
                     help="add literal forms of an accepted term, e.g. 'elimin{o|are|a|ato}' or 'ram{o|i}'")
    sub = command("add", add, "append one brief from stdin: What happened, What to do next time, Evidence")
    sub.add_argument("--author", type=author, metavar="NAME", required=True, help="Claude, Codex, Copilot, another product in one capitalised word, or Owner")
    sub.add_argument("--project", required=True)
    sub.add_argument("--type", choices=TYPES, default="Lesson")
    sub.add_argument("--derived-from", nargs="+", metavar="JRN-ID", help="pin at least two original sources of a Research brief")
    sub.add_argument("--date", default="")
    sub.add_argument("--model", default="", help="optional: the model you run on, as your client names it; leave it out when you do not know it")
    sub.add_argument("--correction", action="store_true", help="the owner corrected the work and agreed to record this brief: add today's date as their word")
    sub = command("claim", claim, "claim due briefs and interrupted imports")
    mode = sub.add_mutually_exclusive_group()
    mode.add_argument("--force", action="store_true", help="claim even below the threshold")
    mode.add_argument("--receipt", metavar="ID", type=nonempty_receipt, help="claim one waiting brief by its Brief ID and leave the others")
    sub = command("archive", archive, "move a claimed file to raw/briefs when its import is complete")
    sub.add_argument("file")
    mode = sub.add_mutually_exclusive_group()
    mode.add_argument("--decisions", action="store_true", help="read one JSON array of keeper decisions from stdin")
    mode.add_argument("--resume", action="store_true", help="finish an interrupted archive using the saved decisions")
    sub = command("decisions", decisions, "show decisions for an archived batch or prepare a claimed batch")
    sub.add_argument("file")
    sub.add_argument("--json", action="store_true")
    sub = command("domain", register_domain, "register a domain in SCHEMA.md and create its hub, or reuse an existing domain")
    sub.add_argument("name", help="exact domain name")
    sub.add_argument("--prefix", default="", help="for a new domain, an unused rule prefix of 3 or 4 capital letters")
    sub.add_argument("--scope", default="", help="projects to which the domain applies")
    sub.add_argument("--topics", nargs="+", default=[], help="generic topic hints for the new domain")
    sub = command("new", new, "create an entry from JSON on stdin, with links, hubs and index")
    sub.add_argument("--require-domain", action="store_true", help="require a domain registered in SCHEMA.md for keeper imports")
    sub.add_argument("--create-hubs", action="store_true")
    sub = command("links", links_command, "show, or with --write repair, links, diagrams and index")
    sub.add_argument("--write", action="store_true")
    sub.add_argument("--show", type=int, default=10)
    sub = command("approvals", approvals, "review changes since the owner last approved each rule")
    sub.add_argument("guide", help="guideline file name without .md")
    mode = sub.add_mutually_exclusive_group()
    mode.add_argument("--start", action="store_true", help="preserve the current approval status before editing a legacy page")
    mode.add_argument("--approve", nargs="+", metavar="ID",
                      help="accept owner-selected rules and print their vocabulary batches for the keeper")
    sub.add_argument("--confirm", metavar="CODE", help="code from the reviewed diff")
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
    sub = command("hook", hook, "client hooks for prompt matches, quote checks and session close. JOURNAL_HOOK=off disables them")
    sub.add_argument("event", choices=("session-start", "prompt", "post-tool", "stop"), help="session-start is a silent compatibility command")
    sub.add_argument("--client", choices=("claude", "codex", "copilot", "opencode"), default="claude")
    sub.add_argument("--rules", type=int, help=argparse.SUPPRESS)
    sub.add_argument("--chars", type=int, default=480, help="limit extra prompt context to at most 480 characters")
    sub = command("stats", stats, "counts of notes and of tool use")
    sub.add_argument("--notes", action="store_true", help="show how often each note was suggested, opened, held or failed")
    sub.add_argument("--log", choices=("on", "off"), help="with --notes: start or stop recording note IDs in this vault")
    sub.add_argument("--project", default="", help="with --notes; default: the Git repository of the current folder")
    sub.add_argument("--all-projects", action="store_true", help="with --notes: name the notes of other projects too")
    sub = command("thresholds", thresholds, "show active thresholds or save changes for this vault across updates")
    sub.add_argument("--briefs", type=int, help="waiting briefs before an import is due")
    sub.add_argument("--hours", type=int, help="age of the oldest brief in hours before an import is due")
    sub.add_argument("--entries-per-domain", type=int, help="shared Current entries before consolidation is due")
    sub.add_argument("--reset", action="store_true", help="clear all three saved values, leaving environment overrides in effect")
    sub.add_argument("--json", action="store_true", help="print saved values, effective values and environment variable names")
    sub = command("update", update, "ask GitHub for the latest release and compare it with this script; nothing is installed")
    mode = sub.add_mutually_exclusive_group()
    mode.add_argument("--check", choices=("on", "off"), help="save whether the journal may ask once a day; makes no request")
    mode.add_argument("--skip", metavar="VERSION", help="stop proposing this release until a later one exists; makes no request")
    actions = command("work", None, "keep the plan and the decisions of a piece of work that two agents continue").add_subparsers(dest="action", required=True)
    for action, run, text in (("open", work_open, "open a piece of work from stdin: Goal, Plan, Next step"),
                              ("update", work_update, "change it from stdin: Goal, Plan, Next step, Owner decided, Agent decided"),
                              ("close", work_close, "archive it with the Result from stdin")):
        sub = actions.add_parser(action, help=text, description=text)
        sub.set_defaults(run=run)
        if action == "open":
            sub.add_argument("--title", required=True, help="a short name, up to 100 characters")
            sub.add_argument("--project", default="", help="default: the Git repository of the current folder")
        else:
            sub.add_argument("id", type=work_id, metavar="WRK-ID")
            sub.add_argument("--code", required=True, help="the code that the last open, read or update printed")
        sub.add_argument("--author", type=author, metavar="NAME", required=True, help="the product you run in, such as Claude or Codex")
    sub = actions.add_parser("read", help="show one piece of work, open or closed", description="show one piece of work, open or closed")
    sub.set_defaults(run=work_read)
    sub.add_argument("id", type=work_id, metavar="WRK-ID")
    sub.add_argument("--all", action="store_true", help=f"show every decision, not only the last {SHOWN_DECISIONS}")
    sub = actions.add_parser("list", help="list the open work of a project", description="list the open work of a project")
    sub.set_defaults(run=work_list)
    sub.add_argument("--project", default="", help="default: the Git repository of the current folder")
    sub.add_argument("--all-projects", action="store_true")
    sub = command("review", review, "review project evidence, expiry and anonymous vault-wide search counts without writing")
    sub.add_argument("--impact", action="store_true", help="group sources needing review by eligible shared rule")
    sub.add_argument("--applications", action="store_true", help="group reported outcomes by note and evidence date")
    sub.add_argument("--questions", action="store_true", help="suggest checks for possible conflicts and evidence gaps")
    sub.add_argument("--owner-decisions", action="store_true", help="with --questions, list owner choices to review separately")
    sub.add_argument("--offset", type=page_number, metavar="N", help="skip N suggested checks (default: 0)")
    sub.add_argument("--limit", type=page_number, metavar="N", help="show 1 to 200 suggested checks (default: 20)")
    sub.add_argument("--all", action="store_true", help="show every suggested check in one report")
    sub.add_argument("--project", default="", help="default: the Git repository of the current folder")
    sub.add_argument("--receipt", metavar="ID", type=nonempty_receipt, help="show the quote check for one visible Brief ID")
    sub.add_argument("--transcript", type=Path, help="recheck earlier output in a local session log without editing the brief")
    sub.add_argument("--json", action="store_true")
    sub.add_argument("--tool", type=tool_argument, action="append", default=[], metavar="NAME=VERSION",
                     help="compare a known dotted version with recorded tools (repeat for other tools)")
    if requested:
        if requested not in names:
            return command_parser()
        commands.metavar = "{" + ",".join(names) + "}"  # Errors name every command, also those left out here.
    return parser


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    args = command_parser(*sys.argv[1:2]).parse_args()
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
