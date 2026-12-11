"""Shared core of the ATRIO rename: the map, the transform and the name check (brief ceo-trio-20261211-4, lane N2a).

Standard library only. Everything here is a pure function of the map and the text, so a second run changes nothing.
"""
import fnmatch
import unicodedata
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_MAP = HERE / "name_map.json"

_FLAGS = {"i": re.I, "m": re.M}


def _flags(spec):
    out = 0
    for ch in spec.get("flags", ""):
        out |= _FLAGS[ch]
    return out


class NameMap:
    def __init__(self, data):
        self.data = data
        self.history = [h["glob"] for h in data["history_paths"] if "glob" in h]
        self.history_re = [re.compile(h["regex"]) for h in data["history_paths"] if "regex" in h]
        self.tools = [t["glob"] for t in data["exempt_paths"]]
        self.sections = data.get("record_sections", [])
        self.binary = [b["glob"] for b in data.get("binary_paths", [])]
        self.path_rules = [(r["paths"], re.compile(r["pattern"]), r["replace"]) for r in data.get("path_rules", [])]
        self.kept_upper = [re.compile(k["pattern"], _flags(k)) for k in data.get("kept_upper", [])]
        self.keep_regions = [(k["paths"], re.compile(k["from_pattern"]), re.compile(k["to_pattern"]) if k.get("to_pattern") else None)
                             for k in data.get("keep_regions", [])]
        self.params = {}
        self.keep_lines = [(k["paths"], re.compile(k["pattern"])) for k in data.get("keep_lines", [])]
        self.pending = data["pending_governing"]
        self.dormant_while = data["dormant_while_tracked"]
        self.stop_tokens = [re.compile(t["pattern"]) for t in data["stop_tokens"]]
        self.protected = [re.compile(p["pattern"], _flags(p)) for p in data["protected"]]
        self.kept_prose = [re.compile(p["pattern"], _flags(p)) for p in data["kept_prose"]]
        self.rules = [(re.compile(r["pattern"], _flags(r)), r["replace"]) for r in data["rules"]]

    @classmethod
    def load(cls, path=None):
        with open(path or DEFAULT_MAP, encoding="utf-8") as f:
            return cls(json.load(f))


def _glob_match(path, glob):
    """fnmatch with '**' meaning any depth; a bare 'dir/prefix*' also matches everything below it."""
    if glob.endswith("/**"):
        return path == glob[:-3] or path.startswith(glob[:-2])
    if fnmatch.fnmatchcase(path, glob):
        return True
    parts = path.split("/")
    for i in range(1, len(parts)):
        if fnmatch.fnmatchcase("/".join(parts[:i]), glob):
            return True
    return False


def is_history(path, nm):
    return any(_glob_match(path, g) for g in nm.history) or any(r.search(path) for r in nm.history_re)


def is_tool(path, nm):
    return any(_glob_match(path, g) for g in nm.tools)


def is_governing(path, nm):
    return _glob_match(path, nm.pending["glob"])


def _mask(text, patterns):
    held = []

    def stash(m):
        held.append(m.group(0))
        return "\x00%d\x00" % (len(held) - 1)

    for p in patterns:
        text = p.sub(stash, text)
    return text, held


def _unmask(text, held):
    return re.sub("\x00(\\d+)\x00", lambda m: held[int(m.group(1))], text)


def transform_line(line, nm):
    """Apply the protected list and then the rules to one line, without its line ending."""
    masked, held = _mask(line, nm.protected)
    for pat, rep in nm.rules:
        masked = pat.sub(rep, masked)
    return _unmask(masked, held)


def record_lines(path, lines, nm):
    """Indexes of the lines of a record section inside an active file: from its heading to the next heading of the
    same or a higher level."""
    keep = set()
    for paths, start_pat, end_pat in nm.keep_regions:
        if path not in paths:
            continue
        on = False
        start_line = 0
        for i, line in enumerate(lines):
            if not on and start_pat.search(line):
                on = True
                start_line = i + 1
            if on:
                keep.add(i)
                if end_pat and end_pat.search(line):
                    on = False
        if on and end_pat:
            raise KeepRegionError("%s: a keep region started at line %d and its end /%s/ was not found: the rest of the "
                                  "file would be exempted unread" % (path, start_line, end_pat.pattern))
    for sec in nm.sections:
        if path not in sec["paths"]:
            continue
        start = level = None
        for i, line in enumerate(lines):
            m = re.match(r"(#+)\s+(.*)", line)
            if not m:
                if start is not None:
                    keep.add(i)
                continue
            if start is not None and len(m.group(1)) <= level:
                start = None
            if start is None and m.group(2).startswith(sec["heading"]):
                start, level = i, len(m.group(1))
            if start is not None:
                keep.add(i)
    return keep


