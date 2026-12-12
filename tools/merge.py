"""The merge tool of ATRIO (brief ceo-trio-20261211-1, lane C).

    python tools/merge.py <branch> <head> [--brief ID] [--repo DIR]

`<branch>` is `issue/<slug>` and `<head>` its full 40-character sha. The tool fetches, refuses unless `origin`'s
branch is at that head, checks STANDARD section 6's four acceptance conditions at that exact head, merges in a
scratch worktree, runs the required check on the merge result, pushes that exact commit to `origin`'s `main` with a
plain push, then fast-forwards the main checkout. The contract, every refusal and the record formats are in
`docs/merge-tool.md`; this docstring only fixes the exit codes.

Exit codes
  0  merged and the main checkout advanced, or already merged and nothing left to advance
  1  usage error or an unexpected failure (nothing was pushed)
  2  refused; the reason is printed and nothing was changed except the fetched remote-tracking refs
  3  the push was rejected: the base moved. Re-run; nothing was changed on origin
  4  merged on origin, but the main checkout was not advanced. Re-run to retry only the fast-forward

Everything the tool trusts (path classes, verdicts, waivers, the CEO's go) is read from `origin/main`, never from
the branch or from a working tree. The standard library only; Python 3.13 or later (atrio_paths needs it).
"""
import argparse
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atrio_paths  # noqa: E402

REMOTE = "origin"
BASE = "main"
BASE_REF = "refs/remotes/%s/%s" % (REMOTE, BASE)
SUITE = ["skills", "tools"]
SUITE_TIMEOUT = 3600
EXIT_OK, EXIT_ERROR, EXIT_REFUSED, EXIT_PUSH_REJECTED, EXIT_NOT_ADVANCED = 0, 1, 2, 3, 4

_BRANCH = re.compile(r"issue/[A-Za-z0-9][A-Za-z0-9._-]*\Z")
_BRIEF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
_SHA = re.compile(r"[0-9a-f]{40}\Z")
_FOLD = atrio_paths._FOLD
_REGULAR_MODES = ("100644", "100755")
_ABSENT = "000000"
# Names a branch may never touch: the roles write them directly on main. The config key `main_only` adds patterns;
# no config can remove these.
MAIN_ONLY_DEFAULT = ("board/**",)
# The merge result's guard must start: its path in the result tree (one constant, so the rename can change it),
# the sub-agent entry the hook runs, and how long each harmless call may take.
GUARD_ENTRY = "tools/atrio_guard.py"
GUARD_TIMEOUT = 30
GUARD_PROBE_AGENT = "merge-tool-probe"
GUARD_PROBE_ROLE = "merge-tool-probe-role"
# The text a CEO-gated, governing or instruction file may hold (the CEO's ruling on invisible text, as the CTO's
# forward line turned it into an allowlist): printable ASCII, TAB, LF, a CR directly before LF, and a few characters
# the files use. The set is read from the config's `allowed_text`; this is the default when the key is absent, and
# a branch can change the key only as a governing change, which the tool always refuses.
ALLOWED_TEXT_DEFAULT = {"ranges": [["0020", "007E"]], "chars": ["0009", "000A", "00A7", "2026", "2260", "2192"],
                        "cr_before_lf": True}
_HEX = re.compile(r"[0-9A-Fa-f]{4,6}\Z")
_RESULT_LINE = re.compile(r"\d+ passed\b")
_BAD_RESULT = re.compile(r"\b(failed|errors?)\b")
_VERDICTS = ("PASS", "PASS-WITH-MINORS", "FAIL")
_OWNERS = ("CTO", "CEO")
# The path patterns the base config must list before the tool runs: the CEO's ruling on nested instruction and
# configuration files. A ruling change is one edit here.
REQUIRED_PATTERNS = {
    "governing": ("**/.claude/**", "**/.mcp.json", "**/.worktreeinclude", "**/.gitattributes"),
    "ceo_gated": ("**/CLAUDE.md", "**/CLAUDE.local.md", "**/AGENTS.md"),
}
_INSTRUCTION_FILES = ("claude.md", "claude.local.md", "agents.md")
# The blunt rule: an `@` not directly after an ASCII letter or digit may be an import, and no Markdown is parsed.
_AT = re.compile(r"(?<![A-Za-z0-9])@")


class Refusal(Exception):
    """The branch may not merge. `reasons` names each cause; nothing was changed."""

    def __init__(self, *reasons):
        super().__init__("; ".join(reasons))
        self.reasons = list(reasons)


class GitError(Exception):
    pass


def show(text):
    """A name safe to print on any console: non-ASCII and control characters are escaped."""
    return ascii(text)


# ---------------------------------------------------------------------------------------------------- git


_DROPPED_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_PREFIX",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE")


def _env(extra=None):
    env = {k: v for k, v in os.environ.items() if k not in _DROPPED_ENV}
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.update(extra or {})
    return env


