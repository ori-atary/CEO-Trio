"""Tests for tools/trio_guard.py (brief ceo-trio-20261211-1, lane A2)."""
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import trio_guard as tg  # noqa: E402

CONFIG = {
    "integration_branch": "main",
    "paths": {
        "code": ["skills/**/*.py", "install.ps1", "tools/**"],
        "docs": ["README.md", "NOTICE", "docs/**", "board/**"],
        "ceo_gated": ["skills/trio/STANDARD.md", "skills/*/SKILL.md", "CLAUDE.md", "LICENSE"],
        "governing": [".claude/**"],
    },
    "write_allowlist": {
        "ceo-trio-cto": ["board/BACKLOG.md", "board/briefs/**", "board/decisions/**", "board/state/cto.md", "docs/**"],
        "ceo-trio-architect": ["board/BACKLOG.md", "board/state/architect.md", "docs/**"],
        "ceo-trio-tl": ["board/BACKLOG.md", "board/briefs/**", "board/reviews/**", "board/state/tl.md", "docs/**"],
    },
    "readonly_agent_types": ["Explore", "Plan", "claude-code-guide", "web-fetch"],
    "sub_agents": {
        "ceo-trio-worker": {"no_merge": True, "no_push_to": ["main"], "no_write": "governing"},
        "ceo-trio-reviewer": {"write_only_outside_repo": True, "no_commit_or_push": True},
    },
}
W, R = "ceo-trio-worker", "ceo-trio-reviewer"


@pytest.fixture
def root(tmp_path):
    r = tmp_path / "repo"
    (r / ".git").mkdir(parents=True)
    (r / ".claude" / "trio" / "seats").mkdir(parents=True)
    (r / ".claude" / "trio.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    (tmp_path / "outside").mkdir()
    return r


def seat(root, name, session="s1"):
    rec = {"role": name, "skill": "ceo-trio-" + name, "session_id": session, "generation": 1,
           "claimed_at": "2026-12-11T09:30:00Z"}
    (root / ".claude" / "trio" / "seats" / (name + ".json")).write_text(json.dumps(rec), encoding="utf-8")


def put_config(root, cfg):
    (root / ".claude" / "trio.json").write_text(json.dumps(cfg), encoding="utf-8")


def call(tool, session="s1", agent=None, cwd=None, **tool_input):
    hook = {"session_id": session, "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input}
    if cwd is not None:
        hook["cwd"] = str(cwd)
    if agent:
        hook["agent_type"] = agent
        hook["agent_id"] = "a1"
    return hook


def refused(fn, *args):
    with pytest.raises(tg.Refuse) as info:
        fn(*args)
    return str(info.value)


def p(root, tail):
    return str(root) + os.sep + tail.replace("/", os.sep)


# -- role guard: writes ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("role,seatname,tail", [
    ("ceo-trio-cto", "cto", "board/BACKLOG.md"), ("ceo-trio-cto", "cto", "board/briefs/x/y.md"),
    ("ceo-trio-cto", "cto", "docs/a.md"), ("ceo-trio-architect", "architect", "board/state/architect.md"),
    ("ceo-trio-tl", "tl", "board/reviews/r.md"), ("ceo-trio-tl", "tl", "board/state/tl.md"),
])
def test_role_allowed_writes(root, role, seatname, tail):
    seat(root, seatname)
    for tool in ("Write", "Edit", "MultiEdit"):
        tg.role_decide(role, call(tool, file_path=p(root, tail)), str(root))


@pytest.mark.parametrize("role,seatname,tail,why", [
    ("ceo-trio-cto", "cto", "tools/trio_guard.py", "allowlist"),
    ("ceo-trio-cto", "cto", "skills/x/y.py", "allowlist"),
    ("ceo-trio-cto", "cto", "board/state/tl.md", "allowlist"),          # another role's state file
    ("ceo-trio-cto", "cto", "board/reviews/r.md", "allowlist"),
    ("ceo-trio-architect", "architect", "board/decisions/d.md", "allowlist"),
    ("ceo-trio-architect", "architect", "board/state/cto.md", "allowlist"),
    ("ceo-trio-tl", "tl", "tools/x.py", "allowlist"),
    ("ceo-trio-tl", "tl", "board/decisions/d.md", "allowlist"),
    ("ceo-trio-tl", "tl", "board/state/cto.md", "allowlist"),
    ("ceo-trio-tl", "tl", "README.md", "allowlist"),
    ("ceo-trio-cto", "cto", "Board/BACKLOG.md", "allowlist"),           # exact case grants
    ("ceo-trio-cto", "cto", "DOCS/a.md", "allowlist"),
    ("ceo-trio-cto", "cto", ".claude/trio.json", "governing"),
    ("ceo-trio-cto", "cto", ".CLAUDE/settings.json", "governing"),
    ("ceo-trio-tl", "tl", ".claude/skills/ceo-trio-tl/SKILL.md", "governing"),
    ("ceo-trio-tl", "tl", "skills/trio/STANDARD.md", "CEO-gated"),
    ("ceo-trio-cto", "cto", "CLAUDE.md", "CEO-gated"),
    ("ceo-trio-cto", "cto", "docs/.git/config", "governing"),
    ("ceo-trio-cto", "cto", "docs/x~y.md", "governing"),
])
def test_role_refused_writes(root, role, seatname, tail, why):
    seat(root, seatname)
    assert why in refused(tg.role_decide, role, call("Write", file_path=p(root, tail)), str(root))


