"""Tests for tools/atrio_check.py (brief ceo-trio-20261211-2, lane T).

Every test builds a small project in a temporary folder, with the real guard script copied in. None touches this
repository's own checkout or configuration. Each check line is proved both ways: the project that holds the thing,
and the project that does not.
"""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import atrio_check as ck  # noqa: E402
import merge  # noqa: E402

CONFIG = json.loads((TOOLS / "fixtures" / "atrio_config.json").read_text(encoding="utf-8"))
for _klass, _patterns in merge.REQUIRED_PATTERNS.items():
    CONFIG["paths"][_klass] += [p for p in _patterns if p not in CONFIG["paths"][_klass]]
CONFIG["sub_agents"]["atrio-reviewer"]["no_merge"] = True
ROLES = ("atrio-cto", "atrio-architect", "atrio-tl")
HOOK = '"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/atrio_guard.py" %s || exit 2'
MATCHER = "Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell|Agent|Task|SendMessage"


def put(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def skill(role, matcher=MATCHER):
    return ("---\nname: %s\ndescription: x\nhooks:\n  PreToolUse:\n    - matcher: \"%s\"\n      hooks:\n"
            "        - type: command\n          command: '%s'\n          shell: bash\n          onFailure: block\n---\n"
            % (role, matcher, HOOK % ("role " + role)))


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.setenv("ATRIO_PY", sys.executable)
    root = tmp_path / "proj"
    root.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=str(root), check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for name in ("atrio_guard.py", "atrio_paths.py", "merge.py"):
        put(root, "tools/" + name, (TOOLS / name).read_text(encoding="utf-8"))
    put(root, ".claude/atrio.json", json.dumps(CONFIG))
    put(root, ".claude/settings.json", json.dumps({"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [
        {"type": "command", "command": HOOK % "subagent", "shell": "bash", "onFailure": "block"}]}]}}))
    put(root, ".claude/settings.local.json", json.dumps({"hooks": {"UserPromptSubmit": [{"hooks": [
        {"type": "command", "command": "gauge"}]}]}}))
    put(root, ".claude/roleopt.json", json.dumps({"roles": {role: {} for role in ROLES}}))
    for role in ROLES:
        put(root, ".claude/skills/%s/SKILL.md" % role, skill(role))
    put(root, ".gitignore", ".claude/atrio/seats/\n")
    return root


def run(root, capsys):
    code = ck.main(["--project", str(root)])
    return code, capsys.readouterr().out


def line(out, needle):
    found = [l for l in out.splitlines() if needle in l]
    assert len(found) == 1, (needle, out)
    return found[0]


def snapshot(root):
    out = {}
    for base, dirs, files in os.walk(str(root)):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files:
            path = os.path.join(base, name)
            with open(path, "rb") as handle:
                out[os.path.relpath(path, str(root))] = handle.read()
        for name in dirs:
            out[os.path.relpath(os.path.join(base, name), str(root)) + "/"] = b""
    return out


# ------------------------------------------------------------------------------------------------ a whole project

def test_a_project_that_holds_everything_passes_every_line(project, capsys):
    code, out = run(project, capsys)
    assert code == 0, out
    lines = out.splitlines()
    assert lines[-1].startswith("Not checked:")
    assert all(l.startswith("ok  ") for l in lines[:-1]), out
    assert len(lines) > 20


def test_it_writes_nothing_into_the_project_and_leaves_no_scratch(project, capsys, tmp_path, monkeypatch):
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setenv("TMP", str(scratch))
    monkeypatch.setenv("TEMP", str(scratch))
    monkeypatch.setenv("TMPDIR", str(scratch))
    import tempfile
    monkeypatch.setattr(tempfile, "tempdir", None)
    before = snapshot(project)
    run(project, capsys)
    assert snapshot(project) == before
    assert list(scratch.iterdir()) == []


# ------------------------------------------------------------------------------------ each line, present and absent

def test_interpreter_variable_present_and_absent(project, capsys, monkeypatch):
    _code, out = run(project, capsys)
    assert "ATRIO_PY in this environment: present (the interpreter running this check)" in out
    monkeypatch.delenv("ATRIO_PY")
    code, out = run(project, capsys)
    assert code == 1 and line(out, "variable ATRIO_PY").startswith("FAIL") and "ATRIO_PY in this environment: absent" in out
    monkeypatch.setenv("ATRIO_PY", str(project / "tools" / "merge.py"))
    assert "another file than the interpreter" in run(project, capsys)[1]