def git(args, cwd, input_bytes=None, check=True):
    """Run git; return the CompletedProcess (bytes). With check, a non-zero exit raises GitError."""
    proc = subprocess.run(["git"] + list(args), cwd=cwd, env=_env(), input=input_bytes,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and proc.returncode != 0:
        raise GitError("git %s failed (%d): %s" % (" ".join(args[:3]), proc.returncode,
                                                   proc.stderr.decode("utf-8", "replace").strip()))
    return proc


def git_text(args, cwd, **kw):
    return git(args, cwd, **kw).stdout.decode("utf-8", "replace").strip()


def default_repo(cwd):
    """The main checkout: the first worktree git lists for the repository that holds `cwd`."""
    out = git_text(["worktree", "list", "--porcelain"], cwd)
    first = out.splitlines()[0] if out else ""
    if not first.startswith("worktree "):
        raise GitError("cannot find the main checkout from %s" % cwd)
    return first[len("worktree "):]


def is_ancestor(repo, ancestor, descendant):
    return git(["merge-base", "--is-ancestor", ancestor, descendant], repo, check=False).returncode == 0


def parse_raw(data):
    """Parse `git diff --raw -z --no-renames`: [(old_mode, new_mode, status, name_bytes)]."""
    tokens = data.split(b"\0")
    if tokens and tokens[-1] == b"":
        tokens.pop()
    if len(tokens) % 2:
        raise GitError("unreadable raw diff output")
    entries = []
    for meta, name in zip(tokens[0::2], tokens[1::2]):
        fields = meta.decode("ascii", "replace").lstrip(":").split()
        if len(fields) != 5:
            raise GitError("unreadable raw diff entry")
        entries.append((fields[0], fields[1], fields[4], name))
    return entries


def raw_diff(repo, args):
    cmd = ["diff", "--raw", "-z", "--no-renames", "--no-ext-diff", "--no-textconv", "--ignore-submodules=none"]
    return parse_raw(git(cmd + list(args), repo).stdout)


def find_imports(text):
    """Line numbers of every `@` not immediately preceded by an ASCII letter or digit. No Markdown is parsed: a
    fence, a code span or an odd space character hides nothing."""
    return [number for number, line in enumerate(text.split("\n"), 1) if _AT.search(line)]


def instruction_problem(data):
    """Why an instruction file's bytes are refused, or None: not strict UTF-8, a NUL byte, or a possible import."""
    if b"\0" in data:
        return "holds a NUL byte, so its text cannot be read reliably"
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as err:
        return "is not strict UTF-8 (invalid byte at offset %d)" % err.start
    lines = find_imports(text)
    if lines:
        return ("has an @ not directly after a letter or digit on line %s: it may be an import that pulls in "
                "another file's text under this file's review" % ", ".join(map(str, lines[:5])))
    return None


def instruction_entries(repo):
    """Every instruction file in the index: [(name_bytes, mode, sha)], at any depth and in any ASCII case."""
    listing = git(["ls-files", "-s", "-z"], repo).stdout
    found = []
    for entry in listing.split(b"\0"):
        meta, _, raw = entry.partition(b"\t")
        fields = meta.split()
        name = raw.decode("utf-8", "replace")
        if len(fields) == 3 and name.rsplit("/", 1)[-1].translate(_FOLD) in _INSTRUCTION_FILES:
            found.append((raw, fields[0].decode("ascii"), fields[1].decode("ascii")))
    return found


def check_instruction_imports(repo, found=None):
    """Refuse reasons for every instruction file in the merge result (the index) that holds an `@` import, is not
    a blob, or is not plain text."""
    if found is None:
        found = instruction_entries(repo)
    blobs = read_blobs(repo, sorted({sha for _, _, sha in found}))
    reasons = []
    for raw, _mode, sha in found:
        name = raw.decode("utf-8", "replace")
        data = blobs.get(sha)
        if data is None:
            reasons.append("%s is not a regular file's contents (its index entry is not a blob), so it cannot be "
                           "read" % show(name))
            continue
        problem = instruction_problem(data)
        if problem:
            reasons.append("%s %s" % (show(name), problem))
    return reasons


_CHECKOUT_ATTRS = ("filter", "working-tree-encoding")


def check_instruction_attributes(repo, found=None):
    """Refuse reasons for every instruction file whose `filter` or `working-tree-encoding` attribute is set in the
    merge result's index: either can make the checked-out bytes differ from the reviewed, stored ones."""
    if found is None:
        found = instruction_entries(repo)
    if not found:
        return []
    proc = git(["check-attr", "--cached", "-z", "--stdin"] + list(_CHECKOUT_ATTRS), repo,
               input_bytes=b"".join(raw + b"\0" for raw, _m, _s in found))
    tokens = proc.stdout.split(b"\0")
    if tokens and tokens[-1] == b"":
        tokens.pop()
    if len(tokens) % 3:
        raise GitError("unreadable git check-attr output")
    reasons = []
    for path, attr, value in zip(tokens[0::3], tokens[1::3], tokens[2::3]):
        if value not in (b"unspecified", b"unset"):
            reasons.append("%s has the attribute %s set (%s): the checked-out text can differ from the stored, "
                           "reviewed text" % (show(path.decode("utf-8", "replace")), attr.decode("ascii", "replace"),
                                              show(value.decode("utf-8", "replace"))))
    return reasons


def allowed_text(config):
    """The allowed text as (ranges, chars, cr_before_lf), from the config's `allowed_text` or the default. The shape is
    {"ranges": [["0020", "007E"]], "chars": ["00A7"], "cr_before_lf": true}: code points as 4 to 6 hex digits, no
    other key. A malformed value is a refusal."""
    spec = config.get("allowed_text", ALLOWED_TEXT_DEFAULT)

    def code(value):
        if not isinstance(value, str) or not _HEX.match(value) or int(value, 16) > 0x10FFFF or (
                0xD800 <= int(value, 16) <= 0xDFFF):
            raise Refusal("allowed_text in the config is malformed: %r is not a code point as 4 to 6 hex digits" % (
                value,))
        return int(value, 16)

    if not isinstance(spec, dict) or set(spec) != {"ranges", "chars", "cr_before_lf"}:
        raise Refusal('allowed_text in the config is malformed: it must be an object with exactly the keys '
                      '"ranges", "chars" and "cr_before_lf"')
    if not isinstance(spec["ranges"], list) or not isinstance(spec["chars"], list) or not isinstance(
            spec["cr_before_lf"], bool):
        raise Refusal("allowed_text in the config is malformed: ranges and chars are lists, cr_before_lf a boolean")
    ranges = []
    for pair in spec["ranges"]:
        if not isinstance(pair, list) or len(pair) != 2:
            raise Refusal("allowed_text in the config is malformed: each range is a [low, high] pair")
        low, high = code(pair[0]), code(pair[1])
        if low > high:
            raise Refusal("allowed_text in the config is malformed: the range %s-%s is backwards" % tuple(pair))
        ranges.append((low, high))
    return ranges, {code(c) for c in spec["chars"]}, spec["cr_before_lf"]


def disallowed_characters(text, allowed):
    """[(line, column, character)] for every character outside the allowed text `allowed` (see allowed_text): a CR
    passes only directly before LF (a lone CR can overwrite a line on a terminal)."""
    ranges, chars, cr_before_lf = allowed
    found = []
    line, column = 1, 0
    for index, char in enumerate(text):
        column += 1
        point = ord(char)
        ok = point in chars or any(low <= point <= high for low, high in ranges)
        if char == "\r":
            ok = cr_before_lf and text[index + 1:index + 2] == "\n"
        if not ok:
            found.append((line, column, char))
        if char == "\n":
            line, column = line + 1, 0
    return found


def check_invisible_text(repo, config, found_instructions=None):
    """Refuse reasons for every CEO-gated, governing or instruction file of the merge result (the index) that is
    not strict UTF-8 or holds a character outside the allowed text (the config's `allowed_text`, else the default).
    Other characters can spell text a terminal and `git diff` do not show, so a go would approve words the CEO
    cannot see. Instruction files that are not UTF-8 are already reported by check_instruction_imports and are not
    reported twice."""
    allowed = allowed_text(config)
    if found_instructions is None:
        found_instructions = instruction_entries(repo)
    instruction_names = {raw for raw, _m, _s in found_instructions}
    listing = git(["ls-files", "-s", "-z"], repo).stdout
    wanted = []
    for entry in listing.split(b"\0"):
        meta, _, raw = entry.partition(b"\t")
        fields = meta.split()
        if len(fields) != 3:
            continue
        name = raw.decode("utf-8", "replace")
        try:
            klass = atrio_paths.classify(name, config)
        except atrio_paths.PathError:
            klass = "governing"
        if klass in ("governing", "ceo_gated") or raw in instruction_names:
            wanted.append((raw, fields[1].decode("ascii")))
    blobs = read_blobs(repo, sorted({sha for _, sha in wanted}))
    reasons = []
    for raw, sha in wanted:
        name = show(raw.decode("utf-8", "replace"))
        data = blobs.get(sha)
        if data is None:
            reasons.append("%s is not a regular file's contents (its index entry is not a blob), so it cannot be "
                           "checked against the allowed text" % name)
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as err:
            if raw not in instruction_names:
                reasons.append("%s is a CEO-gated or governing file that is not strict UTF-8 (invalid byte at "
                               "offset %d), so it cannot be checked against the allowed text" % (name, err.start))
            continue
        hits = disallowed_characters(text, allowed)
        if hits:
            shown = "; ".join("U+%04X (%s) at line %d, column %d" % (
                ord(c), unicodedata.name(c, unicodedata.category(c)), ln, col) for ln, col, c in hits[:3])
            reasons.append("%s holds %d character(s) outside the allowed text, %s: a go or review cannot see "
                           "them (allowed: printable ASCII, TAB, LF, CR before LF, and the config's allowed_text)"
                           % (name, len(hits), shown))
    return reasons


_PROJECT_DIR = "$CLAUDE_PROJECT_DIR"
_SEATS = ("cto", "architect", "tl")


def _dollar_in_single_quotes(command):
    """True when a `$` sits inside single quotes in `command`: the shell would not expand it."""
    single = double = escaped = False
    for char in command:
        if escaped:
            escaped = False
        elif char == "\\" and not single:
            escaped = True
        elif char == "'" and not double:
            single = not single
        elif char == '"' and not single:
            double = not double
        elif char == "$" and single:
            return True
    return False


def hook_scripts(command):
    """([(path in the project, the word after it)], the command's words) for the `.py` a hook command names. A command
    with no `.py` names none. The forms read: `"$CLAUDE_PROJECT_DIR/x.py"`, `"$CLAUDE_PROJECT_DIR"/x.py` (the docs'
    form), `${CLAUDE_PROJECT_DIR}/x.py` and a path relative to the project (`x.py`, `./x.py`). Anything else that
    names a `.py` refuses the merge, because the tool must not guess at what the hook runs: an absolute path,
    another variable, `~`, `..`, a command that does not parse, a `$` in single quotes, and a `.py` that is not a
    word of its own (inside a quoted program, say, or after `#`: the lexer reads no comments)."""
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        lexer.commenters = ""
        tokens = list(lexer)
    except ValueError as exc:
        if ".py" not in command:
            return [], []
        raise Refusal("a hook command in .claude/settings.json names a .py but cannot be read (%s): %s" % (
            exc, show(command[:200]))) from None
    if ".py" not in command:
        return [], tokens
    if _dollar_in_single_quotes(command):
        raise Refusal("a hook command in .claude/settings.json names a .py and has a $ inside single quotes, which "
                      "the shell does not expand: %s" % show(command[:200]))
    found = []
    for index, token in enumerate(tokens):
        if not token.endswith(".py"):
            continue
        rel = token.replace("${CLAUDE_PROJECT_DIR}", _PROJECT_DIR)
        if rel.startswith(_PROJECT_DIR + "/"):
            rel = rel[len(_PROJECT_DIR) + 1:]
        elif rel.startswith("./"):
            rel = rel[2:]
        if (not rel or rel.startswith(("/", "~")) or "$" in rel or "\\" in rel or ":" in rel
                or any(part in ("", "..") for part in rel.split("/"))):
            raise Refusal("a hook command in .claude/settings.json names %s, which the tool cannot place in the "
                          "project (it reads $CLAUDE_PROJECT_DIR/x.py, \"$CLAUDE_PROJECT_DIR\"/x.py, "
                          "${CLAUDE_PROJECT_DIR}/x.py and a relative x.py)" % show(token))
        found.append((rel, tokens[index + 1] if index + 1 < len(tokens) else None))
    if command.count(".py") > len(found):
        raise Refusal("a hook command in .claude/settings.json holds .py %d time(s) but only %d word(s) end in "
                      ".py: the tool cannot tell what it runs: %s" % (command.count(".py"), len(found),
                                                                      show(command[:200])))
    return found, tokens


def settings_commands(project):
    """The hook commands of `<project>/.claude/settings.json`, as a list; None when the file is absent. A file that is
    not JSON refuses: it would break every session in the project."""
    path = os.path.join(project, ".claude", "settings.json")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8-sig") as handle:
            settings = json.load(handle)
    except (OSError, ValueError) as exc:
        raise Refusal("the merge result's .claude/settings.json cannot be read (%s): every session in the project "
                      "would break" % exc) from None
    commands = []

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("command"), str):
                commands.append(node["command"])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(settings.get("hooks") if isinstance(settings, dict) else None)
    return commands