def keep_line(path, body, nm):
    """True for a line the map keeps by an anchor (keep_lines), keyed on the line's own text."""
    return bool(path) and any(path in paths and pat.search(body) for paths, pat in nm.keep_lines)


class KeepRegionError(Exception):
    """The map's keep machinery cannot be trusted on this input, so a tool stops instead of passing silently: a keep
    region whose end was not found, a hand marker (any spelling of rename and keep near each other), or an anchor
    that matches nothing in its listed paths."""


def is_binary_listed(rel, nm):
    """The one test for the map's binary_paths: globs match the file name only, without regard to case, so a folder
    named like a binary type hides nothing."""
    name = rel.rsplit("/", 1)[-1].lower()
    return any(fnmatch.fnmatchcase(name, g) for g in nm.binary)


def unmatched_anchors(repo, files, nm):
    """Messages for every keep_lines, keep_regions and record_sections entry that matches nothing in its listed
    paths. An entry none of whose listed paths is tracked is a problem too, and so is one with a path present that
    holds no match: either keeps nothing, silently, so both tools refuse to run."""
    tracked = set(files)
    bad = []

    def lines_of(path):
        text = read_text(Path(repo) / path, path, nm)
        return [b for b, _ in split_lines(text)] if text is not None else None

    cache = {}
    for kind, entries in (("keep_lines", nm.data.get("keep_lines", [])), ("keep_regions", nm.data.get("keep_regions", [])),
                          ("record_sections", nm.data.get("record_sections", []))):
        for e in entries:
            present = [p for p in e["paths"] if p in tracked]
            if not present:
                what = e.get("pattern") or e.get("from_pattern") or e.get("heading")
                bad.append("map entry %s %r: none of its listed paths is tracked (%s), so it keeps nothing; fix the "
                           "entry or the paths" % (kind, what, ", ".join(e["paths"])))
                continue
            hit = False
            for p in present:
                if p not in cache:
                    cache[p] = lines_of(p)
                lines = cache[p] or []
                if kind == "keep_lines":
                    pat = re.compile(e["pattern"])
                    hit = hit or any(pat.search(l) for l in lines)
                elif kind == "keep_regions":
                    pat = re.compile(e["from_pattern"])
                    hit = hit or any(pat.search(l) for l in lines)
                else:
                    for l in lines:
                        m = re.match(r"(#+)\s+(.*)", l)
                        hit = hit or bool(m and m.group(2).startswith(e["heading"]))
            if not hit:
                what = e.get("pattern") or e.get("from_pattern") or e.get("heading")
                bad.append("map entry %s %r matches nothing in %s: it keeps nothing, so the text it was meant to keep "
                           "would be converted or checked; fix the entry or the file" % (kind, what, ", ".join(present)))
    return bad


class MissingParam(Exception):
    pass


def _expand(m, rep, nm):
    """Expand a path rule's replacement: {name} script arguments first, then \\1 style groups."""
    def arg(mm):
        if mm.group(1) not in nm.params:
            raise MissingParam(mm.group(1))
        return nm.params[mm.group(1)]
    return m.expand(re.sub(r"\{(\w+)\}", arg, rep))


def _align(old, new):
    """Keep a fixed-width column in a fenced code block: when a name grew or shrank by k characters before a gap of
    spaces, the gap loses or gains k spaces, so the text after it stays in its column."""
    delta = len(new) - len(old)
    if delta == 0:
        return new
    first = next((i for i in range(min(len(old), len(new))) if old[i] != new[i]), None)
    if first is None:
        return new
    for m in re.finditer(r" {2,}", new):
        if m.start() > first:
            if delta > 0 and len(m.group(0)) - delta >= 1:
                return new[:m.start()] + " " * (len(m.group(0)) - delta) + new[m.end():]
            if delta < 0:
                return new[:m.start()] + " " * (len(m.group(0)) - delta) + new[m.end():]
            break
    return new


def split_lines(text):
    """The one line model of both tools: lines end at LF only (a CRLF is one ending); a CR, a form feed or U+2028
    inside a line is not a break. Returns (body, ending) pairs that join back to the text."""
    out = []
    for raw in re.findall(r"[^\n]*\n|[^\n]+", text):
        if raw.endswith("\r\n"):
            out.append((raw[:-2], "\r\n"))
        elif raw.endswith("\n"):
            out.append((raw[:-1], "\n"))
        else:
            out.append((raw, ""))
    return out


_LOOKALIKES = str.maketrans({"\u0430": "a", "\u0435": "e", "\u043a": "k", "\u043e": "o", "\u0440": "p", "\u0441": "c",
                             "\u0456": "i", "\u0455": "s", "\u03bf": "o", "\u03b1": "a", "\u03ba": "k", "\u03c1": "p"})