def test_config_present_and_absent(project, capsys):
    (project / ".claude" / "atrio.json").unlink()
    code, out = run(project, capsys)
    assert code == 1
    assert line(out, ".claude/atrio.json:").startswith("FAIL") and line(out, ".claude/atrio.json:").endswith("absent")
    assert "guard probe calls: did not answer as configured" in out


def test_the_settings_hook_present_and_absent(project, capsys):
    assert line(run(project, capsys)[1], "hook (matcher *) naming the sub-agent guard").endswith("present")
    (project / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
    code, out = run(project, capsys)
    assert code == 1 and line(out, "hook (matcher *) naming the sub-agent guard").startswith("FAIL")
    (project / ".claude" / "settings.json").write_text("not json", encoding="utf-8")
    assert line(run(project, capsys)[1], "hook (matcher *) naming the sub-agent guard").startswith("FAIL")


def test_the_guard_script_present_and_absent(project, capsys):
    assert line(run(project, capsys)[1], "guard script tools/atrio_guard.py").endswith("present")
    (project / "tools" / "atrio_guard.py").unlink()
    code, out = run(project, capsys)
    assert code == 1 and line(out, "guard script tools/atrio_guard.py").startswith("FAIL")
    assert "guard probe calls: did not answer as configured" in out


def test_the_merge_tool_present_and_absent(project, capsys):
    assert line(run(project, capsys)[1], "merge tool tools/merge.py").startswith("ok")
    (project / "tools" / "merge.py").unlink()
    assert line(run(project, capsys)[1], "merge tool tools/merge.py").startswith("FAIL")


def test_a_guard_that_starts_and_one_that_does_not(project, capsys):
    assert line(run(project, capsys)[1], "guard script: ").endswith("starts (one harmless call answered)")
    (project / "tools" / "atrio_guard.py").write_text("import sys\nsys.exit(2)\n", encoding="utf-8")
    code, out = run(project, capsys)
    assert code == 1
    assert line(out, "guard script: ").startswith("FAIL") and "does not start" in line(out, "guard script: ")


def test_a_guard_that_hangs_does_not_start(project, capsys, monkeypatch):
    (project / "tools" / "atrio_guard.py").write_text("import time\ntime.sleep(60)\n", encoding="utf-8")
    monkeypatch.setattr(merge, "GUARD_TIMEOUT", 2)
    code, out = run(project, capsys)
    assert code == 1 and "does not start" in line(out, "guard script: ")


def test_refusals_show_when_the_guard_refuses_and_fail_when_it_allows_everything(project, capsys):
    _code, out = run(project, capsys)
    for needle in ("atrio-worker: a governing write", "atrio-reviewer: a write inside", "unnamed type: a CEO-gated write",
                   "role atrio-tl: a governing write", "seat: a call from a session"):
        assert line(out, needle).endswith("refused the probe"), needle
    (project / "tools" / "atrio_guard.py").write_text("import sys\nsys.stdin.read()\n", encoding="utf-8")  # allows all
    code, out = run(project, capsys)
    assert code == 1
    for needle in ("atrio-worker: a governing write", "atrio-reviewer: a write inside", "unnamed type: a CEO-gated write",
                   "role atrio-tl: a governing write", "seat: a call from a session"):
        assert line(out, needle).startswith("FAIL") and line(out, needle).endswith("did not refuse the probe"), needle
    assert line(out, "guard script: ").startswith("ok")  # it starts; it just refuses nothing


def test_a_guard_that_refuses_everything_fails_the_allowed_lines(project, capsys):
    deny = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": "x"}}
    (project / "tools" / "atrio_guard.py").write_text("import sys,json\nsys.stdin.read()\nprint(%r)\n" % json.dumps(deny),
                                                      encoding="utf-8")
    code, out = run(project, capsys)
    assert code == 1
    assert line(out, "guard script: ").startswith("FAIL")
    assert line(out, "role atrio-tl: an allowlisted write").endswith("did not answer as configured")
    assert line(out, "sub-agent entry: the merge tool").endswith("did not answer as configured (9 calls)")


def test_a_config_without_the_reviewer_or_worker_entry_fails_those_lines(project, capsys):
    config = json.loads(json.dumps(CONFIG))
    del config["sub_agents"]["atrio-worker"]
    del config["sub_agents"]["atrio-reviewer"]
    put(project, ".claude/atrio.json", json.dumps(config))
    code, out = run(project, capsys)
    assert code == 1
    assert line(out, "sub-agent of the named type: a governing write").startswith("FAIL")
    assert line(out, "sub-agent of the named type: a write inside").startswith("FAIL")
    assert line(out, "the reviewer's entry with its three fields").endswith("absent")


def test_the_reviewer_entry_needs_all_three_fields(project, capsys):
    assert line(run(project, capsys)[1], "the reviewer's entry").endswith("present")
    config = json.loads(json.dumps(CONFIG))
    del config["sub_agents"]["atrio-reviewer"]["no_merge"]
    put(project, ".claude/atrio.json", json.dumps(config))
    assert line(run(project, capsys)[1], "the reviewer's entry").startswith("FAIL")


def test_a_role_skill_hook_present_and_absent(project, capsys):
    assert line(run(project, capsys)[1], "skills/atrio-tl/SKILL.md").endswith("present")
    put(project, ".claude/skills/atrio-tl/SKILL.md", "---\nname: atrio-tl\ndescription: x\n---\nbody\n")
    code, out = run(project, capsys)
    assert code == 1 and line(out, "skills/atrio-tl/SKILL.md").startswith("FAIL")
    assert line(out, "skills/atrio-cto/SKILL.md").startswith("ok")


def test_a_role_skill_hook_with_a_short_matcher_or_another_role_fails(project, capsys):
    put(project, ".claude/skills/atrio-tl/SKILL.md", skill("atrio-tl", "Write|Edit"))
    assert line(run(project, capsys)[1], "skills/atrio-tl/SKILL.md").startswith("FAIL")
    put(project, ".claude/skills/atrio-tl/SKILL.md", skill("atrio-cto"))
    assert line(run(project, capsys)[1], "skills/atrio-tl/SKILL.md").startswith("FAIL")


def test_the_gauge_hook_roleopt_and_ignore_rule_present_and_absent(project, capsys):
    _code, out = run(project, capsys)
    for needle in ("prompt hook of the gauge", "roleopt.json names", "ignore rule for"):
        assert line(out, needle).endswith("present"), needle
    (project / ".claude" / "settings.local.json").unlink()
    put(project, ".claude/roleopt.json", json.dumps({"roles": {"atrio-cto": {}}}))
    (project / ".gitignore").write_text("", encoding="utf-8")
    code, out = run(project, capsys)
    assert code == 1
    for needle in ("prompt hook of the gauge", "roleopt.json names", "ignore rule for"):
        assert line(out, needle).startswith("FAIL") and line(out, needle).endswith("absent"), needle


def test_the_config_patterns_and_texts_present_and_absent(project, capsys):
    assert line(run(project, capsys)[1], "seven path patterns").endswith("present")
    config = json.loads(json.dumps(CONFIG))
    config["paths"]["governing"].remove("**/.mcp.json")
    config["allowed_text"] = {"ranges": "no"}
    put(project, ".claude/atrio.json", json.dumps(config))
    code, out = run(project, capsys)
    assert code == 1
    assert line(out, "seven path patterns").startswith("FAIL") and "**/.mcp.json" in line(out, "seven path patterns")
    assert line(out, "main_only and allowed_text").startswith("FAIL")


# ----------------------------------------------------------------------------------------------- what it never does

def test_the_exit_code_follows_the_lines_and_a_missing_project_is_a_usage_error(project, capsys, tmp_path):
    assert run(project, capsys)[0] == 0
    (project / ".claude" / "roleopt.json").unlink()
    assert run(project, capsys)[0] == 1
    assert ck.main(["--project", str(tmp_path / "nowhere")]) == 2


def test_no_banned_word_can_be_printed(project, capsys, monkeypatch):
    banned = ck.BANNED
    # every string the module holds, but its docstrings and the pattern itself
    tree = ast.parse((TOOLS / "atrio_check.py").read_text(encoding="utf-8"))
    docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
               and id(n) not in docs and n.value != banned.pattern]
    assert len(strings) > 30
    for text in strings:
        assert not banned.search(text), text
    # the lines it prints, for a whole project and for a broken one
    outputs = [run(project, capsys)[1]]
    for rel in (".claude/roleopt.json", ".claude/settings.json", "tools/atrio_guard.py", ".claude/atrio.json"):
        (project / rel).unlink()
        outputs.append(run(project, capsys)[1])
    for out in outputs:
        assert not banned.search(out), out
    # and the Report refuses a line that would carry one
    with pytest.raises(ValueError):
        ck.Report().add("the hook is active", ck.PRESENT, True)