def guard_entries(probe):
    """The guard scripts the result's own hooks run, in the result tree: every `.py` named by a command in
    `.claude/settings.json`'s hooks must exist, and those followed by `role` or `subagent` are the guards. With no
    settings file, or none naming a guard (not armed yet), the constant GUARD_ENTRY. A settings file that is not
    JSON, or a hook script that is missing, refuses: it would break every session as surely as a broken guard."""
    commands = settings_commands(probe)
    if commands is None:
        return [GUARD_ENTRY]
    guards = []
    for command in commands:
        found, tokens = hook_scripts(command)
        before = len(guards)
        for rel, following in found:
            if not os.path.isfile(os.path.join(probe, *rel.split("/"))):
                raise Refusal("a hook command in .claude/settings.json runs %s, which the merge result does not "
                              "have: every call it guards would fail" % show(rel))
            if following in ("role", "subagent") and rel not in guards:
                guards.append(rel)
        if any(t in ("role", "subagent") for t in tokens) and not any(
                f in ("role", "subagent") for _r, f in found):
            raise Refusal("a hook command in .claude/settings.json names role or subagent but no guard script the "
                          "tool can read (a module form, an option and the like are not read): %s"
                          % show(command[:200]))
    return guards or [GUARD_ENTRY]


def _role_with_a_seat(config):
    """A role key of the config's write_allowlist that holds a seat (cto, architect or tl): (key, seat) or None."""
    table = config.get("write_allowlist")
    for key in sorted(table) if isinstance(table, dict) else []:
        if key.rsplit("-", 1)[-1] in _SEATS:
            return key, key.rsplit("-", 1)[-1]
    return None


