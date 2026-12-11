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
  - Commands (Bash, PowerShell) are scanned for `git merge`, `git push` and the like. That is a drift guard: it
    reads the command text, and a determined agent gets past it.

Importing: the hook runs this file with `-I`, so the file adds its own folder to sys.path before importing
trio_paths. A test imports it as `import trio_guard` after adding `tools/` to sys.path.
"""
import json
import os
import re
import shlex
import subprocess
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
PUSH_OPTIONS_WITH_ARG = ("--repo", "-o", "--push-option", "--receive-pack", "--exec")
GIT_TIMEOUT_S = 5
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
    lex = shlex.shlex(_split_lines(command), posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    lex.escape = ""  # keep a Windows path's backslashes in a token (an escaped quote is a named limit)
    try:
        tokens = list(lex)
    except ValueError:
        tokens = command.split()
    found, current, target = [], [], False
    for token in tokens + [";"]:
        separator = bool(token) and all(c in ";&|()" for c in token)
        if target and not separator:
            target = False  # the file a redirect names is not an argument
            continue
        target = False
        if separator:
            if current:
                found.append(current)
            current = []
        elif token and all(c in "<>&" for c in token) and ("<" in token or ">" in token):
            if current and current[-1].isdigit():
                current.pop()  # the descriptor of `2>&1`
            target = True  # `2>&1`, `>>`, `&>`, `> out`, `2>/dev/null`: no argument of the command
        else:
            current.append(token)
    simple = []
    for words in found:
        while words and (_ENV_ASSIGNMENT.match(words[0]) or words[0].lower() in WRAPPERS):
            words = words[1:]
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
                    simple.extend(_simple_commands(arg, depth + 1))
    return simple


def _git(args):
    """(subcommand, its arguments, the -C folders in order) of a git command line, skipping git's own options."""
    i, folders = 0, []
    while i < len(args):
        if args[i] in GIT_OPTIONS_WITH_ARG:
            if args[i] == "-C" and i + 1 < len(args):
                folders.append(args[i + 1])
            i += 2
        elif args[i].startswith("-"):
            i += 1
        else:
            return args[i].lower(), args[i + 1:], folders
    return None, [], folders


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


def _current_branch(folder):
    """The branch checked out in `folder`: its name, "" for a detached HEAD, None when it cannot be read."""
    folder = os.fspath(folder) if isinstance(folder, os.PathLike) else folder
    if not isinstance(folder, str) or not os.path.isdir(folder):
        return None
    try:
        done = subprocess.run(["git", "-C", folder, "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True,
                              text=True, timeout=GIT_TIMEOUT_S, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode == 0:
        return done.stdout.strip()
    return "" if done.returncode == 1 and not done.stderr.strip() else None


def _push_arguments(rest):
    """The positional arguments of `git push` (remote first), without its options."""
    out, i = [], 0
    while i < len(rest):
        if rest[i] in PUSH_OPTIONS_WITH_ARG:
            i += 2
        else:
            if not rest[i].startswith("-"):
                out.append(rest[i])
            i += 1
    return out


def _pushes_to(rest, branches, current):
    """True when `git push <rest>` may update one of `branches`, or "unreadable" when it depends on a branch that
    cannot be read. `current()` gives the checked-out branch (see _current_branch); an implicit target (no refspec,
    or any refspec HEAD or @) includes that branch."""
    wanted = [tp.fold(b) for b in branches]
    if "--all" in rest or "--mirror" in rest:
        return True
    refspecs = _push_arguments(rest)[1:]
    for arg in refspecs:
        ref = arg.lstrip("+").split(":")[-1]
        if tp.fold(ref.removeprefix("refs/heads/")) in wanted:
            return True
    if not refspecs or any(arg.lstrip("+") in ("HEAD", "@") for arg in refspecs):
        branch = current()
        return "unreadable" if branch is None else tp.fold(branch) in wanted
    return False


def _command_flags(command):
    """What a command line does that the guards care about: {"merge": the line runs a merge or the merge tool,
    "pushes": [(the arguments after `git push`, the -C folders)], "git": the set of git subcommands used}."""
    merges, pushes, git_subs = False, [], set()
    for program, args in _simple_commands(command):
        if _runs_merge_tool(program, args):
            merges = True
        if program == "git":
            sub, rest, folders = _git(args)
            if sub:
                git_subs.add(sub)
            if sub == "merge":
                merges = True
            if sub == "push":
                pushes.append((rest, folders))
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
        flags = _command_flags(_command(tool_input))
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


def _branch_reader(cwd, folders):
    """A function giving the branch a push would run in: the hook's cwd, moved by each `git -C <folder>`.
    Its `folder` attribute is that folder, for messages."""
    folder = cwd if isinstance(cwd, str) else None
    for step in folders:
        folder = os.path.join(folder, tp.from_git_bash(step)) if folder is not None else None

    def read():
        return _current_branch(folder)
    read.folder = folder
    return read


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
        flags = _command_flags(_command(tool_input))
        if entry.get("no_merge") is True and flags["merge"]:
            raise Refuse("%s never merges (I3); the TL merges through the merge tool" % agent)
        branches = _name_list(entry, "no_push_to", agent)
        if branches:
            integration = config.get("integration_branch", "main")
            targets = list(dict.fromkeys(branches + ([integration] if isinstance(integration, str) else [])))
            for rest, folders in flags["pushes"]:
                reader = _branch_reader(hook.get("cwd"), folders)
                hit = _pushes_to(rest, targets, reader)
                if hit == "unreadable":
                    raise Refuse("%s: cannot read the branch in %s; name it: git push origin issue/<slug>"
                                 % (agent, reader.folder))
                if hit:
                    raise Refuse("%s never pushes to %s (I3)" % (agent, " or ".join(targets)))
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