def test_the_words_are_the_fixed_vocabulary():
    assert set(ck.WORDS) == {"present", "absent", "starts", "does not start", "answers as configured",
                             "did not answer as configured", "refused the probe", "did not refuse the probe"}
    with pytest.raises(ValueError):
        ck.Report().add("x", "verified", True)


def test_it_never_starts_claude_and_never_uses_the_network():
    source = (TOOLS / "atrio_check.py").read_text(encoding="utf-8")
    assert not re.search(r"urllib|socket|http\.client|requests|ftplib|smtplib", source)
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") in ("run", "Popen", "call", "check_output"):
            first = node.args[0] if node.args else None
            if isinstance(first, ast.List) and first.elts and isinstance(first.elts[0], ast.Constant):
                assert first.elts[0].value == "git"  # the only program it names; the guard goes through merge.run_guard_call


# ------------------------------------------------------------------------ the second round: review of 7b3b7da

def rename_guard(project, new_rel):
    """Move the guard script to `new_rel` and point every hook at it."""
    old = project / "tools" / "atrio_guard.py"
    put(project, new_rel, old.read_text(encoding="utf-8"))
    old.unlink()
    for path in [project / ".claude" / "settings.json"] + list((project / ".claude" / "skills").glob("*/SKILL.md")):
        path.write_text(path.read_text(encoding="utf-8").replace("tools/atrio_guard.py", new_rel), encoding="utf-8")