def test_role_worktree_paths_are_judged_by_their_name_inside(root):
    seat(root, "tl")
    tg.role_decide("ceo-trio-tl", call("Write", file_path=p(root, ".worktrees/x/docs/a.md")), str(root))
    assert "governing" in refused(tg.role_decide, "ceo-trio-tl",
                                  call("Write", file_path=p(root, ".worktrees/x/.claude/trio.json")), str(root))
    assert "allowlist" in refused(tg.role_decide, "ceo-trio-tl",
                                  call("Write", file_path=p(root, ".worktrees/x/tools/a.py")), str(root))


def test_role_outside_repo_write_passes(root, tmp_path):
    seat(root, "cto")
    tg.role_decide("ceo-trio-cto", call("Write", file_path=str(tmp_path / "outside" / "m.md")), str(root))


@pytest.mark.parametrize("path", ["docs/a.md", "~/x", "", None, 5, "..\\docs\\a.md"])
def test_role_bad_paths_refused(root, path):
    seat(root, "cto")
    assert "full drive path" in refused(tg.role_decide, "ceo-trio-cto", call("Write", file_path=path), str(root))


def test_role_refuses_missing_or_double_path(root):
    seat(root, "cto")
    assert "path" in refused(tg.role_decide, "ceo-trio-cto", call("Write"), str(root))
    both = call("Write", file_path=p(root, "docs/a.md"), notebook_path=p(root, "docs/b.md"))
    assert "path" in refused(tg.role_decide, "ceo-trio-cto", both, str(root))


def test_notebook_edit_uses_notebook_path(root):
    seat(root, "cto")
    tg.role_decide("ceo-trio-cto", call("NotebookEdit", notebook_path=p(root, "docs/n.ipynb")), str(root))
    refused(tg.role_decide, "ceo-trio-cto", call("NotebookEdit", notebook_path=p(root, "tools/n.ipynb")), str(root))


def test_unknown_role_and_unguarded_tools(root):
    seat(root, "cto")
    refused(tg.role_decide, "ceo-trio-other", call("Write", file_path=p(root, "docs/a")), str(root))
    tg.role_decide("ceo-trio-cto", call("Read", file_path=p(root, "tools/x.py")), str(root))
    tg.role_decide("ceo-trio-cto", call("Grep", pattern="x"), str(root))


# -- role guard: agents ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("seatname,role", [("cto", "ceo-trio-cto"), ("architect", "ceo-trio-architect")])
def test_cto_and_architect_spawn_only_readonly_types(root, seatname, role):
    seat(root, seatname)
    for ok in ("Explore", "Plan", "claude-code-guide", "web-fetch"):
        tg.role_decide(role, call("Agent", subagent_type=ok, prompt="x"), str(root))
    for bad in ("ceo-trio-worker", "general-purpose", "fork", "explore", "", None):
        assert "read-only" in refused(tg.role_decide, role, call("Agent", subagent_type=bad), str(root))
    assert "read-only" in refused(tg.role_decide, role, call("Agent", prompt="no type"), str(root))
    assert "read-only" in refused(tg.role_decide, role, call("Task", subagent_type="general-purpose"), str(root))


def test_tl_may_spawn_workers_and_reviewers(root):
    seat(root, "tl")
    for t in ("ceo-trio-worker", "ceo-trio-reviewer", "general-purpose"):
        tg.role_decide("ceo-trio-tl", call("Agent", subagent_type=t), str(root))


