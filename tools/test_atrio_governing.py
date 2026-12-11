"""Tests of the governing patch of brief ceo-trio-20261211-4 (lane N3+D), run against the real `.claude/` files.

They are dormant until the patch is applied: every test skips while `.claude/trio.json` has no `main_only` key, the way
the name check waits for `skills/atrio/SKILL.md`. Once the governance window applies the patch, they switch on by
themselves. Three named checks, judged against mistakes an agent could plausibly make (the CEO's guard bar):
  (a) the armed role and sub-agent guards refuse a write to a `settings.local.json` at any depth, through Write, Edit
      and the plain shell forms (redirect, tee, cp, mv);
  (b) no allow rule can start an unguarded `claude -p` session that writes into the project;
  (c) the test command reads `skills tools` wherever it appears under `.claude/**`.
Also: the config lists the merge tool's required patterns, and the seat folder stays git-ignored.
"""
import importlib.util
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
CLAUDE = REPO / ".claude"
sys.path.insert(0, str(TOOLS))

CONFIG_FILE = CLAUDE / "trio.json"
try:
    CONFIG = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
except (OSError, ValueError):
    CONFIG = {}
PATCHED = "main_only" in CONFIG
pytestmark = pytest.mark.skipif(not PATCHED, reason="the governing patch is not applied (no main_only in the config)")

ROLES = ("ceo-trio-cto", "ceo-trio-architect", "ceo-trio-tl")
DEPTHS = (".claude", "docs/.claude", "a/b/c/.claude", "tools/x/y/.claude")


def settings():
    return json.loads((CLAUDE / "settings.json").read_text(encoding="utf-8"))


@pytest.fixture
def tg():
    import trio_guard
    return trio_guard


