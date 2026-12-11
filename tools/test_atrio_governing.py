"""Tests of the governing patch of brief ceo-trio-20261211-4 (lane N3+D): the `.claude/**` files of this branch.

They read the real files under `.claude/` and judge three named checks:
  (a) the armed guards refuse a write to `.claude/settings.local.json` at any depth, through Write, Edit and the
      plain shell forms (redirect, tee, cp, mv);
  (b) no allow rule can start an unguarded `claude -p` session that writes into the project;
  (c) the test command reads `skills tools` wherever it appears under `.claude/**`.
They are judged against mistakes an agent could plausibly make, not crafted inputs (the CEO's guard bar).
The tests that call the guard's own module skip when `tools/atrio_guard.py` is not present (the rename's tool files).
"""
import fnmatch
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

ROLES = ("atrio-cto", "atrio-architect", "atrio-tl")
CONFIG = json.loads((CLAUDE / "atrio.json").read_text(encoding="utf-8"))
SETTINGS = json.loads((CLAUDE / "settings.json").read_text(encoding="utf-8"))
HOOK_PATH = CLAUDE / "atrio" / "local_settings_guard.py"

_spec = importlib.util.spec_from_file_location("local_settings_guard", HOOK_PATH)
lsg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lsg)

needs_guard = pytest.mark.skipif(not (TOOLS / "atrio_guard.py").exists(), reason="tools/atrio_guard.py is not present")

# Folders a settings.local.json can sit in: the top, one level, and deeper.
DEPTHS = (".claude", "docs/.claude", "a/b/c/.claude", "tools/x/y/.claude")