@pytest.mark.parametrize("bad", [None, "Explore", [1], ["a/../b"]])
def test_agent_refused_when_readonly_list_missing_or_bad(root, bad):
    seat(root, "cto")
    cfg = {k: v for k, v in CONFIG.items() if k != "readonly_agent_types"}
    if bad is not None:
        cfg["readonly_agent_types"] = bad
    put_config(root, cfg)
    refused(tg.role_decide, "ceo-trio-cto", call("Agent", subagent_type="Explore"), str(root))


# -- I8: the seat ----------------------------------------------------------------------------------------------------

def test_seat_missing_tells_the_window_to_type_its_command(root):
    reason = refused(tg.role_decide, "ceo-trio-cto", call("Write", file_path=p(root, "docs/a.md")), str(root))
    assert "/ceo-trio-cto" in reason and "seat" in reason


def test_replaced_holder_is_refused_and_current_holder_passes(root):
    seat(root, "tl", session="new")
    tg.role_decide("ceo-trio-tl", call("Write", session="new", file_path=p(root, "docs/a.md")), str(root))
    old = call("Write", session="old", file_path=p(root, "docs/a.md"))
    assert "no longer holds" in refused(tg.role_decide, "ceo-trio-tl", old, str(root))
    for hook in (call("Agent", session="old", subagent_type="x"), call("SendMessage", session="old", to="x"),
                 call("Bash", session="old", command="git merge x"),
                 call("PowerShell", session="old", command="git push origin main")):
        assert "no longer holds" in refused(tg.role_decide, "ceo-trio-tl", hook, str(root))


def test_plain_commands_need_no_seat_or_config(root):
    tg.role_decide("ceo-trio-tl", call("Bash", session="old", command="git status"), str(root))
    (root / ".claude" / "trio.json").unlink()
    tg.role_decide("ceo-trio-tl", call("Bash", session="old", command="ls"), str(root))


@pytest.mark.parametrize("content", ["", "not json", "[]", "null", '{"session_id": ""}', '{"session_id": 5}', "{}"])
def test_invalid_seat_files_are_refused(root, content):
    (root / ".claude" / "trio" / "seats" / "cto.json").write_text(content, encoding="utf-8")
    assert "seat" in refused(tg.role_decide, "ceo-trio-cto", call("Write", file_path=p(root, "docs/a.md")), str(root))


@pytest.mark.parametrize("sid", [None, 5, ""])
def test_session_id_missing_or_wrong_type_is_refused(root, sid):
    seat(root, "cto")
    hook = call("Write", file_path=p(root, "docs/a.md"))
    hook["session_id"] = sid
    refused(tg.role_decide, "ceo-trio-cto", hook, str(root))


def test_role_without_a_seat_name_is_refused(root):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["write_allowlist"]["x-lead"] = ["docs/**"]
    put_config(root, cfg)
    assert "no seat" in refused(tg.role_decide, "x-lead", call("Write", file_path=p(root, "docs/a.md")), str(root))


def _lock_seat_reads(monkeypatch, failures):
    real_open, calls = open, []

    def flaky(path, *a, **k):
        if str(path).endswith("cto.json") and len(calls) < failures:
            calls.append(1)
            raise PermissionError("sharing violation")
        return real_open(path, *a, **k)
    monkeypatch.setattr("builtins.open", flaky)
    monkeypatch.setattr(tg.time, "sleep", lambda s: None)
    return calls


def test_seat_read_retries_a_sharing_error(root, monkeypatch):
    seat(root, "cto")
    calls = _lock_seat_reads(monkeypatch, 2)
    tg.role_decide("ceo-trio-cto", call("Write", file_path=p(root, "docs/a.md")), str(root))
    assert len(calls) == 2


def test_seat_read_gives_up_after_the_tries(root, monkeypatch):
    seat(root, "cto")
    _lock_seat_reads(monkeypatch, 99)
    assert "locked" in refused(tg.role_decide, "ceo-trio-cto", call("Write", file_path=p(root, "docs/a.md")), str(root))


def test_seat_of_matches_the_gauge_examples():
    assert tg.seat_of("ceo-trio-tl") == "tl"
    assert tg.seat_of("ceo-trio-tl-oldtonew") is None
    assert tg.seat_of("x-lead") is None
    assert tg.seat_of("tl") is None


