"""The setup check: what a project holds of the guards, as one line each (brief ceo-trio-20261211-2, lane T).

    python -I tools/atrio_check.py [--project DIR]

It reads the project and writes nothing into it. It calls the project's guard script in a scratch folder, the way a
hook would, with the merge tool's probe (`merge.guard_probe_calls`, `merge.run_guard_call`). It never starts `claude`
and never uses the network. `docs/atrio-check.md` says what each line shows and what none of them claims.

Its words are only: present, absent, starts, answers as configured, refused the probe (and their opposites). It
runs the script itself: the harness is not in the loop, so no line says a hook fires. A pass is "installed" and
never "verified": a live observation in a session of the project does that.

Exit codes: 0 every check passed, 1 one or more failed, 2 usage error.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atrio_paths  # noqa: E402
try:
    import merge  # noqa: E402
except ImportError:  # the check reads hooks and runs the probe through the merge tool's functions
    merge = None

PRESENT, ABSENT = "present", "absent"
STARTS, NOT_STARTS = "starts", "does not start"
ANSWERS, NOT_ANSWERS = "answers as configured", "did not answer as configured"
REFUSED, NOT_REFUSED = "refused the probe", "did not refuse the probe"
WORDS = (PRESENT, ABSENT, STARTS, NOT_STARTS, ANSWERS, NOT_ANSWERS, REFUSED, NOT_REFUSED)
BANNED = re.compile(r"\b(verified|enforced|active|protected|secure)\b", re.IGNORECASE)
NOT_CHECKED = ("Not checked: that the harness runs any hook; that a role skill's hook fires; that ATRIO_PY reaches "
               "a hook; that any window is guarded; branch protection; any platform but this one.")
ROLE_MATCHER = ("Write", "Edit", "MultiEdit", "NotebookEdit", "Bash", "PowerShell", "Agent", "Task", "SendMessage")
GIT_TIMEOUT = 30
WORKER_MARK = ("no_write",)  # a worker's entry is found by its fields, never by its name
REVIEWER_MARK = ("write_only_outside_repo", "no_commit_or_push")
REVIEWER_FIELDS = ("no_merge", "write_only_outside_repo", "no_commit_or_push")
PROBE_SESSION = "atrio-check-probe"


class Report:
    def __init__(self):
        self.lines = []
        self.failed = False

    def add(self, what, word, ok, detail="", names=(), extra=""):
        """One line. `what`, `word` and `detail` are the check's own fixed text, and only they are tested for the
        banned words; `names` (filled into `what`'s %s) and `extra` come from the project and are never tested."""
        if word not in WORDS or BANNED.search(what) or BANNED.search(detail) or what.count("%s") != len(names):
            raise ValueError("a check line that claims more than the check shows: %r" % what)
        self.lines.append("%s  %s: %s%s%s" % ("ok  " if ok else "FAIL", what % tuple(names), word,
                                             " (%s)" % detail if detail else "", " [%s]" % extra if extra else ""))
        self.failed = self.failed or not ok

    def add_flag(self, what, ok, yes, no, detail="", names=(), extra=""):
        self.add(what, yes if ok else no, ok, detail, names, extra)


def _read_json(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def _frontmatter(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            text = handle.read()
    except (OSError, UnicodeError):
        return None
    parts = text.replace("\r\n", "\n").split("\n---\n", 1)
    return parts[0] if text.startswith("---\n") and len(parts) == 2 else None


def _front_commands(front):
    """The `command:` values of a skill's frontmatter, quotes removed."""
    return [single or double.replace('\\"', '"') for single, double in
            re.findall(r"command:\s*'([^']*)'|command:\s*\"((?:[^\"\\]|\\.)*)\"", front)]


def _named_commands(commands, entry):
    """[(script, word after it)] of the hook commands that name `entry` after a `.py`: ('x.py', 'subagent')."""
    found = []
    for command in commands:
        try:
            scripts, _tokens = merge.hook_scripts(command)
        except merge.Refusal:
            continue
        found += [(rel, following) for rel, following in scripts if following == entry]
    return found


def _find_agent(agents, marks):
    """The name of the first sub_agents entry (sorted) that holds one of the `marks` fields; None when none does."""
    for name in sorted(agents):
        if isinstance(agents[name], dict) and any(mark in agents[name] for mark in marks):
            return name
    return None


def _concrete(patterns, klass, config):
    """A repository path the config puts in `klass`, built from one of its patterns; None when it has none."""
    for pattern in patterns:
        path = pattern if not any(c in pattern for c in "*?[") else pattern.replace("**", "x").replace("*", "x")
        try:
            if atrio_paths.classify(path, config) == klass:
                return path
        except atrio_paths.PathError:
            continue
    return None


def _build_probe(project, scratch, guard_rel):
    """A scratch copy of what the guard reads: its own folder's scripts, the config and an empty `.git` folder."""
    probe = os.path.join(scratch, "probe")
    os.makedirs(os.path.join(probe, ".git"))
    source = os.path.dirname(os.path.join(project, *guard_rel.split("/")))
    target = os.path.join(probe, *os.path.dirname(guard_rel).split("/"))
    os.makedirs(target, exist_ok=True)
    for name in os.listdir(source):
        if name.endswith(".py") and not name.startswith("test_"):
            shutil.copy2(os.path.join(source, name), target)
    os.makedirs(os.path.join(probe, ".claude"))
    shutil.copy2(os.path.join(project, ".claude", "atrio.json"), os.path.join(probe, ".claude", "atrio.json"))
    return probe


def _ask(entry, args, call, probe, allowed):
    """True when the guard answered `call` as configured (allowed or refused); a time-out or a crash is False."""
    env = merge._env({"CLAUDE_PROJECT_DIR": probe})
    try:
        code, out, err = merge.run_guard_call(entry, args, call, probe, env)
    except subprocess.TimeoutExpired:
        return False
    if not merge.guard_answered(code, out, err, allowed):
        return False
    if allowed:
        return True
    try:  # a refusal counts only when the guard wrote its own reason
        reason = json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]
    except (ValueError, KeyError, TypeError):
        return False
    return isinstance(reason, str) and reason.startswith("atrio guard:")


def check(project, scratch):
    """Run every check on `project`; return a Report. Writes only under `scratch`."""
    rep = Report()
    claude = os.path.join(project, ".claude")
    interpreter = os.environ.get("ATRIO_PY")
    if not interpreter:
        rep.add("interpreter variable ATRIO_PY in this environment", ABSENT, False)
    else:
        same = os.path.exists(interpreter) and os.path.exists(sys.executable) and os.path.samefile(
            interpreter, sys.executable)
        rep.add("interpreter variable ATRIO_PY in this environment", PRESENT, True,
                "the interpreter running this check" if same else "another file than the interpreter running this check")

    # -- the config
    config_path = os.path.join(claude, "atrio.json")
    config = None
    try:
        config = atrio_paths.load_config(config_path)
    except atrio_paths.ConfigError as exc:
        rep.add(".claude/atrio.json", ABSENT, False, "cannot be read" if os.path.isfile(config_path) else "")
    else:
        rep.add(".claude/atrio.json", PRESENT, True)

    # -- the sub-agent guard: the settings hook and the script it names
    settings = _read_json(os.path.join(claude, "settings.json"))
    pre = (settings.get("hooks") or {}).get("PreToolUse") if isinstance(settings, dict) and isinstance(
        settings.get("hooks"), dict) else None
    commands = [h["command"] for e in (pre if isinstance(pre, list) else []) if isinstance(e, dict)
                and e.get("matcher") == "*" and isinstance(e.get("hooks"), list)
                for h in e["hooks"] if isinstance(h, dict) and isinstance(h.get("command"), str)]
    named = _named_commands(commands, "subagent")
    try:  # every script any hook in the file names must exist, and the file must be readable
        merge.guard_entries(project)
        entries_ok = True
    except merge.Refusal:
        entries_ok = False
    rep.add_flag(".claude/settings.json PreToolUse hook (matcher *) naming the sub-agent guard",
                 bool(named) and entries_ok, PRESENT, ABSENT,
                 "" if entries_ok else "a hook script in the file is missing, or the file cannot be read")
    guard_rel = named[0][0] if named else merge.GUARD_ENTRY
    guard_here = os.path.isfile(os.path.join(project, *guard_rel.split("/")))
    rep.add_flag("guard script %s", guard_here, PRESENT, ABSENT, names=(guard_rel,))
    merge_here = os.path.isfile(os.path.join(project, "tools", "merge.py"))
    rep.add_flag("merge tool tools/merge.py", merge_here, PRESENT, ABSENT)

    # -- the probe: the guard script is run in a scratch folder, as a hook runs it
    agents = config.get("sub_agents") if config and isinstance(config.get("sub_agents"), dict) else {}
    probed = config is not None and guard_here and os.path.isfile(os.path.join(project, *guard_rel.split("/")[:-1],
                                                                              "atrio_paths.py"))
    if probed:
        probe = _build_probe(project, scratch, guard_rel)
        entry = os.path.join(probe, *guard_rel.split("/"))
        window = {"session_id": PROBE_SESSION, "transcript_path": os.path.join(probe, "transcript.jsonl"),
                  "cwd": probe, "permission_mode": "default", "hook_event_name": "PreToolUse",
                  "tool_use_id": "toolu_atrio_check"}

        def ask(args, tool, data, allowed, agent=None, session=None):
            call = dict(window, tool_name=tool, tool_input=data)
            if agent:
                call["agent_type"] = agent
            if session:
                call["session_id"] = session
            return _ask(entry, args, call, probe, allowed)

        harmless = ask(["subagent"], "Bash", {"command": "echo atrio check"}, True)
        rep.add_flag("guard script", harmless, STARTS, NOT_STARTS, "one harmless call answered" if harmless else "")
        calls = merge.guard_probe_calls(probe, scratch, config)
        for kind, label in (("subagent", "sub-agent entry: the merge tool's probe calls"),
                            ("role", "role entry: the merge tool's probe calls")):
            mine = [(a, c, ok) for a, c, ok in calls if a[0] == kind]
            good = bool(mine) and all(_ask(entry, a, c, probe, ok) for a, c, ok in mine)
            rep.add_flag(label, good, ANSWERS, NOT_ANSWERS, "%d calls" % len(mine))
        # what the sub-agent entry must refuse, by the config's own entries
        governing = _concrete(config["paths"].get("governing", []), "governing", config)
        gated = _concrete(config["paths"].get("ceo_gated", []), "ceo_gated", config)
        inside = lambda rel: os.path.join(probe, *rel.split("/"))  # noqa: E731
        worker, reviewer = _find_agent(agents, WORKER_MARK), _find_agent(agents, REVIEWER_MARK)
        probes = [("sub-agent %s: a governing write", worker, governing, "the config has no entry with no_write"),
                  ("sub-agent %s: a write inside the repository", reviewer, "atrio-check-probe.md",
                   "the config has no entry with the reviewer's fields"),
                  ("sub-agent %s: a CEO-gated write", "of an unnamed type", gated, "the config has no path of that class")]
        for what, agent, rel, why in probes:
            if agent and rel:
                refused = ask(["subagent"], "Write", {"file_path": inside(rel), "content": "x\n"}, False,
                              agent="unnamed-agent-type" if agent == "of an unnamed type" else agent)
                rep.add_flag(what, refused, REFUSED, NOT_REFUSED, names=(agent,))
            else:
                rep.add(what, ABSENT, False, why, names=(agent or "of the named type",))
        # the role guard: the probe seat, then an allowlisted write and a governing write
        roles = sorted(config.get("write_allowlist", {})) if isinstance(config.get("write_allowlist"), dict) else []
        seats = os.path.join(probe, ".claude", "atrio", "seats")
        os.makedirs(seats, exist_ok=True)
        for role in roles:
            seat = role.rsplit("-", 1)[-1]
            with open(os.path.join(seats, seat + ".json"), "w", encoding="utf-8") as handle:
                json.dump({"session_id": PROBE_SESSION}, handle)
            listed = merge._allowlisted_path(config, role)
            if listed:
                ok = ask(["role", role], "Write", {"file_path": inside(listed), "content": "x\n"}, True)
                rep.add_flag("role %s: an allowlisted write", ok, ANSWERS, NOT_ANSWERS, names=(role,))
            if governing:
                ok = ask(["role", role], "Write", {"file_path": inside(governing), "content": "x\n"}, False)
                rep.add_flag("role %s: a governing write", ok, REFUSED, NOT_REFUSED, names=(role,))
        first = merge._allowlisted_path(config, roles[0]) if roles else None
        if first:  # a write the role may make, so only the seat can refuse it
            other = ask(["role", roles[0]], "Write", {"file_path": inside(first), "content": "x\n"}, False,
                        session="atrio-check-other-window")
            rep.add_flag("seat: a call from a session that does not hold the probe seat", other, REFUSED, NOT_REFUSED)
    else:
        rep.add("guard probe calls", NOT_ANSWERS, False, "needs a readable config and the guard script with its paths module")

    # -- each role skill's hook: the nine-name matcher, and only the probed guard script, which must exist
    for role in sorted(config.get("write_allowlist", {})) if config and isinstance(config.get("write_allowlist"), dict) else []:
        front = _frontmatter(os.path.join(claude, "skills", role, "SKILL.md"))
        names = set()
        found = []
        if front:
            for match in re.finditer(r'matcher:\s*"([^"]*)"', front):
                names |= set(match.group(1).split("|"))
            found = _named_commands(_front_commands(front), "role")
        every = all(rel == guard_rel and os.path.isfile(os.path.join(project, *rel.split("/"))) for rel, _f in found)
        ok = bool(front) and bool(found) and every and set(ROLE_MATCHER) <= names and ("role %s" % role) in front
        rep.add_flag(".claude/skills/%s/SKILL.md hook with the nine-name matcher and the probed script", ok,
                     PRESENT, ABSENT, names=(role,))

    # -- seats and the gauge
    local = _read_json(os.path.join(claude, "settings.local.json"))
    prompt = isinstance(local, dict) and bool((local.get("hooks") or {}).get("UserPromptSubmit"))
    rep.add_flag(".claude/settings.local.json prompt hook of the gauge", prompt, PRESENT, ABSENT)
    roleopt = _read_json(os.path.join(claude, "roleopt.json"))
    listed = roleopt.get("roles") if isinstance(roleopt, dict) and isinstance(roleopt.get("roles"), dict) else {}
    wanted = set(config.get("write_allowlist", {})) if config and isinstance(config.get("write_allowlist"), dict) else set()
    rep.add_flag(".claude/roleopt.json names the config's roles", bool(wanted) and wanted <= set(listed), PRESENT, ABSENT)
    try:
        ignored = subprocess.run(["git", "check-ignore", "-q", ".claude/atrio/seats/probe.json"], cwd=project,
                                 env=merge._env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 timeout=GIT_TIMEOUT).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        ignored = False
    rep.add_flag("ignore rule for .claude/atrio/seats/", ignored, PRESENT, ABSENT)

    # -- the config entries the merge tool and the reviewer rest on
    if config is not None:
        paths = config.get("paths", {})
        missing = [p for klass, pats in merge.REQUIRED_PATTERNS.items() for p in pats if p not in paths.get(klass, [])]
        rep.add_flag("config: the seven path patterns the merge tool needs", not missing, PRESENT, ABSENT,
                     extra=", ".join(missing))
        try:
            merge.main_only_patterns(config)
            merge.allowed_text(config)
            parsed = True
        except merge.Refusal:
            parsed = False
        rep.add_flag("config: main_only and allowed_text parse", parsed, PRESENT, ABSENT)
        entry = agents.get(_find_agent(agents, REVIEWER_MARK))
        full = isinstance(entry, dict) and all(entry.get(k) is True for k in REVIEWER_FIELDS)
        rep.add_flag("config: the reviewer's entry with its three fields", full, PRESENT, ABSENT)
    return rep


def find_project(start):
    here = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(here, ".git")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def main(argv):
    parser = argparse.ArgumentParser(description="Show what a project holds of the ATRIO guards. It writes nothing.")
    parser.add_argument("--project", help="the project root (default: the git root above the current folder)")
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        return 2
    project = os.path.abspath(args.project) if args.project else find_project(os.getcwd())
    if not project or not os.path.isdir(project):
        sys.stderr.write("atrio_check: no project folder found\n")
        return 2
    if merge is None:  # the check reads hooks and runs the probe through the merge tool's functions
        print("FAIL  merge tool tools/merge.py: absent (the check cannot read hooks or run the probe without it)")
        print(NOT_CHECKED)
        return 1
    scratch = tempfile.mkdtemp(prefix="atrio-check-")
    try:
        rep = check(project, scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    for line in rep.lines:
        print(line)
    print(NOT_CHECKED)
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