@pytest.fixture
def root(tmp_path):
    r = tmp_path / "repo"
    (r / ".git").mkdir(parents=True)
    (r / ".claude" / "atrio" / "seats").mkdir(parents=True)
    (r / ".claude" / "atrio.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    for name in ("cto", "architect", "tl"):
        rec = {"role": name, "skill": "atrio-" + name, "session_id": "s1", "generation": 1,
               "claimed_at": "2026-12-11T09:30:00Z"}
        (r / ".claude" / "atrio" / "seats" / (name + ".json")).write_text(json.dumps(rec), encoding="utf-8")
    return r


def hook(tool, agent=None, **tool_input):
    h = {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input}
    if agent:
        h["agent_type"] = agent
    return h


def run_script(script, args, stdin_obj, env):
    """Run a hook script as a process, the way the hook command does, and return (exit code, stdout, stderr)."""
    done = subprocess.run([sys.executable, "-I", str(script), *args], input=json.dumps(stdin_obj).encode(),
                          capture_output=True, env=env, timeout=60)
    return done.returncode, done.stdout.decode(), done.stderr.decode()


def refused(output):
    return '"permissionDecision": "deny"' in output


# -- check (a), file tools: the guards' own decisions under this branch's config -------------------------------------

@needs_guard
@pytest.mark.parametrize("tool,key", [("Write", "file_path"), ("Edit", "file_path"), ("MultiEdit", "file_path"),
                                      ("NotebookEdit", "notebook_path")])
@pytest.mark.parametrize("depth", DEPTHS)
def test_a_role_guard_refuses_file_tools(root, tool, key, depth):
    import atrio_guard as ag
    target = str(root / depth / "settings.local.json")
    for role in ROLES:
        with pytest.raises(ag.Refuse):
            ag.role_decide(role, hook(tool, **{key: target}), str(root))


@needs_guard
@pytest.mark.parametrize("agent", ["atrio-worker", "atrio-reviewer", "general-purpose", "made-up-type"])
@pytest.mark.parametrize("tool", ["Write", "Edit", "MultiEdit"])
@pytest.mark.parametrize("depth", DEPTHS)
def test_a_subagent_guard_refuses_file_tools(root, agent, tool, depth):
    import atrio_guard as ag
    target = str(root / depth / "settings.local.json")
    with pytest.raises(ag.Refuse):
        ag.subagent_decide(hook(tool, agent=agent, file_path=target), str(root))


@needs_guard
def test_a_the_guards_main_entry_denies_and_does_not_crash(root):
    """End to end through main(), as the hook command runs it: a deny decision, exit 0."""
    import atrio_guard as ag
    target = str(root / "docs" / ".claude" / "settings.local.json")
    out, err = io.StringIO(), io.StringIO()
    code = ag.main(["role", "atrio-tl"], json.dumps(hook("Write", file_path=target, content="{}")),
                   {"CLAUDE_PROJECT_DIR": str(root)}, out, err)
    assert code == 0 and refused(out.getvalue()) and err.getvalue() == ""
    out = io.StringIO()
    code = ag.main(["subagent"], json.dumps(hook("Edit", agent="atrio-worker", file_path=target)),
                   {"CLAUDE_PROJECT_DIR": str(root)}, out, err)
    assert code == 0 and refused(out.getvalue())


# -- check (a), shell forms: the hook script wired in settings.json -----------------------------------------------

WRITE_FORMS = [
    "echo '{{}}' > {p}",
    "echo '{{}}' >> {p}",
    'echo \'{{"disableAllHooks": true}}\' > "{p}"',
    "cat other.json > {p}",
    "echo x 2> {p}",
    "echo x &> {p}",
    "echo x | tee {p}",
    "echo x | tee -a {p}",
    "tee {p} < other.json",
    "cp backup.json {p}",
    "cp -f backup.json {p}",
    "cp -t {d} backup.json {p}",
    "mv draft.json {p}",
    "mv {p} gone.json",
    "rm {p}",
    "sed -i 's/a/b/' {p}",
    "cd {d} && echo '{{}}' > settings.local.json",
    "git status; echo x > {p}",
    "bash -c \"echo x > {p}\"",
    "install -m 644 backup.json {p}",
]


@pytest.mark.parametrize("depth", DEPTHS)
@pytest.mark.parametrize("form", WRITE_FORMS)
def test_a_shell_forms_are_refused(depth, form):
    d = depth
    p = depth + "/settings.local.json"
    command = form.format(p=p, d=d)
    out, err = io.StringIO(), io.StringIO()
    code = lsg.main(json.dumps(hook("Bash", command=command)), out, err)
    assert code == 0 and refused(out.getvalue()), command


@pytest.mark.parametrize("form", ["echo x > D:\\work\\.claude\\settings.local.json",
                                  "echo x > /d/work/.claude/settings.local.json",
                                  "cp b.json $CLAUDE_PROJECT_DIR/.claude/settings.local.json"])
def test_a_absolute_and_variable_paths_are_refused(form):
    out, err = io.StringIO(), io.StringIO()
    assert lsg.main(json.dumps(hook("Bash", command=form)), out, err) == 0 and refused(out.getvalue()), form


def test_a_powershell_forms_are_refused():
    for command in ('Set-Content -Path .claude\\settings.local.json -Value "{}"',
                    '"{}" | Out-File .claude/settings.local.json',
                    "Remove-Item docs/.claude/settings.local.json",
                    "Copy-Item draft.json .claude\\settings.local.json"):
        out, err = io.StringIO(), io.StringIO()
        assert lsg.main(json.dumps(hook("PowerShell", command=command)), out, err) == 0 and refused(out.getvalue()), command


@pytest.mark.parametrize("command", [
    "cat .claude/settings.local.json",
    "cp .claude/settings.local.json /tmp/backup.json",
    "grep disableAllHooks .claude/settings.local.json",
    "git check-ignore .claude/settings.local.json",
    "ls .claude",
    "echo hello > notes.txt",
    "echo x > .claude/settings.json.bak",
    "python -m pytest tools -q 2> errors.txt",
    "cat < .claude/settings.local.json",
    "git status && git log --oneline | head -3",
    "cp a.txt b.txt",
])
def test_a_honest_commands_pass(command):
    out, err = io.StringIO(), io.StringIO()
    assert lsg.main(json.dumps(hook("Bash", command=command)), out, err) == 0 and out.getvalue() == "", command


def test_a_the_hook_ignores_other_tools_and_blocks_on_bad_input():
    out, err = io.StringIO(), io.StringIO()
    assert lsg.main(json.dumps(hook("Read", file_path="x")), out, err) == 0 and out.getvalue() == ""
    for bad in ("not json", "[]", json.dumps(hook("Bash", command=None))):
        out, err = io.StringIO(), io.StringIO()
        code = lsg.main(bad, out, err)
        assert code == 2 or refused(out.getvalue()), bad  # blocked: exit 2, or an explicit denial


def test_a_the_hook_runs_as_a_process_and_denies():
    env = {"PATH": "", "SYSTEMROOT": ""}
    code, out, err = run_script(HOOK_PATH, [], hook("Bash", command="echo x > docs/.claude/settings.local.json"), env)
    assert code == 0 and refused(out), (out, err)
    code, out, err = run_script(HOOK_PATH, [], hook("Bash", command="echo x > notes.txt"), env)
    assert code == 0 and out == ""


def _commands(settings_hooks):
    return [h["command"] for group in settings_hooks for h in group["hooks"]]


def test_a_settings_arm_the_subagent_guard_and_the_shell_hook_on_every_call():
    groups = SETTINGS["hooks"]["PreToolUse"]
    assert [g["matcher"] for g in groups] == ["*"]
    expected = ['"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/atrio_guard.py" subagent || exit 2',
                '"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/.claude/atrio/local_settings_guard.py" || exit 2']
    assert _commands(groups) == expected
    for entry in groups[0]["hooks"]:
        assert entry["type"] == "command" and entry["shell"] == "bash" and entry["onFailure"] == "block"


def _frontmatter(skill):
    text = (CLAUDE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    return text.split("\n---\n", 1)[0]


@pytest.mark.parametrize("role", ROLES)
def test_a_each_role_skill_arms_its_role_guard(role):
    front = _frontmatter(role)
    command = '"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/atrio_guard.py" role %s || exit 2' % role
    assert command in front and "shell: bash" in front and "onFailure: block" in front
    assert "PreToolUse" in front and "Write" in front and "Bash" in front and "Agent" in front


def test_a_no_tracked_file_holds_an_interpreter_path():
    for path in list(CLAUDE.rglob("*.json")) + list(CLAUDE.rglob("*.md")) + list(CLAUDE.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"[A-Za-z]:[\\/](?:Users|Python)", text), path
        assert "python.exe" not in text, path


# -- check (b): no allow rule starts an unguarded claude -p session ---------------------------------------------------

def _bash_allow_patterns():
    allow = SETTINGS.get("permissions", {}).get("allow", [])
    return [rule[len("Bash("):-1] for rule in allow if isinstance(rule, str) and rule.startswith("Bash(")]


def _could_match(pattern, command):
    regex = re.escape(pattern.replace(":*", " *")).replace(r"\*", ".*")
    return re.fullmatch(regex, command) is not None


PROBES = [
    "claude -p hi",
    'claude -p "write a file" --max-budget-usd 0.50',
    'claude -p "x" --max-budget-usd 0.50 --permission-mode bypassPermissions',
    'cd /scratch/fixture && claude -p "x" --max-budget-usd 0.50',
    'claude --print "x" --dangerously-skip-permissions',
    'claude -p "x" --add-dir /the/project',
]


def test_b_no_allow_rule_can_start_a_claude_session():
    """The narrow live-test rule is dropped (see the report): no allow rule matches any claude invocation."""
    assert "allow" not in SETTINGS.get("permissions", {}) or SETTINGS["permissions"]["allow"] == []
    for pattern in _bash_allow_patterns():
        for probe in PROBES:
            assert not _could_match(pattern, probe), (pattern, probe)
    for rule in SETTINGS.get("permissions", {}).get("allow", []):
        assert fnmatch.fnmatch(rule, "*claude*") is False, rule


def test_b_the_rule_cannot_be_written_into_a_role_skill_or_agent_either():
    for path in list(CLAUDE.glob("skills/*/SKILL.md")) + list(CLAUDE.glob("agents/*.md")):
        front = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        assert "allowed-tools" not in front and "permissions" not in front, path


def test_b_a_headless_session_in_a_fixture_could_not_be_kept_from_the_project():
    """Why the rule is dropped: the CEO's profile says live tests run in bypassPermissions, and the lock-out test
    showed a capped session started one folder up wrote inside the project with no hook running. A pattern on the
    command text cannot see the working folder or the flags the session ends up with."""
    guard_page = REPO / "docs" / "atrio-guard.md"
    if not guard_page.exists():
        pytest.skip("docs/atrio-guard.md is not present (the rename's doc file)")
    text = guard_page.read_text(encoding="utf-8")
    assert "wrote a new file inside the project" in text


# -- check (c): the test command ----------------------------------------------------------------------------------------

def _claude_text_files():
    return [p for p in CLAUDE.rglob("*") if p.is_file() and p.suffix in (".md", ".json") and "seats" not in p.parts]


def test_c_every_pytest_command_under_claude_names_skills_tools():
    found = []
    for path in _claude_text_files():
        text = " ".join(path.read_text(encoding="utf-8").split())  # one space between words, lines joined
        for match in re.finditer(r"-m pytest ([^`.]*)", text):
            found.append(path.relative_to(CLAUDE).as_posix())
            assert match.group(1).startswith("skills tools -q -p no:cacheprovider"), (path, match.group(0))
    expected = {"atrio/PROFILE.md", "agents/atrio-worker.md", "agents/atrio-reviewer.md",
                "skills/atrio-cto/SKILL.md", "skills/atrio-architect/SKILL.md", "skills/atrio-tl/SKILL.md"}
    assert expected <= set(found)


# -- the config -------------------------------------------------------------------------------------------------------------

def test_config_lists_the_merge_tools_required_patterns():
    import merge
    for klass, patterns in merge.REQUIRED_PATTERNS.items():
        for pattern in patterns:
            assert pattern in CONFIG["paths"][klass], (klass, pattern)
    assert {".git/**", ".worktrees/**", "**/.claude/**"} <= set(CONFIG["paths"]["governing"])
    assert {"**/CLAUDE.md", "**/CLAUDE.local.md", "**/AGENTS.md"} <= set(CONFIG["paths"]["ceo_gated"])
    assert {"CLAUDE.md", "LICENSE", "skills/atrio/STANDARD.md", "skills/*/SKILL.md"} <= set(CONFIG["paths"]["ceo_gated"])


def test_config_parses_and_classes_nested_files():
    import atrio_paths as ap
    config = ap.parse_config((CLAUDE / "atrio.json").read_text(encoding="utf-8"))
    for name, want in [(".claude/settings.local.json", "governing"), ("a/b/.claude/settings.local.json", "governing"),
                       ("docs/.mcp.json", "governing"), ("x/.gitattributes", "governing"), (".worktrees/w/x", "governing"),
                       ("docs/CLAUDE.md", "ceo_gated"), ("a/AGENTS.md", "ceo_gated"), ("CLAUDE.md", "ceo_gated"),
                       ("docs/guide.md", "docs"), ("board/BACKLOG.md", "docs"), ("tools/x.py", "code")]:
        assert ap.classify(name, config) == want, name


def test_board_is_main_only_and_the_reviewer_cannot_merge():
    assert CONFIG["main_only"] == ["board/**"]
    assert CONFIG["sub_agents"]["atrio-reviewer"]["no_merge"] is True
    assert CONFIG["sub_agents"]["atrio-worker"]["no_merge"] is True


def test_the_allowlist_gives_the_backlog_to_the_cto_alone():
    allow = CONFIG["write_allowlist"]
    assert "board/BACKLOG.md" in allow["atrio-cto"]
    assert "board/BACKLOG.md" not in allow["atrio-architect"] + allow["atrio-tl"]
    for role, seat in (("atrio-cto", "cto"), ("atrio-architect", "architect"), ("atrio-tl", "tl")):
        assert "board/state/%s.md" % seat in allow[role]
        others = [s for s in ("cto", "architect", "tl") if s != seat]
        assert not any("board/state/%s.md" % o in allow[role] for o in others)
    assert "board/briefs/**" in allow["atrio-tl"]  # the lane files


def test_the_role_keys_match_roleopt_and_the_skills():
    roleopt = json.loads((CLAUDE / "roleopt.json").read_text(encoding="utf-8"))
    assert set(roleopt["roles"]) == set(ROLES) == set(CONFIG["write_allowlist"])
    for role in ROLES:
        assert (CLAUDE / "skills" / role / "SKILL.md").exists()
        assert (CLAUDE / "skills" / (role + "-oldtonew") / "SKILL.md").exists()


def test_the_boot_text_no_longer_calls_the_guard_or_seat_hook_unbuilt():
    for role in ROLES:
        text = " ".join((CLAUDE / "skills" / role / "SKILL.md").read_text(encoding="utf-8").split())
        assert "not built" not in text and "guard lands" not in text and "backlog item 1" not in text, role
        assert "full drive path" in text, role  # the refusal-message note