def test_a_role_skill_hook_naming_a_missing_or_another_script_fails(project, capsys):
    text = (project / ".claude" / "skills" / "atrio-tl" / "SKILL.md").read_text(encoding="utf-8")
    put(project, ".claude/skills/atrio-tl/SKILL.md", text.replace("tools/atrio_guard.py", "tools/gone.py"))
    code, out = run(project, capsys)
    assert code == 1 and line(out, "skills/atrio-tl/SKILL.md").startswith("FAIL")
    assert line(out, "skills/atrio-cto/SKILL.md").startswith("ok")
    put(project, "tools/other.py", "print(1)\n")  # a script that exists but is not the probed guard
    put(project, ".claude/skills/atrio-tl/SKILL.md", text.replace("tools/atrio_guard.py", "tools/other.py"))
    assert line(run(project, capsys)[1], "skills/atrio-tl/SKILL.md").startswith("FAIL")


def settings_with(project, hooks):
    put(project, ".claude/settings.json", json.dumps({"hooks": hooks}))


def entry(matcher="*", command=HOOK % "subagent"):
    return {"matcher": matcher, "hooks": [{"type": "command", "command": command, "shell": "bash",
                                           "onFailure": "block"}]}


def test_the_settings_hook_must_be_pretooluse_with_a_matcher_that_fires(project, capsys):
    settings_with(project, {"PostToolUse": [entry()]})
    code, out = run(project, capsys)
    assert code == 1 and line(out, "hook (matcher *) naming the sub-agent guard").startswith("FAIL")
    settings_with(project, {"PreToolUse": [entry(matcher="Nothing")]})
    assert line(run(project, capsys)[1], "hook (matcher *) naming the sub-agent guard").startswith("FAIL")
    settings_with(project, {"PreToolUse": [entry()]})
    assert line(run(project, capsys)[1], "hook (matcher *) naming the sub-agent guard").startswith("ok")