def _fold(line):
    """NFKC, lower case, common Cyrillic and Greek look-alikes to Latin, format characters (zero-width, soft hyphen,
    direction marks) dropped: the form the stop tokens look at."""
    kept = (c for c in unicodedata.normalize("NFKC", line).lower() if unicodedata.category(c) != "Cf")
    return "".join(kept).translate(_LOOKALIKES)


def find_stop_tokens(bodies, nm, path=None):
    """Hand markers are gone: the map is the only way to keep text. Where 'rename' and 'keep' stand near each other,
    in any spelling, raise KeepRegionError naming the line, so nothing is silently converted or exempted. The whole
    text is searched, line breaks included, and the line named is the one where the match starts."""
    where = path or "text"
    joined = "\n".join(_fold(b) for b in bodies)
    for pat in nm.stop_tokens:
        m = pat.search(joined)
        if m:
            line = joined.count("\n", 0, m.start()) + 1
            raise KeepRegionError("%s:%d: '%s' looks like a hand marker; hand markers are gone, keep text through the "
                                  "map (keep_lines, keep_regions, record_sections)" % (where, line, m.group(0).replace("\n", "\\n")))


def transform_text(text, nm, path=None):
    """Transform a whole file's text, line by line. Lines the map keeps (keep_lines, keep_regions, record_sections) are
    left as written; a hand marker anywhere in the text stops the call with KeepRegionError."""
    out = []
    parts = split_lines(text)
    bodies = [b for b, _ in parts]
    find_stop_tokens(bodies, nm, path)
    rec = record_lines(path, bodies, nm) if path else set()
    fenced = False
    for idx, (body, ending) in enumerate(parts):
        is_fence = body.lstrip().startswith(("```", "~~~"))
        if is_fence:
            fenced = not fenced
        if idx in rec or keep_line(path, body, nm):
            out.append(body + ending)
        else:
            new = transform_line(body, nm)
            for paths, pat, rep in nm.path_rules:
                if path in paths:
                    new = pat.sub(lambda m: _expand(m, rep, nm), new)
            if fenced and not is_fence and (path is None or path.endswith(".md")):
                new = _align(body, new)
            out.append(new + ending)
    return "".join(out)


def transform_path(path, nm):
    if is_history(path, nm) or is_tool(path, nm):
        return path
    return transform_line(path, nm)


def tracked_files(repo):
    r = subprocess.run(["git", "ls-files", "-z"], cwd=str(repo), capture_output=True, check=True)
    return [p for p in r.stdout.decode("utf-8").split("\0") if p]