# -- fail closed on the config ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("content", [None, "", "not json", "[]", "{}", '{"paths": {}}'])
def test_bad_config_refuses_file_writes(root, content):
    seat(root, "cto")
    cfg = root / ".claude" / "trio.json"
    if content is None:
        cfg.unlink()
    else:
        cfg.write_text(content, encoding="utf-8")
    assert "trio.json" in refused(tg.role_decide, "ceo-trio-cto", call("Write", file_path=p(root, "docs/a.md")),
                                  str(root))
    assert "trio.json" in refused(tg.subagent_decide, call("Write", agent=W, file_path=p(root, "docs/a.md")),
                                  str(root))


@pytest.mark.parametrize("mutate", [
    lambda c: c.pop("write_allowlist"),
    lambda c: c.update(write_allowlist=[]),
    lambda c: c["write_allowlist"].pop("ceo-trio-cto"),
    lambda c: c["write_allowlist"].update({"ceo-trio-cto": "docs/**"}),
    lambda c: c["write_allowlist"].update({"ceo-trio-cto": ["docs/"]}),
    lambda c: c["write_allowlist"].update({"ceo-trio-cto": ["d\u00f6cs/**"]}),
])
def test_bad_allowlist_refuses(root, mutate):
    seat(root, "cto")
    cfg = json.loads(json.dumps(CONFIG))
    mutate(cfg)
    put_config(root, cfg)
    refused(tg.role_decide, "ceo-trio-cto", call("Write", file_path=p(root, "docs/a.md")), str(root))


# -- commands --------------------------------------------------------------------------------------------------------

def flags(command):
    return tg._command_flags(command)


@pytest.mark.parametrize("command", [
    "git merge issue/x", "git -C D:/r merge x", "git -c a=b merge x", "FOO=1 git merge x", "cd x && git merge y",
    "echo a; git merge y", "echo a\ngit merge y", "echo a | git merge y", "git.exe merge y", "/usr/bin/git merge y",
    "bash -c 'git merge y'", 'pwsh -Command "git merge y"', "gh pr merge 5 --squash", "gh -R a/b pr merge 5",
    "python tools/merge.py issue/x", "python D:\\r\\tools\\merge.py x", "command git merge x", "git MERGE x",
    "(git merge x)", "git --no-pager merge x", "& git merge x",
])
def test_command_scanner_sees_merges(command):
    assert flags(command)["merge"], command


MERGE_TOOL_RUNS = [
    "python tools/merge.py b", "python3 tools/merge.py b", "python3.14 tools/merge.py", "py tools/merge.py",
    "python -I tools/merge.py b", "python -X utf8 -I tools/merge.py", '"$PY" -I tools/merge.py b',
    '$DESK_PY tools/merge.py', "./tools/merge.py b", "tools/merge.py", "merge.py", "python D:\\r\\tools\\merge.py x",
    "bash tools/merge.py", "sh -c 'python tools/merge.py b'", "FOO=1 python tools/merge.py",
    "nohup python tools/merge.py",
    "cd x && python tools/merge.py", "python tools/MERGE.PY", "pwsh -File tools/merge.py", "& python tools/merge.py",
    "node tools/merge.py",
]
MERGE_TOOL_MENTIONS = [
    "cat tools/merge.py", "git diff -- tools/merge.py", "git show main:tools/merge.py",
    "git add tools/merge.py tools/test_merge.py", "git commit -m 'fix merge.py'", 'git commit -m "merge.py: refuse x"',
    "grep -n def tools/merge.py", "python -m pytest tools/test_merge.py", "python -c 'import merge'",
    "python tools/test_merge.py", "ls tools/merge.py", "wc -l tools/merge.py", "git log --oneline -- tools/merge.py",
    "echo merge.py", "git checkout main -- tools/merge.py", "python -m py_compile tools/merge.py",
]


@pytest.mark.parametrize("command", MERGE_TOOL_RUNS)
def test_running_the_merge_tool_is_a_merge(command):
    assert flags(command)["merge"], command


@pytest.mark.parametrize("command", MERGE_TOOL_MENTIONS)
def test_naming_the_merge_tool_is_not_a_merge(command):
    assert not flags(command)["merge"], command


@pytest.mark.parametrize("agent", [W, "general-purpose", "made-up-type"])
def test_workers_and_unnamed_types_may_read_and_stage_the_merge_tool_but_not_run_it(root, agent):
    for command in MERGE_TOOL_MENTIONS:
        if command.startswith("git checkout"):
            continue
        tg.subagent_decide(call("Bash", agent=agent, command=command), str(root))
    for command in MERGE_TOOL_RUNS:
        for tool in ("Bash", "PowerShell"):
            refused(tg.subagent_decide, call(tool, agent=agent, command=command), str(root))