def test_a_second_settings_hook_naming_a_missing_script_fails_the_line(project, capsys):
    settings_with(project, {"PreToolUse": [entry(), entry(command='"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/gone.py" x')]})
    code, out = run(project, capsys)
    assert code == 1
    assert line(out, "hook (matcher *) naming the sub-agent guard").startswith("FAIL")


def test_project_names_are_never_tested_for_banned_words(project, capsys):
    rename_guard(project, "tools/secure.py")
    code, out = run(project, capsys)
    assert code == 0, out
    assert "guard script tools/secure.py: present" in out
    # a role whose key holds a banned word
    config = json.loads(json.dumps(CONFIG))
    config["write_allowlist"]["active-tl"] = config["write_allowlist"].pop("atrio-tl")
    put(project, ".claude/atrio.json", json.dumps(config))
    put(project, ".claude/skills/active-tl/SKILL.md", skill("active-tl").replace("tools/atrio_guard.py", "tools/secure.py"))
    put(project, ".claude/roleopt.json", json.dumps({"roles": {"atrio-cto": {}, "atrio-architect": {}, "active-tl": {}}}))
    code, out = run(project, capsys)
    assert "role active-tl: a governing write: refused the probe" in out, out
    assert "Traceback" not in out


def test_the_worker_and_reviewer_are_found_by_their_fields_not_their_names(project, capsys):
    config = json.loads(json.dumps(CONFIG))
    config["sub_agents"] = {"acme-worker": config["sub_agents"]["atrio-worker"],
                            "acme-reviewer": config["sub_agents"]["atrio-reviewer"]}
    put(project, ".claude/atrio.json", json.dumps(config))
    code, out = run(project, capsys)
    assert code == 0, out
    assert "sub-agent acme-worker: a governing write: refused the probe" in out
    assert "sub-agent acme-reviewer: a write inside the repository: refused the probe" in out


def test_a_refusal_counts_only_when_the_reason_is_the_guards_own(project, capsys):
    deny = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": "some other tool refused"}}
    real = (project / "tools" / "atrio_guard.py").read_text(encoding="utf-8")
    # the real guard, with its reason prefix changed: every refusal now has a reason that is not its own
    (project / "tools" / "atrio_guard.py").write_text(real.replace('"atrio guard: "', '"other tool: "'), encoding="utf-8")
    assert '"other tool: "' in (project / "tools" / "atrio_guard.py").read_text(encoding="utf-8")
    code, out = run(project, capsys)
    assert code == 1
    for needle in ("a governing write", "a write inside the repository", "a CEO-gated write", "seat: a call"):
        assert any(l.startswith("FAIL") and needle in l and l.endswith("did not refuse the probe")
                   for l in out.splitlines()), needle
    assert deny  # the shape the guard prints, for the reader of this test


def test_without_the_merge_tool_the_check_prints_a_line_and_exits_1(tmp_path):
    lone = tmp_path / "lone"
    lone.mkdir()
    for name in ("atrio_check.py", "atrio_paths.py"):
        (lone / name).write_text((TOOLS / name).read_text(encoding="utf-8"), encoding="utf-8")
    proc = subprocess.run([sys.executable, "-I", str(lone / "atrio_check.py"), "--project", str(tmp_path)],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    out = proc.stdout.decode("utf-8")
    assert proc.returncode == 1 and "FAIL  merge tool tools/merge.py: absent" in out and "Traceback" not in proc.stderr.decode()
    assert out.rstrip().splitlines()[-1].startswith("Not checked:")


def test_a_git_check_that_times_out_is_an_absent_ignore_rule(project, capsys, monkeypatch):
    real = subprocess.run

    def slow(args, *a, **kw):
        if args[:2] == ["git", "check-ignore"]:
            raise subprocess.TimeoutExpired(args, 1)
        return real(args, *a, **kw)

    monkeypatch.setattr(ck.subprocess, "run", slow)
    code, out = run(project, capsys)
    assert code == 1 and line(out, "ignore rule for").endswith("absent")


def test_the_merge_tools_probe_is_the_one_the_check_uses():
    assert ck.merge.run_guard_call is merge.run_guard_call and ck.merge.guard_probe_calls is merge.guard_probe_calls
    source = (TOOLS / "atrio_check.py").read_text(encoding="utf-8")
    assert "sys.executable, \"-I\"" not in source and "subprocess.run([sys.executable" not in source
