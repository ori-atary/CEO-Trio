"""The trio's guards: a role guard and a sub-agent guard, both called from PreToolUse hooks.

They stop drift and accidents, not a determined agent (STANDARD section 2). `docs/trio-guard.md` says, for each
rule, whether it is enforced (a file or Agent tool call is refused) or a drift guard (a command pattern).

Entry points (the hook command: `"$TRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/trio_guard.py" <entry> <arg> || exit 2`)
  role <skill>   the main window of a role, `<skill>` as a key of `write_allowlist` (for example ceo-trio-tl).
                 Held: I1, I2 (file writes only on the role's `write_allowlist`), I1 (the CTO and the Architect spawn
                 only `readonly_agent_types`), I6 (no governing or CEO-gated path), I8 (the call's session id must be
                 the seat file's).
  subagent       a sub-agent, keyed on the hook input's `agent_type`, read against `sub_agents` in the config.
                 A call with no `agent_type` (the main window) is not its business and passes.

Behaviour
  - The hook input is JSON on stdin. The main checkout is `$CLAUDE_PROJECT_DIR`, never the session's cwd; the
    config is `<main checkout>/.claude/trio.json`; the seat files are `<main checkout>/.claude/trio/seats/`.
  - A refusal prints a PreToolUse `deny` decision on stdout and exits 0. Anything unexpected (a crash, bad input)
    prints to stderr and exits 2, which blocks the call too: the guard fails closed.
  - Config missing, invalid or lacking what the rule needs: refuse. Never a default config.
  - File paths go through trio_paths.to_repo_relative and classify. A path it cannot place is refused ("give a
    full drive path"). A path outside the repository is not the guard's business for a role or a worker; for a
    reviewer it is the only place a write may go.
  - Grants match with exact case (trio_paths.match_any exact=True); protection folds ASCII case.
  - Commands (Bash, PowerShell) are also scanned for the plain forms that write a file (a redirect, `tee`, `cp`,
    `mv`, `sed -i`, `Set-Content` and the like). A write to a `settings.local.json`, anywhere, is refused for every
    caller; a write to a governing or CEO-gated path is refused for a role and for a sub-agent whose `no_write`
    names that class. That too reads text only; docs/trio-guard.md lists the forms and the limits.
  - Commands (Bash, PowerShell) are scanned for `git merge`, `git push` and the like. That is a drift guard: it
    reads the command text, and a determined agent gets past it.

Importing: the hook runs this file with `-I`, so the file adds its own folder to sys.path before importing
trio_paths. A test imports it as `import trio_guard` after adding `tools/` to sys.path.
"""
import fnmatch
import json
import os
import re
import shlex
import sys

sys.dont_write_bytecode = True  # a hook must leave no __pycache__ in the checkout it guards
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trio_paths as tp  # noqa: E402

SEATS = ("cto", "architect", "tl")
SPAWN_LIMITED = ("cto", "architect")  # roles whose Agent spawns are limited to readonly_agent_types
RECORD_PATHS = ("board/reviews/**", "board/decisions/**")  # a worker's default no-write folders (STANDARD section 6)
FILE_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
PATH_KEYS = ("file_path", "notebook_path")
COMMAND_TOOLS = ("Bash", "PowerShell")
AGENT_TOOLS = ("Agent", "Task")
MESSAGE_TOOLS = ("SendMessage",)
REVIEWER_GIT_REFUSED = ("commit", "push", "merge", "rebase", "cherry-pick", "am", "revert",
                        "checkout", "reset", "switch", "restore", "stash", "clean")
# An agent_type that trio.json does not name (general-purpose, a made-up type) gets the strictest rules: no
# governing or CEO-gated write, no record folders, no merge, no push to the integration branch.
UNNAMED_AGENT = {"no_write": ["governing", "ceo_gated"], "no_merge": True, "no_push_to": ["main"]}
SHELLS = ("bash", "sh", "zsh", "dash", "pwsh", "powershell", "cmd", "eval")
WRAPPERS = ("command", "env", "sudo", "nohup", "time", "exec", "if", "then", "do", "else", "elif", "while", "until",
            "{", "!")
GIT_OPTIONS_WITH_ARG = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env")
SEAT_READ_TRIES = 5
INTERPRETERS = ("py", "pypy", "pythonw", "node", "bash", "sh", "zsh", "dash", "pwsh", "powershell")
_ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")


class Refuse(Exception):
    """The call is refused; the message is the reason the model sees."""


# -- config ------------------------------------------------------------------------------------------------

def _config(root):
    try:
        return tp.load_config(os.path.join(root, ".claude", "trio.json"))
    except tp.ConfigError as exc:
        raise Refuse("the guard cannot read .claude/trio.json in the main checkout (%s); every guarded call is "
                     "refused until it is fixed in a /trio window" % exc) from None


def _patterns(config, section, key):
    table = config.get(section)
    if not isinstance(table, dict) or key not in table:
        raise Refuse("trio.json has no %s.%s; the guard refuses" % (section, key))
    try:
        tp.check_patterns("%s.%s" % (section, key), table[key])
    except tp.ConfigError as exc:
        raise Refuse(str(exc)) from None
    return table[key]


# -- file paths --------------------------------------------------------------------------------------------

def _rel(tool_input, root):
    """The repo-relative name a file tool call writes, or None when it is outside the repository."""
    paths = [tool_input[k] for k in PATH_KEYS if k in tool_input]
    if len(paths) != 1:
        raise Refuse("the call names no single file path; give a full drive path in file_path")
    try:
        return tp.to_repo_relative(paths[0], root)
    except tp.PathError as exc:
        raise Refuse("cannot place %r in the repository (%s); give a full drive path" % (paths[0], exc)) from None