def file_kind(path, rel=None, nm=None):
    """'text' (strict UTF-8, no NUL byte), 'binary' (listed in the map's binary_paths) or 'bad' (anything else: it
    cannot be read as text and the map does not list it). 'missing' when it cannot be read."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return "missing"
    if nm is not None and rel is not None and is_binary_listed(rel, nm):
        return "binary"
    if b"\0" in data:
        return "bad"
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return "bad"
    return "text"


def read_text(path, rel=None, nm=None):
    """Return the file's text, or None when it is not UTF-8 text or the map lists it as binary (a listed file is
    never read as text, even when it happens to decode)."""
    if nm is not None and rel is not None and is_binary_listed(rel, nm):
        return None
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


# ---------------------------------------------------------------- the name check

_TRIO = re.compile(r"(?<![A-Za-z])trio(?![A-Za-z])", re.I)
# any spelling of atrio as a word other than exactly "atrio" or "ATRIO" is a mixed form
# camel case: CEOTrio, MyTrio (a capital T and lower-case rio after a letter)
_CAMEL = re.compile(r"(?<=[A-Za-z])Trio(?![a-z])|(?<![A-Za-z])Trio(?=[A-Z])")
_ARTICLE = re.compile(r"(?<![A-Za-z0-9])[Aa]\s+(?:<[a-z]+>|[`*\[\"'_(])*/atrio\b")
_CEOTRIO = re.compile(r"(?<![A-Za-z])ceotrio", re.I)
_OLDJOINED = re.compile(r"(?<![A-Za-z])trio(?=guard|paths)", re.I)
_MIXED = re.compile(r"(?<![A-Za-z])(?!atrio(?![A-Za-z])|ATRIO(?![A-Za-z]))[Aa][Tt][Rr][Ii][Oo](?![A-Za-z])")


def _blank(text, patterns):
    """Replace every match by filler of the same length (newlines kept), so offsets and line numbers hold."""
    for p in patterns:
        text = p.sub(lambda m: re.sub(r"[^\n]", "\x01", m.group(0)), text)
    return text


# Upper-case ATRIO belongs to the brand, the standard's name and titles. In an identifier position it is a violation:
# a path or file name, a /ATRIO command, an ATRIO-cto style name, an ATRIO_guard style name, a quoted name. The one
# exception is the ATRIO_ prefix of an environment variable (ATRIO_PY): an upper-case letter or digit follows it.
_UPPER_WORD = r"(?<![A-Za-z])ATRIO(?![A-Za-z])"
# an environment variable's whole name: ATRIO_ then upper-case letters, digits and underscores, ending there
_ENV_NAME = r"_[A-Z0-9_]+(?![A-Za-z0-9_]|\.[A-Za-z])"
_UPPER_IDENT = re.compile(
    _UPPER_WORD + r"(?=[-/\\][A-Za-z0-9]|\.[A-Za-z]|_(?!" + _ENV_NAME[1:] + r"))"        # ATRIO-cto, ATRIO/x, ATRIO.txt, ATRIO_Py
    r"|(?<=[/\\.\-_])ATRIO(?![A-Za-z])"                                                  # /ATRIO, .claude/ATRIO, x-ATRIO
    r"|(?<=['\"`])ATRIO(?=['\"`])"                                                        # 'ATRIO', `ATRIO`
    r"|(?<![A-Za-z])(?:name|skill|role|command):[ \t]?ATRIO(?![A-Za-z])|(?<=cd )ATRIO(?![A-Za-z])"   # name: ATRIO, skill:ATRIO, cd ATRIO
    r"|(?<=import )ATRIO(?![A-Za-z])|(?<=from )ATRIO(?= import)"                           # import ATRIO, from ATRIO import
    r"|(?<![A-Za-z])ATRIO(?=[ \t]*=(?!=)|\()|(?<=\[)ATRIO(?=\](?![(:]))")                       # ATRIO = 1, ATRIO=1, ATRIO(), [ATRIO]
_UPPER_PATH = re.compile(_UPPER_WORD)


def _findings(masked, is_path=False):
    for m in _TRIO.finditer(masked):
        yield m.start(), "old name 'trio'"
    for m in _CEOTRIO.finditer(masked):
        yield m.start(), "old name '%s' (CEOTrio form)" % m.group(0)
    for m in _OLDJOINED.finditer(masked):
        yield m.start(), "old name joined to a word ('%s')" % m.group(0)
    for m in _ARTICLE.finditer(masked):
        yield m.start(), "'a /atrio': the article is 'an' before the vowel"
    for m in _CAMEL.finditer(masked):
        yield m.start(), "camel-case form of the old name '%s'" % masked[max(0, m.start() - 3):m.end()]
    for m in _MIXED.finditer(masked):
        yield m.start(), "mixed-case form '%s'" % m.group(0)
    for m in (_UPPER_PATH if is_path else _UPPER_IDENT).finditer(masked):
        yield m.start(), "upper-case ATRIO in an identifier position (use atrio)"


def text_violations(text, nm, path=None):
    """Yield (line number, message) for each violation. Lines kept by the map are blanked first; the kept
    prose is matched across a line break too."""
    lines = [b for b, _ in split_lines(text)]
    find_stop_tokens(lines, nm, path)
    rec = record_lines(path, lines, nm) if path else set()
    for i, body in enumerate(lines):
        if i in rec or keep_line(path, body, nm):
            lines[i] = ""
    masked = _blank("\n".join(lines), nm.protected + nm.kept_prose + nm.kept_upper)
    for pos, msg in _findings(masked):
        yield masked.count("\n", 0, pos) + 1, msg


def path_violations(path, nm):
    masked = _blank(path, nm.protected + nm.kept_upper)
    return [msg for _, msg in _findings(masked, is_path=True)]


def name_check_is_live(files, nm):
    """The check is dormant only while the old skill is tracked (the old names are live); it is live in any other
    tree, the renamed branch included."""
    return nm.dormant_while not in set(files)


def governing_pending(files, nm):
    return nm.pending["unless_tracked"] not in set(files)


def check_repo(repo, nm):
    """Return a list of 'path[:line]: message' strings for every violation in the tracked files."""
    files = tracked_files(repo)
    pending = governing_pending(files, nm)
    bad = ["map: " + m for m in unmatched_anchors(repo, files, nm)]
    for path in files:
        if is_history(path, nm) or is_tool(path, nm):
            continue
        if pending and is_governing(path, nm):
            continue
        for msg in path_violations(path, nm):
            bad.append("%s: path: %s" % (path, msg))
        kind = file_kind(Path(repo) / path, path, nm)
        if kind == "bad":
            bad.append("%s: not strict UTF-8 text (or it holds a NUL byte): it cannot be checked; convert it, or list it in the map's binary_paths" % path)
        text = read_text(Path(repo) / path, path, nm)
        if text is None:
            continue
        for n, msg in text_violations(text, nm, path):
            bad.append("%s:%d: %s" % (path, n, msg))
    return bad