@pytest.mark.parametrize("command", [
    "if true; then git merge y; fi", "for i in 1; do git merge y; done", "{ git merge y; }", "! git merge y",
    "false || { git merge y; }", "if false; then :; else git merge y; fi",
])
def test_command_scanner_sees_through_shell_keywords(command):
    assert flags(command)["merge"], command


def test_ceo_gated_and_governing_reasons_differ(root):
    seat(root, "tl")
    gated = refused(tg.role_decide, "ceo-trio-tl", call("Write", file_path=p(root, "CLAUDE.md")), str(root))
    governing = refused(tg.role_decide, "ceo-trio-tl", call("Write", file_path=p(root, ".claude/x")), str(root))
    assert "recorded go" in gated and "/trio" not in gated
    assert "/trio" in governing


@pytest.mark.parametrize("command", [
    "git status", "git commit -m 'git merge conflict'", "echo git merge", "git log --merges", "git branch merge-x",
    "ls tools", 'git commit -m "a; git merge b"', "python tools/test_merge.py", "git pull --ff-only",
])
def test_command_scanner_ignores_other_commands(command):
    assert not flags(command)["merge"], command


@pytest.mark.parametrize("command,hit", [
    ("git push origin main", True), ("git push origin HEAD:main", True), ("git push origin +main", True),
    ("git push origin issue/x:refs/heads/main", True), ("git push --all", True), ("git push --mirror origin", True),
    ("git push origin :main", True), ("git push --delete origin main", True), ("git push -f origin MAIN", True),
    ("git push origin issue/x", False), ("git push -u origin issue/ceo-trio-1-guards", False), ("git push", False),
    ("git push origin issue/main-fix", False), ("git push origin HEAD:issue/x", False),
])
def test_push_to_main_with_an_explicit_target(command, hit):
    pushes = flags(command)["pushes"]
    assert pushes
    # an implicit target is not read here: "git push" on a branch that is not main is not a hit
    assert any(tg._pushes_to(rest, ["main"], lambda: "feature") for rest, _ in pushes) is hit


def git_repo(path, branch):
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", "-b", branch, str(path)], check=True, timeout=60)
    return path


IMPLICIT = ["git push", "git push origin", "git push origin HEAD", "git push -u origin HEAD", "git push origin @",
            "git push --force origin HEAD", "git push --repo r origin HEAD", "git push -o ci.skip origin HEAD",
            "git push 2>&1", "git push 2>&1 | tail -3", "git push origin HEAD 2>&1",
            "git push -u origin HEAD 2>/dev/null", "git push > out.txt", "git push &> log",
            "git push >> out.txt 2>&1", "git push 2> err.txt", "git push origin issue/x HEAD", "git push origin @ x/y"]


@pytest.mark.parametrize("agent", [W, "general-purpose", "made-up-type"])
@pytest.mark.parametrize("command", IMPLICIT)
def test_implicit_push_is_judged_by_the_branch_in_the_hooks_cwd(root, tmp_path, agent, command):
    on_main = git_repo(tmp_path / "on-main", "main")
    on_feature = git_repo(tmp_path / "on-feature", "issue/x")
    refused(tg.subagent_decide, call("Bash", agent=agent, cwd=on_main, command=command), str(root))
    tg.subagent_decide(call("Bash", agent=agent, cwd=on_feature, command=command), str(root))
    tg.subagent_decide(call("PowerShell", agent=agent, cwd=on_feature, command=command), str(root))


@pytest.mark.parametrize("agent", [W, "general-purpose"])
def test_implicit_push_with_an_unreadable_branch_is_refused(root, tmp_path, agent):
    not_a_repo = tmp_path / "plain"
    not_a_repo.mkdir()
    for cwd in (None, not_a_repo, tmp_path / "missing"):
        refused(tg.subagent_decide, call("Bash", agent=agent, cwd=cwd, command="git push origin HEAD"), str(root))
    refused(tg.subagent_decide, call("Bash", agent=agent, command="git push"), str(root))


def test_implicit_push_from_a_detached_head_is_not_main(root, tmp_path):
    repo = git_repo(tmp_path / "detached", "main")
    (repo / ".git" / "HEAD").write_text("0" * 40 + "\n")
    tg.subagent_decide(call("Bash", agent=W, cwd=repo, command="git push origin HEAD"), str(root))