def _allowlisted_path(config, role):
    """A repository path on `role`'s write allowlist that is neither governing nor CEO-gated, or None: a pattern
    without wildcards as it stands, else a probe file in the folder the pattern names."""
    for pattern in config["write_allowlist"][role]:
        if not isinstance(pattern, str):
            continue
        candidates = [pattern] if not any(c in pattern for c in "*?[") else (
            [pattern.rstrip("*").rstrip("/") + "/guard-probe.md"] if pattern.endswith(("/**", "/*")) else [])
        for path in candidates:
            try:
                klass = atrio_paths.classify(path, config)
            except atrio_paths.PathError:
                continue
            if klass not in ("governing", "ceo_gated") and atrio_paths.match_any(path, config["write_allowlist"][role],
                                                                                 exact=True):
                return path
    return None


def guard_probe_calls(probe, scratch_root, config):
    """The harmless calls the guard must answer, as [(entry args, hook input, allowed)]: see `check_guard_starts`. The
    `probe` folder is where the guard runs; with a role that holds a seat, a seat file is written there, and only
    there. `scratch_root` holds the path no allowlist sees."""
    outside = os.path.join(scratch_root, "outside", "guard-probe.md")  # a Write the project's allowlists never see
    window = {"session_id": "merge-tool-probe", "transcript_path": os.path.join(probe, "transcript.jsonl"),
              "cwd": probe, "permission_mode": "default", "hook_event_name": "PreToolUse",
              "tool_use_id": "toolu_merge_tool_probe"}
    tools = [("Bash", {"command": "echo guard probe"}), ("Write", {"file_path": outside, "content": "x\n"}),
             ("Read", {"file_path": outside}),
             ("Agent", {"description": "probe", "prompt": "say hello", "subagent_type": "general-purpose"}),
             ("Edit", {"file_path": outside, "old_string": "a", "new_string": "b"}),
             ("SendMessage", {"to": "nobody", "message": "hello"})]
    calls = [(["subagent"], dict(window, tool_name=name, tool_input=data), True) for name, data in tools]
    calls += [(["subagent"], dict(window, agent_type=GUARD_PROBE_AGENT, tool_name=name, tool_input=data), True)
              for name, data in tools[:2]]
    inside = os.path.join(probe, "docs", "guard-probe.md")  # a docs-class path: the guard answers, and writes nothing
    calls.append((["subagent"], dict(window, agent_type=GUARD_PROBE_AGENT, tool_name="Write",
                                     tool_input={"file_path": inside, "content": "x\n"}), True))
    write = dict(window, tool_name="Write", tool_input=tools[1][1])
    seated = _role_with_a_seat(config)
    if seated:
        seats = os.path.join(probe, ".claude", "atrio", "seats")
        os.makedirs(seats, exist_ok=True)
        with open(os.path.join(seats, seated[1] + ".json"), "w", encoding="utf-8") as handle:
            json.dump({"session_id": window["session_id"]}, handle)
        calls.append((["role", seated[0]], write, True))
        listed = _allowlisted_path(config, seated[0])
        if listed:  # past the seat check, the class check and the allowlist match
            calls.append((["role", seated[0]], dict(window, tool_name="Write", tool_input={
                "file_path": os.path.join(probe, *listed.split("/")), "content": "x\n"}), True))
    calls.append((["role", GUARD_PROBE_ROLE], write, False))
    return calls


def guard_call_label(args, call):
    return "%s %s call to the %s entry" % ("main-window" if "agent_type" not in call and args[0] == "subagent" else
                                           "sub-agent" if args[0] == "subagent" else "role-window",
                                           call["tool_name"], args[0])


def run_guard_call(entry, args, call, probe, env, timeout=None):
    """The one convention for calling the guard as the hook does: the tool's interpreter, `-I <script> <args>`, the
    hook input on stdin, `probe` as the working folder, the time limit. Returns (exit code, stdout, stderr) as text;
    a time-out raises subprocess.TimeoutExpired."""
    proc = subprocess.run([sys.executable, "-I", entry] + list(args), cwd=probe, env=env,
                          input=json.dumps(call).encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=GUARD_TIMEOUT if timeout is None else timeout)
    return proc.returncode, proc.stdout.decode("utf-8", "replace").strip(), proc.stderr.decode("utf-8", "replace").strip()


def guard_answered(code, out, err, allowed):
    """True when the guard answered as expected: an allowed call is exit 0 with nothing on stdout (a deny decision is
    printed there) and nothing on stderr; a refused call is exit 0 with a well-formed deny and nothing on stderr."""
    if allowed:
        return code == 0 and not out and not err
    return code == 0 and not err and _is_deny(out)