def _class_of(rel, config):
    try:
        return tp.classify(rel, config)
    except tp.PathError as exc:
        raise Refuse("cannot class %r (%s)" % (rel, exc)) from None


# -- the seat (I8) -----------------------------------------------------------------------------------------

def seat_of(role):
    """The seat a role key holds: the part after its last '-', when that is one of SEATS (as in the gauge)."""
    seat = role.rsplit("-", 1)[-1] if "-" in role else ""
    return seat if seat in SEATS else None


def _check_seat(role, session_id, root):
    seat = seat_of(role)
    if seat is None:
        raise Refuse("role %r holds no seat (cto, architect or tl); the guard refuses" % role)
    path = os.path.join(root, ".claude", "trio", "seats", seat + ".json")
    type_it = "type your role command (/%s) in this window to take the seat" % role
    record = None
    for attempt in range(SEAT_READ_TRIES):
        try:
            with open(path, encoding="utf-8") as handle:
                record = json.load(handle)
            break
        except FileNotFoundError:
            raise Refuse("no seat file for %s: %s" % (seat, type_it)) from None
        except PermissionError:  # a claim's replace is in progress: wait and read again
            if attempt + 1 < SEAT_READ_TRIES:
                time.sleep(0.05)
        except (OSError, ValueError):
            raise Refuse("the %s seat file is unreadable: %s" % (seat, type_it)) from None
    if record is None:
        raise Refuse("the %s seat file stayed locked: try again, or %s" % (seat, type_it))
    holder = record.get("session_id") if isinstance(record, dict) else None
    if not isinstance(holder, str) or not holder:
        raise Refuse("the %s seat file is invalid: %s" % (seat, type_it))
    if not isinstance(session_id, str) or session_id != holder:
        raise Refuse("this window no longer holds the %s seat (a newer window claimed it, or this session was "
                     "cleared): %s" % (seat, type_it))


# -- commands (a drift guard) --------------------------------------------------------------------------------

def _split_lines(command):
    """Replace newlines outside quotes with ';', so each line is its own command."""
    out, quote = [], None
    for ch in command:
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "\n":
            ch = " ; "
        out.append(ch)
    return "".join(out)


def _simple_commands(command, depth=0):
    """The simple commands in a command line, each as (program, args). Reads text only."""
    return _parse(command, depth)[0]


_DURATION = re.compile(r"^[0-9]+(\.[0-9]+)?[smhd]?$")


def _strip_wrapper(words):
    """The command a `timeout`, `stdbuf`, `nice` or `winpty` runs (its options and duration skipped), or None when
    `words` does not start with one of them."""
    name = os.path.basename(words[0].replace("\\", "/")).lower()
    if name.endswith(".exe"):
        name = name[:-4]
    takes_value = {"timeout": ("-s", "-k", "--signal", "--kill-after"), "stdbuf": ("-i", "-o", "-e"),
                   "nice": ("-n", "--adjustment"), "winpty": ()}.get(name)
    if takes_value is None:
        return None
    i = 1
    while i < len(words) and words[i].startswith("-") and len(words[i]) > 1:
        i += 2 if words[i] in takes_value else 1
    if name == "timeout" and i < len(words) and _DURATION.match(words[i]):
        i += 1
    return words[i:]