def test_dash_c_moves_the_folder_the_push_runs_in(root, tmp_path):
    on_main = git_repo(tmp_path / "on-main", "main")
    on_feature = git_repo(tmp_path / "on-feature", "issue/x")
    refused(tg.subagent_decide, call("Bash", agent=W, cwd=on_feature, command="git -C ../on-main push"), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, cwd=tmp_path, command="git -C on-main push origin HEAD"),
            str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, cwd=on_feature, command="git -C %s push" % on_main), str(root))
    tg.subagent_decide(call("Bash", agent=W, cwd=on_main, command="git -C ../on-feature push"), str(root))


def test_an_explicit_push_to_main_needs_no_cwd(root):
    refused(tg.subagent_decide, call("Bash", agent=W, command="git push origin HEAD:main"), str(root))
    tg.subagent_decide(call("Bash", agent=W, command="git push origin issue/x"), str(root))


def test_a_redirect_does_not_hide_a_push_to_main():
    for command in IMPLICIT:
        assert flags(command)["pushes"], command
        rest = flags(command)["pushes"][0][0]
        assert not any(a.startswith((">", "<", "&")) or a.isdigit() for a in rest), (command, rest)
    assert flags("git push origin main 2>&1")["pushes"][0][0] == ["origin", "main"]
    assert flags("git push 2>&1 && git status")["git"] == {"push", "status"}
    assert flags("git push >")["pushes"]


def test_a_push_to_an_unreadable_branch_gets_its_own_reason(root, tmp_path):
    reason = refused(tg.subagent_decide, call("Bash", agent=W, cwd=tmp_path, command="git push origin HEAD"), str(root))
    assert "cannot read the branch" in reason and "issue/<slug>" in reason and "never pushes" not in reason
    on_main = git_repo(tmp_path / "m", "main")
    assert "never pushes to main" in refused(tg.subagent_decide, call("Bash", agent=W, cwd=on_main,
                                             command="git push 2>&1"), str(root))


@pytest.mark.skipif(os.name != "nt", reason="Git Bash paths")
def test_dash_c_takes_a_git_bash_path(root, tmp_path):
    on_feature = git_repo(tmp_path / "f", "issue/x")
    on_main = git_repo(tmp_path / "m", "main")

    def bash(path):
        text = str(path).replace("\\", "/")
        return "/" + text[0].lower() + text[2:]
    tg.subagent_decide(call("Bash", agent=W, cwd=on_main, command="git -C %s push" % bash(on_feature)), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, cwd=on_feature, command="git -C %s push" % bash(on_main)),
            str(root))


def test_the_current_branch_reader(tmp_path):
    assert tg._current_branch(git_repo(tmp_path / "a", "main")) == "main"
    assert tg._current_branch(git_repo(tmp_path / "b", "issue/x")) == "issue/x"
    assert tg._current_branch(tmp_path / "missing") is None
    assert tg._current_branch(None) is None


# -- the sub-agent guard ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("tail", [".claude/trio.json", ".claude/agents/x.md", ".worktrees/x/.claude/settings.json",
                                  ".worktrees/x/.CLAUDE/trio.json", "board/reviews/r.md", "board/decisions/d.md",
                                  ".worktrees/x/board/reviews/r.md", "BOARD/DECISIONS/d.md", ".git/config"])
def test_worker_refused_writes(root, tail):
    refused(tg.subagent_decide, call("Write", agent=W, file_path=p(root, tail)), str(root))


@pytest.mark.parametrize("tail", [".worktrees/x/tools/a.py", ".worktrees/x/docs/a.md", "tools/a.py",
                                  "board/state/tl.md", ".worktrees/x/skills/trio/SKILL.md",
                                  "skills/trio/STANDARD.md", "board/briefs/b.md"])
def test_worker_allowed_writes(root, tail):
    tg.subagent_decide(call("Write", agent=W, file_path=p(root, tail)), str(root))
    tg.subagent_decide(call("Edit", agent=W, file_path=p(root, tail)), str(root))


def test_worker_push_refusal_names_each_branch_once(root):
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="git push origin main"), str(root))
    assert reason.count("main") == 1


def test_worker_outside_repo_and_bad_path(root, tmp_path):
    tg.subagent_decide(call("Write", agent=W, file_path=str(tmp_path / "outside" / "a")), str(root))
    assert "full drive path" in refused(tg.subagent_decide, call("Write", agent=W, file_path="a.py"), str(root))