def check_guard_starts(scratch, config):
    """Prove that the merge result's guard starts and answers harmless calls (docs/architect-findings.md A9).

    The result's index is exported to a probe folder beside the worktree (with an empty `.git` folder, which the
    guard wants in a main checkout), and each guard script is run there as the hook runs it: the tool's interpreter,
    `-I <script> <entry>`, a PreToolUse call on stdin, CLAUDE_PROJECT_DIR set. The script is the one the result's
    `.claude/settings.json` hooks name, else GUARD_ENTRY. The calls are harmless: the guard only answers, and a
    probe Write names a file that is never created:
    - the main window (no `agent_type`, the hook fields a role window sends) to the `subagent` entry, one call per
      kind of tool (Bash, Write, Read, Agent, Edit, SendMessage): each must pass;
    - an unnamed sub-agent type, to `subagent`: a Bash `echo`, a Write outside the project and a Write to a docs-class
      path in it (the guard's class and record checks): each must pass;
    - a role of the config's `write_allowlist` that holds a seat, with a seat file in the probe: a Write outside the
      project and a Write to a path on the role's allowlist, so the role entry runs past the seat check, the class
      check and the allowlist match;
    - an unknown role: it must be denied with a well-formed decision and exit 0.
    An allowed call is exit 0 with nothing on stdout (a deny decision is printed there) and nothing on stderr. A
    missing script, a crash, a deny where an allow is expected, noise or a time-out refuses the merge."""
    probe = os.path.join(scratch.root, "guard-probe")
    os.makedirs(probe)
    git(["checkout-index", "-a", "--prefix=" + probe.replace("\\", "/") + "/"], scratch.path)
    os.makedirs(os.path.join(probe, ".git"), exist_ok=True)
    calls = guard_probe_calls(probe, scratch.root, config)
    env = _env({"CLAUDE_PROJECT_DIR": probe})
    for script in guard_entries(probe):
        entry = os.path.join(probe, *script.split("/"))
        if not os.path.isfile(entry):
            raise Refusal("the merge result has no guard at %s: with the guard armed, every window in the project "
                          "would be locked (docs/architect-findings.md A9)" % script)
        for args, call, allowed in calls:
            label = guard_call_label(args, call)
            try:
                code, out, err = run_guard_call(entry, args, call, probe, env)
            except subprocess.TimeoutExpired:
                raise Refusal("the merge result's guard (%s) did not answer a harmless %s within %d s"
                              % (script, label, GUARD_TIMEOUT)) from None
            if not guard_answered(code, out, err, allowed):
                raise Refusal("the merge result's guard (%s) did not answer a harmless %s as expected (exit %d, "
                              "stdout %s, stderr %s): armed, it would lock every window in the project" % (
                                  script, label, code, show(out[:300]), show(err[:300])))


def _is_deny(out):
    try:
        decision = json.loads(out)["hookSpecificOutput"]
        return decision["permissionDecision"] == "deny" and decision["hookEventName"] == "PreToolUse"
    except (ValueError, KeyError, TypeError):
        return False


def read_blobs(repo, shas):
    """Blob contents by sha through one `git cat-file --batch`; None for anything that is not a blob."""
    if not shas:
        return {}
    data = git(["cat-file", "--batch"], repo, input_bytes=("\n".join(shas) + "\n").encode("ascii")).stdout
    out, pos = {}, 0
    for sha in shas:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].split()
        if len(header) == 3:  # `<sha> <type> <size>`: the contents follow, whatever the type
            size = int(header[2])
            out[sha] = data[nl + 1:nl + 1 + size] if header[1] == b"blob" else None
            pos = nl + 1 + size + 1
        else:  # `<name> missing`
            out[sha] = None
            pos = nl + 1
    return out


# ------------------------------------------------------------------------------------------ records


def parse_front_matter(text):
    """The one record grammar: front matter between two `---` lines, each line `key: value`.

    A value is a scalar or an inline list `[a, b]` (parsed to a list of strings). Nothing nested, no blank or
    continuation lines, no repeated key. Returns a dict, or None when the text is not a well-formed record."""
    if not isinstance(text, str):
        return None
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        return None
    fields = {}
    for line in lines[1:end]:
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*):(?: (.*))?", line)
        if not match or match.group(1) in fields:
            return None
        value = (match.group(2) or "").strip()
        if value.startswith("["):
            if not value.endswith("]"):
                return None
            items = [i.strip() for i in value[1:-1].split(",")]
            if items == [""]:
                items = []
            if any(not i or "[" in i or "]" in i for i in items):
                return None
            value = items
        elif "[" in value or "]" in value:
            return None
        fields[match.group(1)] = value
    return fields


def _scalar(rec, key, pattern=None):
    value = rec.get(key)
    if not isinstance(value, str) or not value:
        return None
    if pattern is not None and not re.fullmatch(pattern, value):
        return None
    return value


def _numbers(rec, key, required):
    value = rec.get(key)
    if value is None:
        return [] if not required else None
    if not isinstance(value, list) or not all(re.fullmatch(r"[0-9]+", v) for v in value):
        return None
    numbers = [int(v) for v in value]
    return None if len(set(numbers)) != len(numbers) else numbers


def read_verdict(rec):
    """A verdict dict, or None when the record does not count (malformed or inconsistent)."""
    if not isinstance(rec, dict):
        return None
    brief, branch = _scalar(rec, "brief", _BRIEF.pattern), _scalar(rec, "branch", _BRANCH.pattern)
    head, stage, verdict = _scalar(rec, "head", _SHA.pattern), _scalar(rec, "stage", "[12]"), _scalar(rec, "verdict")
    must_fix, ceo_only = _numbers(rec, "must_fix", True), _numbers(rec, "ceo_only", False)
    if None in (brief, branch, head, stage, must_fix, ceo_only) or verdict not in _VERDICTS:
        return None
    if not set(ceo_only) <= set(must_fix):
        return None
    if verdict != "FAIL" and must_fix:
        return None  # a PASS with a Must-fix
    if verdict == "FAIL" and stage == "2" and not must_fix:
        return None  # a stage-2 FAIL names at least one Must-fix
    return {"brief": brief, "branch": branch, "head": head, "stage": int(stage), "verdict": verdict,
            "must_fix": must_fix, "ceo_only": ceo_only}


def read_waiver(rec):
    if not isinstance(rec, dict) or rec.get("kind") != "waiver":
        return None
    brief, branch = _scalar(rec, "brief", _BRIEF.pattern), _scalar(rec, "branch", _BRANCH.pattern)
    head, finding = _scalar(rec, "head", _SHA.pattern), _scalar(rec, "finding", "[0-9]+")
    owner, reason = _scalar(rec, "owner"), _scalar(rec, "reason")
    if None in (brief, branch, head, finding, reason) or owner not in _OWNERS:
        return None
    return {"brief": brief, "branch": branch, "head": head, "finding": int(finding), "owner": owner}


def read_go(rec):
    """The CEO's go. One without `branch` and `head` does not count yet (consult 3, section 7)."""
    if not isinstance(rec, dict) or rec.get("kind") != "go":
        return None
    brief, branch = _scalar(rec, "brief", _BRIEF.pattern), _scalar(rec, "branch", _BRANCH.pattern)
    head, paths = _scalar(rec, "head", _SHA.pattern), rec.get("paths")
    if None in (brief, branch, head) or not isinstance(paths, list) or not paths:
        return None
    return {"brief": brief, "branch": branch, "head": head, "paths": paths}