@pytest.fixture
def root(tmp_path):
    r = tmp_path / "repo"
    (r / ".git").mkdir(parents=True)
    (r / ".claude" / "trio" / "seats").mkdir(parents=True)
    (r / ".claude" / "trio.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    for name in ("cto", "architect", "tl"):
        rec = {"role": name, "skill": "ceo-trio-" + name, "session_id": "s1", "generation": 1,
               "claimed_at": "2026-12-11T09:30:00Z"}
        (r / ".claude" / "trio" / "seats" / (name + ".json")).write_text(json.dumps(rec), encoding="utf-8")
    return r


def hook(root, tool, agent=None, **tool_input):
    h = {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input,
         "cwd": str(root)}
    if agent:
        h["agent_type"] = agent
    return h


# -- check (a): file tools, the guards' own decisions under the repository's real config ------------------------------

@pytest.mark.parametrize("tool,key", [("Write", "file_path"), ("Edit", "file_path"), ("MultiEdit", "file_path"),
                                      ("NotebookEdit", "notebook_path")])
@pytest.mark.parametrize("depth", DEPTHS)
def test_a_role_guard_refuses_file_tools(tg, root, tool, key, depth):
    target = str(root / depth / "settings.local.json")
    for role in ROLES:
        with pytest.raises(tg.Refuse):
            tg.role_decide(role, hook(root, tool, **{key: target}), str(root))


@pytest.mark.parametrize("agent", ["ceo-trio-worker", "ceo-trio-reviewer", "general-purpose", "made-up-type"])
@pytest.mark.parametrize("tool", ["Write", "Edit", "MultiEdit"])
@pytest.mark.parametrize("depth", DEPTHS)
def test_a_subagent_guard_refuses_file_tools(tg, root, agent, tool, depth):
    target = str(root / depth / "settings.local.json")
    with pytest.raises(tg.Refuse):
        tg.subagent_decide(hook(root, tool, agent=agent, file_path=target), str(root))


# -- check (a): the plain shell forms, through the same guards -----------------------------------------------------------

FORMS = [
    "echo '{{}}' > {p}", "echo '{{}}' >> {p}", 'echo x > "{p}"', "cat other.json > {p}", "echo x 2> {p}",
    "echo x &> {p}", "echo x | tee {p}", "echo x | tee -a {p}", "tee {p} < other.json", "cp backup.json {p}",
    "cp -f backup.json {p}", "mv draft.json {p}", "mv {p} gone.json", "rm {p}", "sed -i 's/a/b/' {p}",
    "git status; echo x > {p}", 'bash -c "echo x > {p}"', "install -m 644 backup.json {p}",
]


@pytest.mark.parametrize("depth", DEPTHS)
@pytest.mark.parametrize("form", FORMS)
def test_a_role_guard_refuses_shell_forms(tg, root, depth, form):
    command = form.format(p=depth + "/settings.local.json")
    for role in ROLES:
        with pytest.raises(tg.Refuse):
            tg.role_decide(role, hook(root, "Bash", command=command), str(root))


@pytest.mark.parametrize("depth", DEPTHS)
@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("agent", ["ceo-trio-worker", "ceo-trio-reviewer", "general-purpose"])
def test_a_subagent_guard_refuses_shell_forms(tg, root, agent, depth, form):
    command = form.format(p=depth + "/settings.local.json")
    with pytest.raises(tg.Refuse):
        tg.subagent_decide(hook(root, "Bash", agent=agent, command=command), str(root))


@pytest.mark.parametrize("depth", DEPTHS)
def test_a_a_cd_then_a_bare_name_is_refused(tg, root, depth):
    command = "cd %s && echo '{}' > settings.local.json" % depth
    with pytest.raises(tg.Refuse):
        tg.role_decide("ceo-trio-tl", hook(root, "Bash", command=command), str(root))
    with pytest.raises(tg.Refuse):
        tg.subagent_decide(hook(root, "Bash", agent="ceo-trio-worker", command=command), str(root))


def test_a_powershell_forms_are_refused(tg, root):
    for command in ('Set-Content -Path .claude\\settings.local.json -Value "{}"',
                    '"{}" | Out-File .claude/settings.local.json', "Remove-Item docs/.claude/settings.local.json",
                    "Copy-Item draft.json .claude\\settings.local.json"):
        with pytest.raises(tg.Refuse):
            tg.role_decide("ceo-trio-tl", hook(root, "PowerShell", command=command), str(root))


@pytest.mark.parametrize("command", [
    "cat .claude/settings.local.json", "cp .claude/settings.local.json /tmp/backup.json",
    "grep disableAllHooks .claude/settings.local.json", "git check-ignore .claude/settings.local.json", "ls .claude",
    "echo hello > notes.txt", "cat < .claude/settings.local.json", "git status && git log --oneline | head -3",
])
def test_a_honest_commands_pass(tg, root, command):
    tg.role_decide("ceo-trio-tl", hook(root, "Bash", command=command), str(root))
    tg.subagent_decide(hook(root, "Bash", agent="ceo-trio-worker", command=command), str(root))


def test_a_the_entry_point_denies_and_does_not_crash(tg, root):
    out, err = io.StringIO(), io.StringIO()
    target = "docs/.claude/settings.local.json"
    code = tg.main(["role", "ceo-trio-tl"], json.dumps(hook(root, "Bash", command="echo x > " + target)),
                   {"CLAUDE_PROJECT_DIR": str(root)}, out, err)
    assert code == 0 and '"permissionDecision": "deny"' in out.getvalue() and err.getvalue() == ""
    out = io.StringIO()
    code = tg.main(["subagent"], json.dumps(hook(root, "Write", agent="ceo-trio-worker", file_path=str(root / target))),
                   {"CLAUDE_PROJECT_DIR": str(root)}, out, err)
    assert code == 0 and '"permissionDecision": "deny"' in out.getvalue()


def test_a_settings_arm_the_subagent_guard_on_every_call():
    groups = settings()["hooks"]["PreToolUse"]
    assert [g["matcher"] for g in groups] == ["*"]
    entries = groups[0]["hooks"]
    assert [e["command"] for e in entries] == [
        '"$TRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/trio_guard.py" subagent || exit 2']
    for entry in entries:
        assert entry["type"] == "command" and entry["shell"] == "bash" and entry["onFailure"] == "block"


def _frontmatter(skill):
    text = (CLAUDE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    return text.split("\n---\n", 1)[0]


@pytest.mark.parametrize("role", ROLES)
def test_a_each_role_skill_arms_its_role_guard(role):
    front = _frontmatter(role)
    command = '"$TRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/trio_guard.py" role %s || exit 2' % role
    assert command in front and "shell: bash" in front and "onFailure: block" in front
    assert "PreToolUse" in front and "Write" in front and "Bash" in front and "Agent" in front


def _tracked_claude_files(repo=REPO):
    """The files git tracks under `.claude/`: never an untracked one such as `.claude/settings.local.json`, which
    holds the machine's interpreter path on purpose."""
    done = subprocess.run(["git", "ls-files", "-z", "--", ".claude"], cwd=str(repo), capture_output=True, timeout=60,
                          stdin=subprocess.DEVNULL)
    assert done.returncode == 0, done.stderr
    return [Path(repo) / name for name in done.stdout.decode("utf-8").split("\0") if name]


def _interpreter_path_hits(repo=REPO):
    hits = []
    for path in _tracked_claude_files(repo):
        if path.is_file() and path.suffix in (".json", ".md", ".py"):
            text = path.read_text(encoding="utf-8")
            if re.search(r"[A-Za-z]:[\\/](?:Users|Python)", text) or "python.exe" in text:
                hits.append(path.name)
    return hits


def test_a_no_tracked_claude_file_holds_an_interpreter_path():
    assert _interpreter_path_hits() == []


def test_a_an_untracked_claude_file_may_hold_the_interpreter_path_and_a_tracked_one_may_not(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=str(tmp_path), check=True, timeout=60, stdin=subprocess.DEVNULL)
    (tmp_path / ".claude").mkdir()
    line = '{"env": {"TRIO_PY": "C:/Users/someone/AppData/Local/Python/python.exe"}}'
    (tmp_path / ".claude" / "settings.local.json").write_text(line, encoding="utf-8")
    assert _interpreter_path_hits(tmp_path) == []  # untracked: the machine's own file
    (tmp_path / ".claude" / "settings.json").write_text(line, encoding="utf-8")
    subprocess.run(["git", "add", "--", ".claude/settings.json"], cwd=str(tmp_path), check=True, timeout=60,
                   stdin=subprocess.DEVNULL)
    assert _interpreter_path_hits(tmp_path) == ["settings.json"]  # tracked: refused


# -- check (b): no allow rule starts an unguarded claude -p session ------------------------------------------------------

PROBES = ["claude -p hi", 'claude -p "x" --max-budget-usd 0.50',
          'claude -p "x" --max-budget-usd 0.50 --permission-mode bypassPermissions',
          'cd /scratch/fixture && claude -p "x" --max-budget-usd 0.50',
          'claude --print "x" --dangerously-skip-permissions', 'claude -p "x" --add-dir /the/project']


def _could_match(pattern, command):
    regex = re.escape(pattern.replace(":*", " *")).replace(r"\*", ".*")
    return re.fullmatch(regex, command) is not None


def test_b_no_allow_rule_can_start_a_claude_session():
    """The narrow live-test rule is dropped: a pattern on the command text cannot see the working folder or the
    permission mode the session ends up with, so the CEO's prompt stays on every live run."""
    allow = settings().get("permissions", {}).get("allow", [])
    assert allow == []
    for rule in allow:
        assert not any(_could_match(rule[len("Bash("):-1], probe) for probe in PROBES), rule


def test_b_no_role_skill_or_agent_grants_tools_either():
    for path in [p for p in _tracked_claude_files() if p.match("skills/*/SKILL.md") or p.match("agents/*.md")]:
        front = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        assert "allowed-tools" not in front and "permissions" not in front, path


# -- check (c): the test command -----------------------------------------------------------------------------------------

def test_c_every_pytest_command_under_claude_names_skills_tools():
    found = []
    for path in [p for p in _tracked_claude_files() if p.is_file() and p.suffix in (".md", ".json")]:
        text = " ".join(path.read_text(encoding="utf-8").split())  # lines joined, one space between words
        for match in re.finditer(r"-m pytest ([^`.]*)", text):
            found.append(path.relative_to(CLAUDE).as_posix())
            assert match.group(1).startswith("skills tools -q -p no:cacheprovider"), (path, match.group(0))
    assert {"trio/PROFILE.md", "agents/ceo-trio-worker.md", "agents/ceo-trio-reviewer.md",
            "skills/ceo-trio-cto/SKILL.md", "skills/ceo-trio-architect/SKILL.md",
            "skills/ceo-trio-tl/SKILL.md"} <= set(found)


# -- the config ---------------------------------------------------------------------------------------------------------------

def test_config_lists_the_merge_tools_required_patterns():
    import merge
    for klass, patterns in merge.REQUIRED_PATTERNS.items():
        for pattern in patterns:
            assert pattern in CONFIG["paths"][klass], (klass, pattern)
    assert {".git/**", ".worktrees/**"} <= set(CONFIG["paths"]["governing"])
    assert {"CLAUDE.md", "LICENSE", "skills/trio/STANDARD.md", "skills/*/SKILL.md"} <= set(CONFIG["paths"]["ceo_gated"])


def test_config_classes_nested_files():
    import trio_paths as tp
    config = tp.parse_config(CONFIG_FILE.read_text(encoding="utf-8"))
    for name, want in [(".claude/settings.local.json", "governing"), ("a/b/.claude/settings.local.json", "governing"),
                       ("docs/.mcp.json", "governing"), ("x/.gitattributes", "governing"),
                       (".worktrees/w/x", "governing"), ("docs/CLAUDE.md", "ceo_gated"), ("a/AGENTS.md", "ceo_gated"),
                       ("CLAUDE.md", "ceo_gated"), ("docs/guide.md", "docs"), ("board/BACKLOG.md", "docs"),
                       ("tools/x.py", "code")]:
        assert tp.classify(name, config) == want, name


def test_board_is_main_only_and_neither_sub_agent_can_merge():
    assert CONFIG["main_only"] == ["board/**"]
    assert CONFIG["sub_agents"]["ceo-trio-reviewer"]["no_merge"] is True
    assert CONFIG["sub_agents"]["ceo-trio-worker"]["no_merge"] is True


def test_the_backlog_is_the_ctos_alone_and_each_role_has_its_own_state_file():
    allow = CONFIG["write_allowlist"]
    assert "board/BACKLOG.md" in allow["ceo-trio-cto"]
    assert "board/BACKLOG.md" not in allow["ceo-trio-architect"] + allow["ceo-trio-tl"]
    for role, seat in (("ceo-trio-cto", "cto"), ("ceo-trio-architect", "architect"), ("ceo-trio-tl", "tl")):
        assert "board/state/%s.md" % seat in allow[role]
        assert not any("board/state/%s.md" % o in allow[role] for o in ("cto", "architect", "tl") if o != seat)
    assert "board/briefs/**" in allow["ceo-trio-tl"]  # the lane files


def test_the_role_keys_match_the_gauge_config_and_the_skills():
    roleopt = json.loads((CLAUDE / "roleopt.json").read_text(encoding="utf-8"))
    assert set(roleopt["roles"]) == set(ROLES) == set(CONFIG["write_allowlist"])
    for role in ROLES:
        assert (CLAUDE / "skills" / role / "SKILL.md").exists()
        assert (CLAUDE / "skills" / (role + "-oldtonew") / "SKILL.md").exists()


def test_the_boot_text_no_longer_calls_the_guard_or_seat_hook_unbuilt():
    for role in ROLES:
        text = " ".join((CLAUDE / "skills" / role / "SKILL.md").read_text(encoding="utf-8").split())
        assert "not built" not in text and "guard lands" not in text and "backlog item 1" not in text, role
        assert "full drive path" in text, role  # the guard's refusal wording for a path it cannot place
        assert "names that governing path" in text and '"no seat file" refusal is not a pass' in text, role


def test_reviewers_are_told_to_read_by_archive_or_detached_worktree():
    for name in ("skills/ceo-trio-tl/SKILL.md", "agents/ceo-trio-reviewer.md"):
        text = " ".join((CLAUDE / name).read_text(encoding="utf-8").split())
        assert "git archive" in text and "detached worktree" in text, name
        assert "`git checkout`, `commit` and `merge`" in text, name


def test_governing_wording_is_not_the_old_one_alone():
    for name in ("skills/ceo-trio-cto/SKILL.md", "skills/ceo-trio-tl/SKILL.md", "agents/ceo-trio-reviewer.md"):
        text = " ".join((CLAUDE / name).read_text(encoding="utf-8").split())
        assert ".gitattributes" in text and ".worktrees/**" in text, name


# -- the seat folder stays ignored ------------------------------------------------------------------------------------------

def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, timeout=60)


def _gauge():
    path = REPO / "skills" / "compaction-roleopt" / "roleopt_gauge.py"
    spec = importlib.util.spec_from_file_location("roleopt_gauge_for_governing_tests", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_seat_folder_is_ignored_by_the_root_ignore_file_under_its_current_name(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text((REPO / ".gitignore").read_text(encoding="utf-8"), encoding="utf-8")
    seat = tmp_path / ".claude" / "trio" / "seats"
    seat.mkdir(parents=True)
    (seat / "tl.json").write_text("{}", encoding="utf-8")
    assert _git(tmp_path, "check-ignore", "-q", ".claude/trio/seats/tl.json").returncode == 0
    assert _git(tmp_path, "check-ignore", "-q", ".claude/settings.local.json").returncode == 0


def test_the_seat_folder_keeps_its_own_ignore_file_without_the_root_one(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".claude").mkdir()
    _gauge().claim_seat(str(tmp_path), "ceo-trio-tl", "tl", "s1")
    own = tmp_path / ".claude" / "trio" / "seats" / ".gitignore"
    assert own.read_text(encoding="utf-8") == "*\n"
    assert _git(tmp_path, "check-ignore", "-q", ".claude/trio/seats/tl.json").returncode == 0
    assert _git(tmp_path, "status", "--porcelain", "--untracked-files=all").stdout.decode().strip() == ""


# -- the hook commands, run through bash as the harness runs them -----------------------------------------------------------

def _bash():
    import shutil
    found = shutil.which("bash")
    if found and "system32" not in found.lower().replace("\\", "/"):
        return found
    git = shutil.which("git")
    if git:
        for rel in ("../bin/bash.exe", "../../bin/bash.exe", "../usr/bin/bash.exe"):
            candidate = (Path(git).parent / rel).resolve()
            if candidate.exists():
                return str(candidate)
    return found


def _hook_commands():
    commands = [("settings", e["command"]) for g in settings()["hooks"]["PreToolUse"] for e in g["hooks"]]
    for role in ROLES:
        m = re.search(r"command: '(.*)'", _frontmatter(role))
        commands.append((role, m.group(1)))
    return commands


@pytest.fixture
def project(tmp_path):
    r = tmp_path / "project"
    (r / ".git").mkdir(parents=True)
    (r / "tools").mkdir()
    for name in ("trio_guard.py", "trio_paths.py"):
        (r / "tools" / name).write_text((TOOLS / name).read_text(encoding="utf-8"), encoding="utf-8")
    (r / ".claude" / "trio" / "seats").mkdir(parents=True)
    (r / ".claude" / "trio.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    return r


@pytest.mark.skipif(_bash() is None, reason="no bash on this machine")
@pytest.mark.parametrize("which,command", _hook_commands() if PATCHED else [])
def test_each_hook_command_runs_through_bash_with_the_variable_set_and_fails_closed_without_it(project, which, command):
    call = json.dumps({"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Read",
                       "tool_input": {"file_path": str(project / "x.txt")}, "agent_type": "general-purpose"})
    base = {k: v for k, v in __import__("os").environ.items() if k not in ("TRIO_PY", "CLAUDE_PROJECT_DIR")}
    base["CLAUDE_PROJECT_DIR"] = str(project)
    with_var = subprocess.run([_bash(), "-c", command], input=call.encode(), capture_output=True, timeout=60,
                              env=dict(base, TRIO_PY=sys.executable))
    assert with_var.returncode == 0, (which, with_var.stderr.decode())
    without = subprocess.run([_bash(), "-c", command], input=call.encode(), capture_output=True, timeout=60, env=base)
    assert without.returncode == 2, (which, without.returncode, without.stderr.decode())
    # a governed write is denied, with the path named in the reason, through the same command
    bad = json.dumps({"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Write",
                      "tool_input": {"file_path": str(project / "docs" / ".claude" / "settings.local.json")},
                      "agent_type": "ceo-trio-worker", "cwd": str(project)})
    if "role" not in command:  # the sub-agent guard only; a role guard needs a seat file and its own session
        denied = subprocess.run([_bash(), "-c", command], input=bad.encode(), capture_output=True, timeout=60,
                                env=dict(base, TRIO_PY=sys.executable))
        assert denied.returncode == 0 and b'"permissionDecision": "deny"' in denied.stdout
        assert b"settings.local.json" in denied.stdout


# -- the text allowed in CEO-gated, governing and instruction files (the CEO's ruling on invisible text) --------------------

def _allowed():
    spec = CONFIG["allowed_text"]
    assert set(spec) == {"ranges", "chars", "cr_before_lf"}
    assert spec["cr_before_lf"] is True
    allowed = set()
    for low, high in spec["ranges"]:
        assert re.fullmatch(r"[0-9A-F]{4}", low) and re.fullmatch(r"[0-9A-F]{4}", high)
        allowed.update(range(int(low, 16), int(high, 16) + 1))
    for char in spec["chars"]:
        assert re.fullmatch(r"[0-9A-F]{4}", char)
        allowed.add(int(char, 16))
    return allowed


def test_allowed_text_is_the_rulings_set():
    allowed = _allowed()
    assert CONFIG["allowed_text"]["ranges"] == [["0020", "007E"]]
    assert sorted(CONFIG["allowed_text"]["chars"]) == sorted(["0009", "000A", "00A7", "2026", "2260", "2192"])
    assert 0x7F not in allowed and 0x0D not in allowed and 0x2014 not in allowed and 0xFEFF not in allowed


def _governed_files():
    import fnmatch
    listing = subprocess.run(["git", "ls-files", "-z"], cwd=str(REPO), capture_output=True, timeout=60).stdout
    for name in listing.decode("utf-8").split("\0"):
        parts = name.split("/")
        if not name:
            continue
        if (".claude" in parts or parts[-1] in (".mcp.json", ".worktreeinclude", ".gitattributes", "CLAUDE.md",
                                                "CLAUDE.local.md", "AGENTS.md", "LICENSE")
                or name == "skills/trio/STANDARD.md" or fnmatch.fnmatch(name, "skills/*/SKILL.md")):
            yield name


def test_every_governed_file_holds_only_allowed_text():
    allowed = _allowed()
    checked = 0
    for name in _governed_files():
        path = REPO / name
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
        bad = sorted({"U+%04X" % ord(c) for c in text if ord(c) not in allowed and c != "\n"})
        assert not bad, (name, bad)
        checked += 1
    assert checked >= 15