def _parse(command, depth=0):
    """(the simple commands as (program, args), the files the line's redirects write). Reads text only."""
    # a digit glued to a redirect operator (`2>&1`) is a descriptor: mark it, so `--max-budget-usd 1 < f` keeps its 1
    lex = shlex.shlex(re.sub(r"(?<![^\s;&|()])(\d+)(?=[<>])", "\x01\\1", _split_lines(command)), posix=True,
                      punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    lex.escape = ""  # keep a Windows path's backslashes in a token (an escaped quote is a named limit)
    try:
        tokens = list(lex)
    except ValueError:
        tokens = command.split()
    found, current, target, redirects = [], [], False, []
    for token in tokens + [";"]:
        if token[:1] == "\x01" and token[1:].isdigit():
            continue  # the descriptor of `2>&1`
        token = token.replace("\x01", "")
        separator = bool(token) and all(c in ";&|()" for c in token)
        if target and not separator:
            if target == "write" and not token.isdigit() and token != "-":
                redirects.append(token)  # `> f`, `>> f`, `&> f`, `1> f`, `>| f`: the file is written
            target = False  # the file a redirect names is not an argument
            continue
        target = False
        if separator:
            if current:
                found.append(current)
            current = []
        elif token and all(c in "<>&|" for c in token) and ("<" in token or ">" in token):
            target = "write" if ">" in token else "read"  # `2>&1`, `>>`, `&>`, `> out`: no argument of the command
        else:
            current.append(token)
    simple = []
    for words in found:
        while words:
            if _ENV_ASSIGNMENT.match(words[0]) or words[0].lower() in WRAPPERS:
                words = words[1:]
                continue
            inner = _strip_wrapper(words)
            if inner is None:
                break
            words = inner
        if not words:
            continue
        program = os.path.basename(words[0].replace("\\", "/")).lower()
        if program.endswith(".exe"):
            program = program[:-4]
        args = words[1:]
        simple.append((program, args))
        if program in SHELLS and depth < 3:  # `bash -c "git push origin main"`
            for arg in args:
                if " " in arg:
                    inner, inner_redirects = _parse(arg, depth + 1)
                    simple.extend(inner)
                    redirects.extend(inner_redirects)
    return simple, redirects


# -- shell writes to a protected path (a drift guard) -------------------------------------------------------

SETTINGS_LOCAL = "settings.local.json"  # outranks the committed settings; it can switch every guard off
SHELL_CLASSES = ("governing", "ceo_gated")
# Programs that change or remove every file they are given.
MOVES = ("mv", "move")  # the sources go away, the destination is written
WRITES_EVERY_ARG = ("tee", "rm", "rmdir", "del", "erase", "unlink", "touch", "truncate", "shred", "ren", "rename")
# Programs that write only the destination, the last argument (or the one `-t` / `--target-directory` names).
WRITES_LAST_ARG = ("cp", "install", "ln", "copy", "xcopy", "rsync")
CMD_PROGRAMS = ("move", "del", "erase", "ren", "rename", "copy", "xcopy")  # `/Y`-style switches are not files
# PowerShell cmdlets and their aliases: (the slots they write). Slots are filled by name, then by position:
# slot 0 is -Path, slot 1 is -Destination.
PS_SLOTS_0 = ("tee-object", "set-content", "sc", "add-content", "ac", "out-file", "new-item", "ni", "remove-item", "ri",
              "clear-content", "rename-item", "rni")
PS_SLOTS_BOTH = ("move-item", "mi")  # both are written (the source goes away)
PS_SLOTS_DEST = ("copy-item", "cpi")  # only the destination is written
PS_PATH_PARAMS = ("-path", "-literalpath", "-filepath", "-pspath", "-lp")
PS_DEST_PARAMS = ("-destination",)
PS_NAME_PARAMS = ("-name",)  # New-Item's file name inside -Path
PS_VALUE_PARAMS = ("-value", "-itemtype", "-encoding", "-width", "-stream", "-filter", "-include", "-exclude",
                   "-newname", "-variable", "-inputobject", "-type", "-credential")
_SED_IN_PLACE = re.compile(r"^-[A-Za-z]*i")


def _options_split(args, with_value=()):
    """(the non-option arguments, the values of the options named in with_value). `--` ends the options."""
    plain, values, i, ended = [], [], 0, False
    while i < len(args):
        arg = args[i]
        if not ended and arg == "--":
            ended = True
        elif not ended and arg.startswith("-") and len(arg) > 1:
            name, _, inline = arg.partition("=")
            if name in with_value or arg in with_value:
                if inline:
                    values.append(inline)
                elif i + 1 < len(args):
                    values.append(args[i + 1])
                    i += 1
        else:
            plain.append(arg)
        i += 1
    return plain, values


def _powershell_targets(program, args):
    named_path, named_dest, named_name, positional, i = [], [], [], [], 0
    while i < len(args):
        arg = args[i]
        if arg.startswith("-") and len(arg) > 1 and not arg[1].isdigit():
            name, colon, inline = arg.partition(":")
            name = name.lower()
            takes = (name in PS_PATH_PARAMS or name in PS_DEST_PARAMS or name in PS_VALUE_PARAMS
                     or name in PS_NAME_PARAMS)
            value = inline if colon else (args[i + 1] if takes and i + 1 < len(args) else None)
            if takes and not colon:
                i += 1
            if value is not None:
                if name in PS_PATH_PARAMS:
                    named_path.append(value)
                elif name in PS_DEST_PARAMS:
                    named_dest.append(value)
                elif name in PS_NAME_PARAMS:
                    named_name.append(value)
        else:
            positional.append(arg)
        i += 1
    path = named_path[:1] or positional[:1]
    rest = positional[1:] if not named_path else positional
    dest = named_dest[:1] or rest[:1]
    if program in ("new-item", "ni") and named_name:
        return [((path[0] if path else ".") + "/" + named_name[0], False)]  # `-Path . -Name X` is `./X`
    if program in PS_SLOTS_0:
        return [(n, program in ("remove-item", "ri", "rename-item", "rni")) for n in path]
    if program in PS_SLOTS_BOTH:
        return [(n, True) for n in path] + [(n, False) for n in dest]  # the source goes away
    return [(n, False) for n in dest]  # copy-item


def _sed_files(args):
    """The files a `sed -i` command line changes: its plain arguments, less the script (the first one, when no
    `-e` or `-f` gives it)."""
    kept, scripted, i = [], False, 0
    while i < len(args):
        arg = args[i]
        if re.fullmatch(r"-[A-Za-z]*[ef]", arg) or arg in ("--expression", "--file"):
            scripted, i = True, i + 2
        elif arg.startswith(("--expression=", "--file=")):
            scripted, i = True, i + 1
        else:
            kept.append(arg)
            i += 1
    plain = _options_split(kept)[0]
    return plain if scripted else plain[1:]


def _program_targets(program, args):
    """(file, removed) for each file one simple command writes: the text the command gave it, and whether the
    command removes or moves it away (a `mv` source, an `rm` argument; not a `mv` destination)."""
    if program in PS_SLOTS_0 or program in PS_SLOTS_BOTH or program in PS_SLOTS_DEST:
        return _powershell_targets(program, args)
    if program in CMD_PROGRAMS:
        args = [a for a in args if not re.match(r"^/[A-Za-z?]{1,2}$", a)]
    if program in MOVES:
        plain, values = _options_split(args, ("-t", "--target-directory"))
        if values:
            return [(n, True) for n in plain] + [(n, False) for n in values]
        return [(n, True) for n in plain[:-1]] + [(n, False) for n in plain[-1:]]
    if program in WRITES_EVERY_ARG:
        plain, values = _options_split(args, ("-t", "--target-directory"))
        return [(n, program in DESTRUCTIVE) for n in plain + values]
    if program in WRITES_LAST_ARG:
        plain, values = _options_split(args, ("-t", "--target-directory"))
        return [(n, False) for n in (values or plain[-1:])]
    if program == "sed":
        if any(a == "--in-place" or a.startswith("--in-place=") or _SED_IN_PLACE.match(a) for a in args):
            return [(n, False) for n in _sed_files(args)]
        return []
    if program == "dd":
        return [(a[3:], False) for a in args if a.startswith("of=")]
    return []


# `<<[-]WORD`, quoted or not, a leading backslash allowed (`<<\EOF`); a word that starts with a digit is not a
# delimiter (`$((1<<2))` is arithmetic)
_HEREDOC = re.compile(r"(?<!<)<<(-?)\s*(['\"]?)\\?([^\s'\"<>;&|()\\0-9][^\s'\"<>;&|()]*)\2")
# every argument is removed or renamed away (mv: the sources, see MOVES)
DESTRUCTIVE = ("rm", "del", "erase", "unlink", "rmdir", "ren", "rename")
CD_PROGRAMS = ("cd", "pushd", "chdir", "set-location", "sl", "push-location")


def _feeds_shell(line):
    """True when the here-document on this line is read by a shell: the command holding the `<<` is a shell, or a
    shell follows it in the same pipeline (`cat <<EOF | sh`). A shell elsewhere on the line does not count."""
    lex = shlex.shlex(line, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    lex.escape = ""
    try:
        tokens = list(lex)
    except ValueError:
        return True  # a line the scanner cannot split: read the body, which is the cautious way
    commands, current = [], []  # (words, piped into the next command)
    for token in tokens + [";"]:
        if token and all(c in ";&|()" for c in token):
            if current:
                commands.append((current, token == "|"))
            current = []
        else:
            current.append(token)
    for i, (words, _) in enumerate(commands):
        if not any(w.startswith("<<") and all(c in "<>&" for c in w) for w in words):
            continue
        j = i
        while True:
            for prog, _args in _simple_commands(" ".join(commands[j][0])):
                if prog in SHELLS:
                    return True
            if not commands[j][1] or j + 1 >= len(commands):
                break
            j += 1
        return False
    return False


def _strip_heredocs(command):
    """The command line without here-document bodies (`<<[-]'WORD'` up to the line that is only WORD): the body is
    data for the command, such as a note that quotes another command, not a command of this line. A body fed to
    a shell (`bash <<EOF`, `cat <<EOF | sh`) is kept: that shell runs it."""
    out, end, strip_tabs = [], None, False
    for line in command.split("\n"):
        if end is not None:
            if (line.lstrip("\t") if strip_tabs else line).rstrip("\r") == end:
                end = None
            continue
        out.append(line)
        match = _HEREDOC.search(line)
        before = line[:match.start()] if match else ""
        if match and before.count("((") <= before.count("))") and not _feeds_shell(line):
            end, strip_tabs = match.group(3), bool(match.group(1))
    return "\n".join(out)


def written_names(command):
    """(name, destructive) for every file a command line writes by one of the plain forms: the text the command
    gave it, and whether the command removes or moves it. Here-document bodies are skipped."""
    simple, redirects = _flat(command)
    names = [(n, False) for n in redirects]
    for program, args in simple:
        names.extend(_program_targets(program, args))
    return [(n, d) for n, d in names if isinstance(n, str) and n.strip()]


def _cd_targets(command):
    """The literal folders the line changes into, in order (`cd a && cd b`)."""
    found = []
    for program, args in _parse(_strip_heredocs(command))[0]:
        if program in CD_PROGRAMS:
            plain = [a for a in args if not a.startswith("-")]
            if len(plain) == 1 and not any(c in plain[0] for c in "$`*?%") and not plain[0].startswith("~"):
                found.append(plain[0])
    return found


def _names_settings_local(name):
    last = name.replace("\\", "/").rstrip("/").split("/")[-1].strip().rstrip(". ")
    return tp.fold(last) == SETTINGS_LOCAL


def _join(base, name):
    """`name` as an absolute path text read against `base`, or None when it is not a literal the guard resolves."""
    if any(c in name for c in "$`*?%") or name.startswith("~"):
        return None  # a variable, a glob or a home folder: the guard does not resolve it (a named limit)
    text = name.replace("\\", "/")
    if not os.path.isabs(tp.from_git_bash(text)):
        if text.startswith("/"):
            return None  # a POSIX path with no drive (`/tmp/x`) is outside the repository
        text = os.path.join(base, text)
    return text


def _write_rels(name, bases, root):
    """The repo-relative names a written file may be: one per base folder it could be read against (the hook's
    `cwd` and each `cd` target). Outside the repository, or not a literal: nothing."""
    rels = []
    for base in bases:
        text = _join(base, name)
        if text is None:
            continue
        try:
            rel = tp.to_repo_relative(text, root)
        except tp.PathError:
            continue
        if rel is not None and rel not in rels:
            rels.append(rel)
    return rels


def _leading_part(rel, patterns):
    """True when `rel` is a folder on the way to a protected pattern (`skills/trio` for `skills/*/SKILL.md`), so
    removing or moving it takes protected files with it."""
    parts = tp.fold(rel).split("/")
    for pattern in patterns:
        segments = tp.fold(pattern).split("/")
        if len(parts) > len(segments):
            continue
        for part, segment in zip(parts, segments):
            if segment == "**":
                return True
            if not fnmatch.fnmatchcase(part, segment):
                break
        else:
            return True
    return False


def _is_relative(name):
    text = name.replace("\\", "/")
    return not os.path.isabs(tp.from_git_bash(text)) and not text.startswith("/") and not name.startswith("~")


def refuse_shell_writes(command, hook, root, classes):
    """Raise Refuse when a command line writes a settings.local.json (anywhere) or a path of one of `classes`."""
    names = written_names(command)
    for name, _ in names:
        if _names_settings_local(name):
            raise Refuse("a shell command may not write %s: a settings.local.json is a governing file that can "
                         "switch every guard off, so the shell may not write one wherever it is (a file tool's "
                         "write is judged by the path rules alone); it changes only in a /trio window the CEO "
                         "opens (I6)" % name)
    if not classes:
        return
    cwd = hook.get("cwd")
    bases = [cwd if isinstance(cwd, str) and os.path.isabs(cwd) else root]
    for target in _cd_targets(command):
        text = _join(bases[-1], target)
        if text is not None:
            bases.append(text)
    config = None
    for name, destructive in names:
        note = ""
        if _is_relative(name):
            note = (" [the name is relative, so it was read against the session folder %s and against any `cd` in "
                    "the line, because a `cd` may not run first; a full path outside the repository, such as in "
                    "scratch, passes]" % bases[0])
        for rel in _write_rels(name, bases, root):
            config = config or _config(root)
            if rel == ".":
                if destructive:
                    raise Refuse("a shell command may not remove or move %r: it is the repository root, which "
                                 "holds governing and CEO-gated paths (I6)%s" % (name, note))
                continue
            if re.fullmatch(r"\.worktrees/[^/]+", tp.fold(rel)):
                continue  # a worktree folder: removed with rm, though `git worktree remove` is the clean way
            probes = [rel, rel + "/x"]  # the second reads a folder as the place a file would land
            for probe in probes:
                cls = _class_of(probe, config)
                if cls in classes:
                    what = ("a governing path: it changes only in a /trio window the CEO opens (I6)"
                            if cls == "governing" else
                            "a CEO-gated path: it changes only on a branch with the CEO's recorded go (I6)")
                    raise Refuse("a shell command may not write %s (%r): it is %s%s" % (rel, name, what, note))
            if destructive:
                for cls in classes:
                    if _leading_part(rel, config["paths"][cls]):
                        raise Refuse("a shell command may not remove or move %s (%r): it holds %s paths (I6)%s"
                                     % (rel, name, "governing" if cls == "governing" else "CEO-gated", note))


# -- who may start claude (a drift guard) --------------------------------------------------------------------------

CLAUDE_SUFFIXES = (".exe", ".cmd", ".bat", ".ps1")
CLAUDE_PACKAGE = "@anthropic-ai/claude-code"
PACKAGE_RUNNERS = ("npm", "pnpm", "yarn", "bun")
SHELL_COMMAND_FLAGS = ("/c", "/k", "-c", "-lc", "-ic", "-command", "-cmd")
PS_START_VALUE_PARAMS = ("-verb", "-windowstyle", "-credential", "-redirectstandardoutput", "-redirectstandarderror",
                         "-redirectstandardinput", "-inputobject")
CLAUDE_RULE = ("the CEO's ruling on Claude starts: workers and reviewers never start claude; the TL starts it only "
               "as `claude -p ... --max-budget-usd <number>` in a scratch fixture; the CTO and the Architect never "
               "start it. Any word that is claude counts, even in a command that only mentions it: rephrase "
               "such a command so that no word is claude")


def _is_claude_word(word):
    name = os.path.basename(word.replace("\\", "/")).lower()
    for suffix in CLAUDE_SUFFIXES:
        if name.endswith(suffix):
            name = name[:-len(suffix)]
    return name == "claude"


def _flat(command, depth=0):
    """(the simple commands of a line in order as (program, args), the files its redirects write): here-document
    bodies fed to a shell included, and a shell's `-c` / `/c` command read even when it is not one quoted word
    (`cmd /c claude -p`, `cmd /c ren a b`)."""
    simple, redirects = _parse(_strip_heredocs(command) if depth == 0 else command)
    out = []
    for program, args in simple:
        out.append((program, args))
        if program in SHELLS and depth < 3 and not any(" " in a for a in args):
            for i, arg in enumerate(args):
                if arg.lower() in SHELL_COMMAND_FLAGS:
                    inner, inner_redirects = _flat(" ".join(args[i + 1:]), depth + 1)
                    out.extend(inner)
                    redirects = redirects + inner_redirects
                    break
    return out, redirects


def _flat_commands(command, depth=0):
    return _flat(command, depth)[0]


def _start_process_parts(args):
    """(file, its arguments, working folder) of a `Start-Process`; None parts when not given."""
    positional, named, i = [], {}, 0
    while i < len(args):
        arg = args[i]
        if arg.startswith("-") and len(arg) > 1 and not arg[1].isdigit():
            name, colon, inline = arg.partition(":")
            name = name.lower()
            if colon:
                named[name] = inline
            elif name in ("-filepath", "-argumentlist", "-workingdirectory") or name in PS_START_VALUE_PARAMS:
                named[name] = args[i + 1] if i + 1 < len(args) else ""
                i += 1
        else:
            positional.append(arg)
        i += 1
    file = named.get("-filepath") or (positional.pop(0) if positional else None)
    listed = named.get("-argumentlist") or (positional.pop(0) if positional else "")
    words = []
    for chunk in listed.split(","):
        try:
            words.extend(shlex.split(chunk, posix=True))
        except ValueError:
            words.extend(chunk.split())
    return file, words, named.get("-workingdirectory")


PACKAGE_ALWAYS_RUNNERS = ("npx", "pnpx", "bunx")
PACKAGE_RUNNER_SUBCOMMANDS = ("exec", "dlx", "x")  # `npm exec`, `pnpm dlx`, `yarn dlx`, `bun x`


def _base(word):
    name = os.path.basename(word.replace("\\", "/")).lower()
    return name[:-4] if name.endswith(".exe") else name


def _claude_index(words):
    """The index of the word that is claude (or the package that a runner runs), or None. The words before it are
    whatever wraps it (`timeout 600`, `env X=1`, `xargs`, `stdbuf -oL`): the start is read all the same."""
    for i, word in enumerate(words):
        if _is_claude_word(word):
            return i
    for k, word in enumerate(words):
        if word.lower().startswith(CLAUDE_PACKAGE):
            for i in range(k):
                name = _base(words[i])
                if name in PACKAGE_ALWAYS_RUNNERS or (
                        name in PACKAGE_RUNNERS and any(w in PACKAGE_RUNNER_SUBCOMMANDS for w in words[i + 1:k])):
                    return k
    return None


def _claude_starts(command):
    """Every start of claude in a line, in order, as (the arguments after the claude word, the folder moves before
    it, a working folder given to Start-Process). ANY word that is claude counts, not only the program: so a
    wrapper in front cannot hide it, and `which claude` is read as a start too (a price the docs name)."""
    starts, moves = [], []
    for program, args in _flat_commands(command):
        if program in CD_PROGRAMS:
            plain = [a for a in args if not a.startswith("-")]
            moves.append(("cd", plain[0] if len(plain) == 1 else None))
        elif program in ("start-process", "saps"):
            file, words, workdir = _start_process_parts(args)
            if file and _is_claude_word(file):
                starts.append((words, list(moves), workdir))
        else:
            words = [program] + args
            index = _claude_index(words)
            if index is not None:
                starts.append((words[index + 1:], list(moves), None))
    return starts


def _inside(path, folder):
    return path == folder or path.startswith(folder.rstrip(os.sep) + os.sep)


def _real(path):
    return os.path.normcase(os.path.realpath(path))


def is_scratch(path, root):
    """True when `path` is a scratch fixture: a folder that is not the project's parent, not inside it (so not the
    project, nor anything in it, nor a sibling of it), and not above it (a folder that contains the project)."""
    folder = _real(path)
    parent = _real(os.path.dirname(_real(root)))
    return not (_inside(folder, parent) or _inside(parent, folder))


def _move_to(current, target):
    """The folder after a move to `target` (read against `current`), or None when it is not a literal folder."""
    if not isinstance(target, str):
        return None
    if current is None:  # an unknown folder is recovered only by a full path
        if any(c in target for c in "$`*?%") or target.startswith("~") or \
                not os.path.isabs(tp.from_git_bash(target.replace("\\", "/"))):
            return None
        return os.path.normpath(tp.from_git_bash(target.replace("\\", "/")))
    text = _join(current, target)
    return os.path.normpath(tp.from_git_bash(text)) if text is not None else None


def _option_values(args, name):
    """The values of a long option (`--name value` or `--name=value`); an option that takes several (`--add-dir a b`)
    has its following plain arguments counted."""
    values, i = [], 0
    while i < len(args):
        arg = args[i]
        if arg == name:
            i += 1
            while i < len(args) and not args[i].startswith("-"):
                values.append(args[i])
                i += 1
            continue
        if arg.startswith(name + "="):
            values.append(arg[len(name) + 1:])
        i += 1
    return values


def _capped(args):
    """True when the arguments are `-p` / `--print` with a positive, finite `--max-budget-usd <number>`."""
    if not any(a in ("-p", "--print") for a in args):
        return False
    for value in _option_values(args, "--max-budget-usd"):
        try:
            number = float(value)
        except ValueError:
            continue
        if 0 < number < float("inf"):
            return True
    return False


def refuse_claude_starts(command, hook, root, who):
    """Raise Refuse when `command` starts claude where `who` may not. `who` is "subagent", or a role's seat
    (cto, architect, tl)."""
    starts = _claude_starts(command)
    if not starts:
        return
    if who != "tl":
        raise Refuse("a shell command may not start claude: %s" % CLAUDE_RULE)
    cwd = hook.get("cwd")
    for args, moves, workdir in starts:
        if not _capped(args):
            raise Refuse("the TL starts claude only as `-p` with `--max-budget-usd <number>` (a positive number); "
                         "this start is not that form: %s" % CLAUDE_RULE)
        folder = os.path.normpath(cwd) if isinstance(cwd, str) and os.path.isabs(cwd) else None
        for _kind, target in moves:
            folder = _move_to(folder, target)
        if workdir is not None:
            folder = _move_to(folder, workdir)
        if folder is None or not is_scratch(folder, root):
            raise Refuse("the TL starts claude only in a scratch fixture, a folder that is not the project's parent, "
                         "not inside it and not above it; the working folder here (the hook's cwd, then each literal "
                         "cd) is %s: %s" % (folder if folder else "not a literal folder", CLAUDE_RULE))
        for value in _option_values(args, "--add-dir"):
            target = _move_to(folder, value)
            real_root = _real(root)
            if target is None or _inside(_real(target), real_root) or _inside(real_root, _real(target)):
                raise Refuse("the TL's claude may not take --add-dir %s: it is not a literal folder, or it is the "
                             "project, inside it or above it: %s" % (value, CLAUDE_RULE))


def _git(args):
    """(subcommand, its arguments) of a git command line, skipping git's own options (`-C <folder>` included)."""
    i = 0
    while i < len(args):
        if args[i] in GIT_OPTIONS_WITH_ARG:
            i += 2
        elif args[i].startswith("-"):
            i += 1
        else:
            return args[i].lower(), args[i + 1:]
    return None, []


def _runs_merge_tool(program, args):
    """True when the command runs merge.py: as the program, or as the script an interpreter is given.
    `cat tools/merge.py`, `git add tools/merge.py` and a commit message that names it do not run it."""
    if program == "merge.py":
        return True
    if not (program.startswith("python") or program in INTERPRETERS or program[:1] in "$%"):
        return False  # a variable such as "$PY" may hold any interpreter
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("-m", "-c"):
            return False
        if arg in ("-X", "-W", "-Q"):
            i += 2
        elif arg.startswith("-"):
            i += 1
        else:
            return os.path.basename(arg.replace("\\", "/")).lower() == "merge.py"
    return False


PLAIN_BRANCH = re.compile(r"^[A-Za-z0-9._/-]+$")


def _push_allowed(rest, protected):
    """A worker or an unnamed type pushes in one form only: `git push [-u|--set-upstream] origin <branch>`, the
    branch a literal plain name that is not a protected one. Every other form is refused: it is not parsed."""
    if rest[:1] in (["-u"], ["--set-upstream"]):
        rest = rest[1:]
    if len(rest) != 2 or rest[0] != "origin":
        return False
    branch = rest[1]
    folded = tp.fold(branch)
    return (bool(PLAIN_BRANCH.match(branch)) and not branch.startswith(("-", "refs/")) and ".." not in branch
            and folded != "head"
            and folded not in [tp.fold(b) for b in protected])


def _command_flags(command):
    """What a command line does that the guards care about: {"merge": the line runs a merge or the merge tool,
    "pushes": [the arguments after each `git push`], "git": the set of git subcommands used}."""
    merges, pushes, git_subs = False, [], set()
    for program, args in _simple_commands(command):
        if _runs_merge_tool(program, args):
            merges = True
        if program == "git":
            sub, rest = _git(args)
            if sub:
                git_subs.add(sub)
            if sub == "merge":
                merges = True
            if sub == "push":
                pushes.append(rest)
        elif "git" in [os.path.basename(a.replace("\\", "/")).lower().removesuffix(".exe") for a in args]:
            # `xargs git push`, a wrapper the scanner does not strip: a git word, then the subcommand
            at = [os.path.basename(a.replace("\\", "/")).lower().removesuffix(".exe") for a in args].index("git")
            sub, rest = _git(args[at + 1:])
            if sub == "push":
                git_subs.add(sub)
                pushes.append(rest)
        elif program == "gh":
            words = [a for a in args if not a.startswith("-")]
            if any(words[i:i + 2] == ["pr", "merge"] for i in range(len(words))):
                merges = True
    return {"merge": merges, "pushes": pushes, "git": git_subs}


def _command(tool_input):
    command = tool_input.get("command")
    if not isinstance(command, str):
        raise Refuse("the call has no command text; the guard refuses")
    return command


# -- the role guard ------------------------------------------------------------------------------------------

def _tool_kind(tool):
    for kind, names in (("file", FILE_TOOLS), ("agent", AGENT_TOOLS), ("message", MESSAGE_TOOLS),
                        ("command", COMMAND_TOOLS)):
        if tool in names:
            return kind
    return None


def role_decide(role, hook, root):
    """Raise Refuse unless the main window of `role` may make this call."""
    tool_input = hook.get("tool_input")
    kind = _tool_kind(hook.get("tool_name"))
    if kind is None:
        return
    if not isinstance(tool_input, dict):
        raise Refuse("the call has no tool_input; the guard refuses")
    if kind == "command":
        command = _command(tool_input)
        refuse_shell_writes(command, hook, root, SHELL_CLASSES)
        refuse_claude_starts(command, hook, root, seat_of(role) or "unknown")
        flags = _command_flags(command)
        if not (flags["merge"] or flags["pushes"]):
            return  # a plain command: nothing for a role guard to read
    config = _config(root)
    if kind == "file":
        allow = _patterns(config, "write_allowlist", role)
    _check_seat(role, hook.get("session_id"), root)
    if kind == "file":
        rel = _rel(tool_input, root)
        if rel is None:
            return  # outside the repository (memory, scratch): not the repository's allowlist
        cls = _class_of(rel, config)
        if cls == "governing":
            raise Refuse("%s is a governing path: it changes only in a /trio window the CEO opens (I6)" % rel)
        if cls == "ceo_gated":
            raise Refuse("%s is a CEO-gated path: it changes only on a branch with the CEO's recorded go (I6)" % rel)
        if not tp.match_any(rel, allow, exact=True):
            raise Refuse("%s is not on the write allowlist of %s (exact case); code goes through a worker (I1, I2)"
                         % (rel, role))
    elif kind == "agent":
        if seat_of(role) in SPAWN_LIMITED:
            allowed = config.get("readonly_agent_types")
            try:
                tp.check_patterns("readonly_agent_types", allowed)
            except tp.ConfigError as exc:
                raise Refuse(str(exc)) from None
            spawned = tool_input.get("subagent_type")
            if spawned not in allowed:
                raise Refuse("%s starts no builder: sub-agent type %r is not read-only (allowed: %s) (I1)"
                             % (role, spawned, ", ".join(allowed)))


# -- the sub-agent guard ---------------------------------------------------------------------------------------

def _entry(config, agent):
    table = config.get("sub_agents")
    if not isinstance(table, dict):
        raise Refuse("trio.json has no sub_agents section; the guard refuses")
    entry = table.get(agent)
    if entry is not None and not isinstance(entry, dict):
        raise Refuse("trio.json sub_agents.%s is malformed; the guard refuses" % agent)
    return entry


def _name_list(entry, key, agent):
    value = entry.get(key)
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        return value
    raise Refuse("trio.json sub_agents.%s.%s is malformed; the guard refuses" % (agent, key))


def subagent_decide(hook, root):
    """Raise Refuse unless the sub-agent named by the hook's agent_type may make this call."""
    agent = hook.get("agent_type")
    if not isinstance(agent, str) or not agent:
        return
    tool_input = hook.get("tool_input")
    kind = _tool_kind(hook.get("tool_name"))
    if kind not in ("file", "command"):
        return
    if not isinstance(tool_input, dict):
        raise Refuse("the call has no tool_input; the guard refuses")
    config = _config(root)
    entry = _entry(config, agent)
    if entry is None:
        entry = UNNAMED_AGENT  # a type the config does not name gets the most restrictive rules
    if kind == "file":
        rel = _rel(tool_input, root)
        if entry.get("write_only_outside_repo") is True and rel is not None:
            raise Refuse("%s writes only outside the repository, and %s is inside it (I4)" % (agent, rel))
        denied = _name_list(entry, "no_write", agent)
        if rel is not None and denied:
            if _class_of(rel, config) in denied:
                raise Refuse("%s may not write the %s path %s (I3, I6)" % (agent, _class_of(rel, config), rel))
            records = entry.get("no_write_paths", list(RECORD_PATHS))
            try:
                tp.check_patterns("sub_agents.%s.no_write_paths" % agent, records)
            except tp.ConfigError as exc:
                raise Refuse(str(exc)) from None
            if tp.match_any(rel, records, exact=False):
                raise Refuse("%s may not write the record folders (board/reviews, board/decisions): %s"
                             % (agent, rel))
    else:
        command = _command(tool_input)
        classes = [c for c in _name_list(entry, "no_write", agent) if c in SHELL_CLASSES]
        if entry.get("write_only_outside_repo") is True:
            classes = list(SHELL_CLASSES)  # an agent that writes nowhere in the repository: no protected shell write
        refuse_shell_writes(command, hook, root, classes)
        refuse_claude_starts(command, hook, root, "subagent")
        flags = _command_flags(command)
        if entry.get("no_merge") is True and flags["merge"]:
            raise Refuse("%s never merges (I3); the TL merges through the merge tool" % agent)
        branches = _name_list(entry, "no_push_to", agent)
        if branches:
            integration = config.get("integration_branch", "main")
            targets = list(dict.fromkeys(branches + ([integration] if isinstance(integration, str) else [])))
            for rest in flags["pushes"]:
                if not _push_allowed(rest, targets):
                    raise Refuse("%s pushes only as: git push [-u] origin <branch>, a plain branch name that is "
                                 "not %s; %r is not that form (I3)"
                                 % (agent, " or ".join(targets), "git push " + " ".join(rest)))
        if entry.get("no_commit_or_push") is True and flags["git"] & set(REVIEWER_GIT_REFUSED):
            raise Refuse("%s changes nothing it reviews: no %s (I4)"
                         % (agent, ", ".join(sorted(flags["git"] & set(REVIEWER_GIT_REFUSED)))))


# -- entry ---------------------------------------------------------------------------------------------------------

def _deny(reason):
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": "trio guard: " + reason}})


def main(argv, stdin_text, env, out, err):
    """Run one hook call; return the exit code. 0 allows or denies (a deny decision printed); 2 blocks."""
    try:
        if len(argv) < 1 or argv[0] not in ("role", "subagent") or (argv[0] == "role") != (len(argv) == 2):
            raise ValueError("usage: trio_guard.py role <skill> | trio_guard.py subagent")
        hook = json.loads(stdin_text)
        if not isinstance(hook, dict):
            raise ValueError("hook input is not a JSON object")
        if argv[0] == "subagent" and not hook.get("agent_type"):
            return 0  # the main window: not the sub-agent guard's business
        root = env.get("CLAUDE_PROJECT_DIR")
        if not root:
            raise Refuse("CLAUDE_PROJECT_DIR is not set, so the guard cannot find the main checkout")
        try:
            tp.to_repo_relative(root, root)  # the root must be a main checkout (a .git directory)
        except tp.PathError as exc:
            raise Refuse("CLAUDE_PROJECT_DIR %r is not the main checkout (%s)" % (root, exc)) from None
        if argv[0] == "role":
            role_decide(argv[1], hook, root)
        else:
            subagent_decide(hook, root)
    except Refuse as refusal:
        out.write(_deny(str(refusal)) + "\n")
        return 0
    except Exception as exc:  # a crash must block, not pass
        err.write("trio guard failed closed: %s: %s\n" % (type(exc).__name__, exc))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer.read().decode("utf-8", "replace"), os.environ, sys.stdout, sys.stderr))