def load_records(repo, base_sha):
    """Every record file under board/reviews and board/decisions on origin/main (direct children, `.md`, regular
    blobs). Returns (verdicts, waivers, gos), each a list of (file path, record)."""
    tree = git(["ls-tree", "-r", "-z", base_sha, "--", "board/reviews", "board/decisions"], repo).stdout
    wanted = []
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        meta, _, name = entry.partition(b"\t")
        try:
            mode, kind, sha = meta.decode("ascii").split()
            path = name.decode("utf-8")
        except (ValueError, UnicodeError):
            continue
        folder, _, leaf = path.rpartition("/")
        if mode in _REGULAR_MODES and kind == "blob" and leaf.endswith(".md") and folder in (
                "board/reviews", "board/decisions"):
            wanted.append((path, sha))
    blobs = read_blobs(repo, [sha for _, sha in wanted])
    verdicts, waivers, gos = [], [], []
    for path, sha in wanted:
        try:
            rec = parse_front_matter((blobs[sha] or b"").decode("utf-8"))
        except UnicodeError:
            continue
        if rec is None:
            continue
        if path.startswith("board/reviews/"):
            verdict = read_verdict(rec)
            if verdict:
                verdicts.append((path, verdict))
        else:
            for reader, bucket in ((read_waiver, waivers), (read_go, gos)):
                found = reader(rec)
                if found:
                    bucket.append((path, found))
    return verdicts, waivers, gos


# ------------------------------------------------------------------------------------------ checks


def main_only_patterns(config):
    """The built-in patterns plus the config's `main_only` list (a malformed list is a refusal)."""
    extra = config.get("main_only", [])
    try:
        atrio_paths.check_patterns("main_only", extra)
    except atrio_paths.ConfigError as exc:
        raise Refusal(str(exc)) from None
    return list(MAIN_ONLY_DEFAULT) + [p for p in extra if p not in MAIN_ONLY_DEFAULT]


def main_only_hit(name, config):
    """True when `name` (any ASCII case) matches a main-only pattern, or is the folder a `x/**` pattern names."""
    patterns = main_only_patterns(config)
    if atrio_paths.match_any(name, patterns, exact=False):
        return True
    return any(name.translate(_FOLD) == p[:-3].translate(_FOLD) for p in patterns if p.endswith("/**"))


def check_paths(entries, config, ignored):
    """The per-name refusals. `entries` is [(old_mode, new_mode, status, name_bytes)] from every diff the tool
    looked at. Returns (reasons, classes by name)."""
    reasons, classes = [], {}
    for old, new, _status, raw in entries:
        try:
            name = raw.decode("utf-8")
        except UnicodeError:
            reasons.append("a name is not valid UTF-8: %s" % show(raw))
            continue
        for mode in (old, new):
            if mode not in _REGULAR_MODES and mode != _ABSENT:
                reasons.append("%s has mode %s: only regular files (100644, 100755) merge through the tool"
                               % (show(name), mode))
                break
        try:
            klass = atrio_paths.classify(name, config)
        except atrio_paths.PathError as exc:
            reasons.append("%s: %s" % (show(name), exc))
            continue
        classes[name] = klass
        if klass == "governing":
            reasons.append("%s is a governing path (or a name outside the plain set): it changes only in an /atrio "
                           "window, never through the tool" % show(name))
        if main_only_hit(name, config):
            reasons.append("%s is main-only (board/** and the config's main_only patterns): the roles write it "
                           "directly on main (briefs, state, reviews, decisions), never through a branch"
                           % show(name))
    for name in sorted(ignored):
        reasons.append("%s is covered by the base's ignore rules: git would overwrite a local file there without "
                       "a word" % show(name))
    return sorted(set(reasons)), classes


def last_touching(repo, base_sha, head, per_commit, wanted):
    """The last commit in base..head whose first-parent diff touches a class in `wanted`.

    Returns (sha or None, reason or None). The last one is the single newest member: every other such commit is its
    ancestor. When several are unrelated there is no last one, and the answer is a reason."""
    order = git_text(["rev-list", "--topo-order", "%s..%s" % (base_sha, head)], repo).split()
    members = [c for c in order if any(k in wanted for k in per_commit[c].values())]
    if not members:
        return None, None
    last = members[0]  # topological order lists every commit before its parents, so no member is newer
    inside = set(git_text(["rev-list", "%s..%s" % (base_sha, last)], repo).split())
    if not all(m in inside for m in members):
        return None, "the branch's %s commits do not form one line, so there is no single last one to review" % (
            "/".join(sorted(wanted)))
    return last, None


def find_verdict(verdicts, branch, last, brief):
    found = [(p, v) for p, v in verdicts if v["branch"] == branch and v["head"] == last
             and (brief is None or v["brief"] == brief)]
    if len(found) > 1:
        raise Refusal("more than one verdict file names %s at %s: %s" % (
            branch, last[:8], ", ".join(p for p, _ in found)))
    return found[0] if found else (None, None)


def check_conditions(repo, base_sha, head, branch, brief, per_commit, classes, records):
    """STANDARD section 6 conditions 1, 2 and 4 (condition 3 is the required check). Returns (brief, verdict file
    or None, other record files to name in the merge message)."""
    verdicts, waivers, gos = records
    named = []
    last, why = last_touching(repo, base_sha, head, per_commit, {"ceo_gated", "code"})
    if why:
        raise Refusal(why)
    verdict_file = None
    if last is None:
        if brief is None:
            raise Refusal("a docs-only branch has no verdict to name its brief: pass --brief")
    else:
        verdict_file, verdict = find_verdict(verdicts, branch, last, brief)
        if verdict is None:
            raise Refusal("no verdict names %s at %s, the last head that touched a non-docs path (the verdict "
                          "must be in board/reviews on origin/main, well formed and consistent)" % (branch, last))
        if verdict["stage"] != 2:
            raise Refusal("the verdict %s is a stage-1 result; condition 1 needs a stage-2 review" % verdict_file)
        brief = verdict["brief"]
        if verdict["verdict"] == "FAIL":
            problems = []
            for finding in verdict["must_fix"]:
                mine = [(p, w) for p, w in waivers if (w["brief"], w["branch"], w["head"], w["finding"]) ==
                        (brief, branch, last, finding)]
                if not mine:
                    problems.append("Must-fix %d of %s is not waived at %s" % (finding, verdict_file, last[:8]))
                elif finding in verdict["ceo_only"] and not any(w["owner"] == "CEO" for _, w in mine):
                    problems.append("Must-fix %d is marked ceo_only: only the CEO may waive it" % finding)
                else:
                    named.extend(p for p, _ in mine)
            if problems:
                raise Refusal(*problems)
    gated = sorted(n for n, k in classes.items() if k == "ceo_gated")
    if gated:
        last_gated, why = last_touching(repo, base_sha, head, per_commit, {"ceo_gated"})
        if why:
            raise Refusal(why)
        covering = [(p, g) for p, g in gos if g["branch"] == branch and g["head"] == last_gated
                    and g["brief"] == brief and set(gated) <= set(g["paths"])]
        if not covering:
            raise Refusal("CEO-gated %s need the CEO's recorded go in board/decisions on origin/main: kind: go, "
                          "brief %s, branch %s, head %s (the last commit on a CEO-gated path), paths covering "
                          "every one" % (", ".join(show(n) for n in gated), brief, branch, last_gated))
        named.append(covering[0][0])
    return brief, verdict_file, named