def test_worker_record_folders_follow_config_when_given(root):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write_paths"] = ["docs/secret/**"]
    put_config(root, cfg)
    refused(tg.subagent_decide, call("Write", agent=W, file_path=p(root, "docs/secret/a.md")), str(root))
    tg.subagent_decide(call("Write", agent=W, file_path=p(root, "board/reviews/r.md")), str(root))


def test_reviewer_writes_only_outside_the_repository(root, tmp_path):
    tg.subagent_decide(call("Write", agent=R, file_path=str(tmp_path / "outside" / "review.md")), str(root))
    for tail in ("docs/a.md", "tools/a.py", ".worktrees/x/tools/a.py", "board/reviews/r.md", ".claude/x"):
        refused(tg.subagent_decide, call("Write", agent=R, file_path=p(root, tail)), str(root))
    refused(tg.subagent_decide, call("Write", agent=R, file_path="rel.md"), str(root))


@pytest.mark.parametrize("command", ["git merge x", "gh pr merge 3", "python tools/merge.py b", "git push origin main",
                                     "git push --all", "git push origin HEAD:main", "cd w && git merge x",
                                     "bash -c 'git push origin main'"])
def test_worker_refused_commands(root, command):
    for tool in ("Bash", "PowerShell"):
        refused(tg.subagent_decide, call(tool, agent=W, command=command), str(root))


@pytest.mark.parametrize("command", ["git push origin issue/x", "git push -u origin issue/x",
                                     "git commit -m 'merge notes'", "git status", "python -m pytest skills tools",
                                     "git fetch origin main", "git log origin/main..HEAD"])
def test_worker_allowed_commands(root, command):
    tg.subagent_decide(call("Bash", agent=W, command=command), str(root))


@pytest.mark.parametrize("command", ["git commit -m x", "git push origin issue/x", "git merge y", "git rebase main",
                                     "git cherry-pick abc", "git -C d commit --amend", "cd x; git push",
                                     "git checkout main", "git reset --hard", "git switch x", "git restore .",
                                     "git stash", "git clean -fd"])
def test_reviewer_refused_commands(root, command):
    refused(tg.subagent_decide, call("Bash", agent=R, command=command), str(root))


@pytest.mark.parametrize("command", ["git diff main...HEAD", "git log -3", "python -m pytest tools", "git status",
                                     "git show HEAD:tools/x.py"])
def test_reviewer_allowed_commands(root, command):
    tg.subagent_decide(call("Bash", agent=R, command=command), str(root))


def test_main_window_and_other_tools_pass(root):
    tg.subagent_decide(call("Write", file_path=p(root, ".claude/trio.json")), str(root))      # no agent_type
    tg.subagent_decide(call("Read", agent=W, file_path=p(root, ".claude/trio.json")), str(root))
    tg.subagent_decide(call("Agent", agent=W, subagent_type="x"), str(root))
    tg.subagent_decide(call("Grep", agent="general-purpose", pattern="x"), str(root))


UNNAMED = ["general-purpose", "made-up-type", "Explore", "x"]


@pytest.mark.parametrize("agent", UNNAMED)
@pytest.mark.parametrize("tail", [".claude/trio.json", ".claude/agents/x.md", ".worktrees/x/.claude/settings.json",
                                  "skills/trio/STANDARD.md", "CLAUDE.md", "skills/a/SKILL.md", "board/reviews/r.md",
                                  "board/decisions/d.md", ".worktrees/x/board/reviews/r.md", ".git/config"])
def test_unnamed_agent_types_get_the_strictest_file_rules(root, agent, tail):
    refused(tg.subagent_decide, call("Write", agent=agent, file_path=p(root, tail)), str(root))


@pytest.mark.parametrize("agent", UNNAMED)
def test_unnamed_agent_types_may_still_write_code_and_docs(root, agent, tmp_path):
    for tail in ("tools/a.py", "docs/a.md", ".worktrees/x/tools/a.py"):
        tg.subagent_decide(call("Write", agent=agent, file_path=p(root, tail)), str(root))
    tg.subagent_decide(call("Write", agent=agent, file_path=str(tmp_path / "outside" / "a")), str(root))


@pytest.mark.parametrize("agent", UNNAMED)
@pytest.mark.parametrize("command", ["git merge x", "gh pr merge 3", "python tools/merge.py b", "cd w && git merge x",
                                     "git push origin main", "git push --all", "git push origin HEAD:main",
                                     "bash -c 'git push origin main'"])
def test_unnamed_agent_types_never_merge_or_push_to_main(root, agent, command):
    for tool in ("Bash", "PowerShell"):
        refused(tg.subagent_decide, call(tool, agent=agent, command=command), str(root))


@pytest.mark.parametrize("agent", UNNAMED)
def test_unnamed_agent_types_may_run_ordinary_commands(root, agent):
    for command in ("git status", "git push origin issue/x", "git commit -m x", "python -m pytest tools"):
        tg.subagent_decide(call("Bash", agent=agent, command=command), str(root))


def test_unnamed_rules_hold_when_the_integration_branch_is_not_main(root):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["integration_branch"] = "trunk"
    put_config(root, cfg)
    refused(tg.subagent_decide, call("Bash", agent="made-up-type", command="git push origin trunk"), str(root))
    refused(tg.subagent_decide, call("Bash", agent="made-up-type", command="git push origin main"), str(root))


@pytest.mark.parametrize("entry", ["x", ["a"], {"no_write": 5}, {"no_write": [1]},
                                   {"no_write": "governing", "no_write_paths": ["a/"]}])
def test_malformed_sub_agent_entry_refuses(root, entry):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W] = entry
    put_config(root, cfg)
    refused(tg.subagent_decide, call("Write", agent=W, file_path=p(root, "tools/a.py")), str(root))


def test_missing_sub_agents_section_refuses(root):
    put_config(root, {k: v for k, v in CONFIG.items() if k != "sub_agents"})
    refused(tg.subagent_decide, call("Write", agent=W, file_path=p(root, "tools/a.py")), str(root))


# -- the entry point -------------------------------------------------------------------------------------------------

def run(argv, hook, env):
    out, err = io.StringIO(), io.StringIO()
    code = tg.main(argv, hook if isinstance(hook, str) else json.dumps(hook), env, out, err)
    return code, out.getvalue(), err.getvalue()


def test_subagent_entry_ignores_the_main_window_before_the_root_check(root, tmp_path):
    code, out, err = run(["subagent"], call("Write", file_path=p(root, "tools/a.py")),
                         {"CLAUDE_PROJECT_DIR": str(tmp_path / "outside")})
    assert (code, out, err) == (0, "", "")
    code, out, _ = run(["subagent"], call("Write", file_path="x", agent=W), {})
    assert code == 0 and "CLAUDE_PROJECT_DIR" in out


def test_main_allow_deny_and_crash(root):
    seat(root, "cto")
    env = {"CLAUDE_PROJECT_DIR": str(root)}
    assert run(["role", "ceo-trio-cto"], call("Write", file_path=p(root, "docs/a.md")), env) == (0, "", "")
    code, out, _ = run(["role", "ceo-trio-cto"], call("Write", file_path=p(root, "tools/a.py")), env)
    decision = json.loads(out)["hookSpecificOutput"]
    assert code == 0 and decision["permissionDecision"] == "deny" and decision["hookEventName"] == "PreToolUse"
    assert "allowlist" in decision["permissionDecisionReason"]
    for argv, hook in ((["role", "ceo-trio-cto"], "not json"), (["role", "ceo-trio-cto"], "[]"),
                       (["role"], call("Write")), (["bogus"], call("Write")), ([], call("Write")),
                       (["subagent", "x"], call("Write"))):
        code, out, err = run(argv, hook, env)
        assert code == 2 and out == "" and "failed closed" in err, (argv, hook)


def test_main_without_project_dir_denies(root):
    seat(root, "cto")
    code, out, _ = run(["role", "ceo-trio-cto"], call("Write", file_path=p(root, "docs/a.md")), {})
    assert code == 0 and "CLAUDE_PROJECT_DIR" in json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]


def test_main_root_is_not_a_checkout_denies(root, tmp_path):
    code, out, _ = run(["subagent"], call("Write", agent=W, file_path=p(root, "tools/a.py")),
                       {"CLAUDE_PROJECT_DIR": str(tmp_path / "outside")})
    assert code == 0 and "main checkout" in out


def test_run_as_a_script_under_isolated_mode(root):
    seat(root, "cto")
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(root)}
    cmd = [sys.executable, "-I", str(TOOLS / "trio_guard.py"), "role", "ceo-trio-cto"]

    def go(stdin):
        return subprocess.run(cmd, input=stdin, capture_output=True, text=True, env=env, timeout=60)
    deny = go(json.dumps(call("Write", file_path=p(root, "tools/a.py"))))
    assert deny.returncode == 0 and "deny" in deny.stdout, deny.stderr
    ok = go(json.dumps(call("Write", file_path=p(root, "docs/a.md"))))
    assert ok.returncode == 0 and ok.stdout == "", ok.stderr
    assert go("garbage").returncode == 2