# ------------------------------------------------------------------------------------------ the run


def _force_rm(func, path, _exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


class Scratch:
    """A temporary folder that holds the scratch worktree; removed on exit, whatever happened."""

    def __init__(self, repo):
        self.repo = repo
        self.root = tempfile.mkdtemp(prefix="atrio-merge-")
        self.path = os.path.join(self.root, "wt")
        self.added = False

    def add(self, sha):
        git(["worktree", "add", "--detach", self.path, sha], self.repo)
        self.added = True

    def close(self):
        if self.added:
            git(["worktree", "remove", "--force", self.path], self.repo, check=False)
        try:  # a failed clean-up must never turn a pushed merge into "nothing pushed"
            if sys.version_info >= (3, 12):
                shutil.rmtree(self.root, onexc=_force_rm)
            else:
                shutil.rmtree(self.root, onerror=_force_rm)
        except OSError as exc:
            print("warning: could not remove the scratch folder %s: %s" % (self.root, exc), file=sys.stderr)


def say(text):
    print(text, flush=True)


def advance_main_checkout(repo, sha):
    """Fast-forward the main checkout to `sha`. Never resets, stashes or forces. Returns True when advanced."""
    head = git(["symbolic-ref", "--short", "-q", "HEAD"], repo, check=False)
    branch = head.stdout.decode("utf-8", "replace").strip()
    if branch != BASE:
        say("merged on origin; main checkout not advanced: it is on %s, not %s" % (branch or "a detached HEAD", BASE))
        return False
    proc = git(["merge", "--ff-only", "--no-overwrite-ignore", sha], repo, check=False)
    if proc.returncode != 0:
        say("merged on origin; main checkout not advanced: %s" % (
            (proc.stderr + proc.stdout).decode("utf-8", "replace").strip().replace("\n", " | ")))
        return False
    say("main checkout advanced to %s" % sha)
    return True


def finish_merged(repo, sha):
    return EXIT_OK if advance_main_checkout(repo, sha) else EXIT_NOT_ADVANCED


def run_required_check(scratch_path):
    """The required check: the full suite on the merge result. Returns the suite's literal result line."""
    env = _env({"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"})
    cmd = [sys.executable, "-m", "pytest"] + SUITE + ["-q", "-p", "no:cacheprovider"]
    try:
        proc = subprocess.run(cmd, cwd=scratch_path, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=SUITE_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise Refusal("the required check (the full suite) timed out after %d s" % SUITE_TIMEOUT) from None
    out = proc.stdout.decode("utf-8", "replace")
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    result = lines[-1] if lines else ""
    if proc.returncode != 0 or not _RESULT_LINE.match(result) or _BAD_RESULT.search(result):
        tail = "\n".join(lines[-15:])
        raise Refusal("the required check failed on the merge result (exit %d): %s; if the branch passes alone, "
                      "rebase it onto origin/main and have it reviewed again\n%s" % (
                          proc.returncode, result or "no output", tail))
    return result


def merge_message(branch, head, brief, verdict_file, records, result):
    lines = ["Merge %s (brief %s)" % (branch, brief), "",
             "Brief: %s" % brief, "Branch: %s" % branch, "Head: %s" % head,
             "Verdict: %s" % (verdict_file or "none (docs-only branch)")]
    lines += ["Record: %s" % r for r in records]
    lines += ["Required check: %s" % result, "Merged by tools/merge.py"]
    return "\n".join(lines) + "\n"


def merge(repo, branch, head, brief):
    scratch = Scratch(repo)
    try:
        git(["fetch", "--quiet", REMOTE, "+refs/heads/%s:%s" % (BASE, BASE_REF)], repo)
        base_sha = git_text(["rev-parse", "--verify", BASE_REF + "^{commit}"], repo)
        if is_ancestor(repo, head, base_sha):
            say("already merged: %s is in %s/%s at %s" % (head, REMOTE, BASE, base_sha))
            return finish_merged(repo, base_sha)

        remote_ref = "refs/remotes/%s/%s" % (REMOTE, branch)
        fetched = git(["fetch", "--quiet", REMOTE, "+refs/heads/%s:%s" % (branch, remote_ref)], repo, check=False)
        if fetched.returncode != 0:
            raise Refusal("cannot fetch %s from %s: %s" % (branch, REMOTE, fetched.stderr.decode(
                "utf-8", "replace").strip()))
        at = git_text(["rev-parse", "--verify", remote_ref + "^{commit}"], repo)
        if at != head:
            raise Refusal("%s/%s is at %s, not at the head you named (%s)" % (REMOTE, branch, at, head))

        cfg = git(["cat-file", "blob", "%s:.claude/atrio.json" % base_sha], repo, check=False)
        if cfg.returncode != 0:
            raise Refusal("%s/%s has no .claude/atrio.json: the path classes cannot be read" % (REMOTE, BASE))
        try:
            config = atrio_paths.parse_config(cfg.stdout.decode("utf-8-sig"))
        except (atrio_paths.ConfigError, UnicodeError) as exc:
            raise Refusal("the path classes on %s/%s are unreadable: %s" % (REMOTE, BASE, exc)) from None
        missing = [(klass, p) for klass, patterns in REQUIRED_PATTERNS.items() for p in patterns
                   if p not in config["paths"][klass]]
        if missing:
            raise Refusal("the tool is not in use until the config on %s/%s lists %s (the CEO's ruling on nested "
                          "instruction and configuration files; lane D's patch)" % (REMOTE, BASE, ", ".join(
                              "%s as %s" % (p, k) for k, p in missing)))
        main_only_patterns(config)  # a malformed `main_only` refuses here, whatever the diff holds
        allowed_text(config)  # so does a malformed `allowed_text`
        if config.get("integration_branch", BASE) != BASE:
            raise Refusal("atrio.json names the integration branch %r; this tool merges into %s" % (
                config.get("integration_branch"), BASE))

        fork = git(["merge-base", base_sha, head], repo, check=False)
        if fork.returncode != 0:
            raise Refusal("%s shares no history with %s/%s" % (branch, REMOTE, BASE))
        fork_sha = fork.stdout.decode("ascii").strip()

        # What the branch changes: the net diff and every commit's own diff against its first parent.
        entries = list(raw_diff(repo, [fork_sha, head]))
        per_commit = {}
        listing = git_text(["rev-list", "--topo-order", "--parents", "%s..%s" % (base_sha, head)], repo)
        for line in listing.splitlines():
            commit, *parents = line.split()
            if not parents:
                raise Refusal("commit %s has no parent" % commit)
            if len(parents) > 1:
                raise Refusal("commit %s is a merge commit: a crafted merge can hide earlier commits from the "
                              "first-parent walk, so the branch must be linear (rebase it, and have it "
                              "reviewed again)" % commit)
            diff = raw_diff(repo, [parents[0], commit])
            entries.extend(diff)
            per_commit[commit] = {}
            for _old, _new, _status, raw in diff:
                try:
                    per_commit[commit][raw.decode("utf-8")] = None
                except UnicodeError:
                    pass  # check_paths refuses a name that is not UTF-8
        if not per_commit:
            raise Refusal("%s has no commits beyond %s/%s" % (branch, REMOTE, BASE))

        scratch.add(base_sha)
        names = sorted({raw for _o, _n, _s, raw in entries})
        proc = git(["check-ignore", "--no-index", "-z", "--stdin"], scratch.path,
                   input_bytes=b"".join(n + b"\0" for n in names), check=False)
        if proc.returncode not in (0, 1):
            raise GitError("git check-ignore failed: %s" % proc.stderr.decode("utf-8", "replace").strip())
        ignored = {n.decode("utf-8", "replace") for n in proc.stdout.split(b"\0") if n}
        reasons, classes = check_paths(entries, config, ignored)
        if reasons:
            raise Refusal(*reasons)
        for commit, found in per_commit.items():
            per_commit[commit] = {n: classes[n] for n in found}

        records = load_records(repo, base_sha)
        brief, verdict_file, named = check_conditions(repo, base_sha, head, branch, brief, per_commit, classes,
                                                      records)

        # Condition 3: the merge itself, then the required check on its result.
        proc = git(["merge", "--no-ff", "--no-commit", "--no-edit", head], scratch.path, check=False)
        if proc.returncode != 0:
            raise Refusal("the branch does not merge cleanly into %s/%s at %s (%s): rebase it onto %s/%s and have "
                          "it reviewed again" % (
                              REMOTE, BASE, base_sha[:8], (proc.stdout + proc.stderr).decode(
                                  "utf-8", "replace").strip().replace("\n", " | "), REMOTE, BASE))
        result_entries = raw_diff(scratch.path, ["--cached", base_sha])
        again, _ = check_paths(result_entries, config, set())
        extra = [n.decode("utf-8", "replace") for _o, _n, _s, n in result_entries if n not in set(names)]
        if again or extra:
            raise Refusal(*(again + ["the merge result changes %s, which the branch's own diffs do not show"
                                     % show(n) for n in extra]))
        tree = git_text(["write-tree"], scratch.path)
        found = instruction_entries(scratch.path)
        problems = (check_instruction_imports(scratch.path, found)
                    + check_instruction_attributes(scratch.path, found)
                    + check_invisible_text(scratch.path, config, found))
        if problems:
            raise Refusal(*problems)
        check_guard_starts(scratch, config)
        result = run_required_check(scratch.path)
        if git(["diff", "--quiet"], scratch.path, check=False).returncode != 0:
            raise Refusal("the suite changed tracked files in the scratch worktree; the merge result is not "
                          "the tested one")
        if git_text(["write-tree"], scratch.path) != tree:
            raise Refusal("the suite changed the index of the scratch worktree; the merge result is not the "
                          "tested one")
        message = merge_message(branch, head, brief, verdict_file, named, result)
        merged = git_text(["commit-tree", tree, "-p", base_sha, "-p", head, "-F", "-"], scratch.path,
                          input_bytes=message.encode("utf-8"))

        push = git(["push", "--quiet", REMOTE, "%s:refs/heads/%s" % (merged, BASE)], scratch.path, check=False)
        if push.returncode != 0:
            say("push rejected, so the base moved or origin refused it; nothing changed on origin. Re-run the "
                "same command.")
            say(push.stderr.decode("utf-8", "replace").strip())
            return EXIT_PUSH_REJECTED
        say("merged %s into %s on origin at %s" % (branch, BASE, merged))
        say("required check: %s" % result)
        git(["fetch", "--quiet", REMOTE, "+refs/heads/%s:%s" % (BASE, BASE_REF)], repo, check=False)
        return finish_merged(repo, merged)
    finally:
        scratch.close()


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # a name the console cannot encode must never fail a pushed merge
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(prog="merge.py", description="Merge an issue branch on STANDARD section 6.")
    parser.add_argument("branch", help="issue/<slug>")
    parser.add_argument("head", help="the branch's full 40-character head sha")
    parser.add_argument("--brief", help="the brief id; required for a docs-only branch")
    parser.add_argument("--repo", help="the main checkout (default: found from the current folder)")
    args = parser.parse_args(argv)
    try:
        if not _BRANCH.fullmatch(args.branch) or ".." in args.branch or args.branch.endswith((".", ".lock")):
            raise Refusal("the branch must be issue/<slug>, got %s" % show(args.branch))
        if not _SHA.fullmatch(args.head):
            raise Refusal("the head must be the full 40-character lower-case sha, got %s" % show(args.head))
        if args.brief is not None and not _BRIEF.fullmatch(args.brief):
            raise Refusal("the brief id is malformed: %s" % show(args.brief))
        repo = os.path.abspath(args.repo) if args.repo else default_repo(os.getcwd())
        return merge(repo, args.branch, args.head, args.brief)
    except Refusal as refusal:
        for reason in refusal.reasons:
            print("REFUSED: %s" % reason, file=sys.stderr)
        return EXIT_REFUSED
    except (GitError, OSError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
