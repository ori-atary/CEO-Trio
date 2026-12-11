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


PUSH_ALLOWED = [
    "git push origin issue/x", "git push -u origin issue/ceo-trio-x", "git push --set-upstream origin issue/x",
    "git push origin issue/x 2>&1", "git push origin issue/x 2>&1 | tail -3", "git push -u origin issue/x > out.txt",
    "git push origin feature_1.2-b", "git -C D:/r/.worktrees/x push origin issue/x", "git -C ../w -c a=b push origin x",
    "cd w && git push -u origin issue/x", "git push origin issue/main-fix", "git push origin mainline",
    "git push origin 'issue/x'", 'git push origin "issue/x"',  # quotes around a plain literal change nothing
]
PUSH_REFUSED = [
    # implicit, and the forms of earlier rounds
    "git push", "git push origin", "git push origin HEAD", "git push -u origin HEAD", "git push origin @",
    "git push --force origin HEAD", "git push --repo r origin HEAD", "git push -o ci.skip origin HEAD",
    "git push 2>&1", "git push 2>&1 | tail -3", "git push origin HEAD 2>&1", "git push -u origin HEAD 2>/dev/null",
    "git push > out.txt", "git push &> log", "git push >> out.txt 2>&1", "git push 2> err.txt",
    "git push origin issue/x HEAD", "git push origin @ x/y", "git push origin *>&1", "git push *>&1",
    # substitution, quoting, refspecs
    "git push -u origin $(git branch --show-current)", 'git push origin "$(git rev-parse --abbrev-ref HEAD)"',
    "git push origin `git branch --show-current`", "git push origin $BRANCH", "git push origin ${B}",
    "git push origin 'issue/x'; git push origin \"$(git rev-parse HEAD)\"",
    "git push origin main", "git push origin MAIN", "git push origin Main", "git push -u origin main",
    "git push origin issue/x:main", "git push origin HEAD:main", "git push origin +main", "git push origin :main",
    "git push origin :", "git push origin issue/x:", "git push origin refs/heads/main", "git push origin refs/heads/x",
    "git push origin head", "git push origin *", "git push origin issue/*", "git push origin issue/x main",
    "git push origin issue/x issue/y",
    # options, remotes, everything
    "git push --all", "git push --mirror origin", "git push --tags", "git push origin --tags",
    "git push --delete origin x",
    "git push -f origin issue/x", "git push --force-with-lease origin issue/x", "git push --force origin issue/x",
    "git push origin issue/x --force", "git push origin -u issue/x", "git push upstream issue/x",
    "git push https://example.invalid/r.git issue/x", "git push . issue/x", "git push -u -f origin issue/x",
    "git push origin -- issue/x", "git push -- origin issue/x", "git push origin -x", "git push origin ../x",
]


@pytest.mark.parametrize("agent", [W, "general-purpose", "made-up-type"])
@pytest.mark.parametrize("command", PUSH_ALLOWED)
def test_the_one_allowed_push_form(root, agent, command):
    for tool in ("Bash", "PowerShell"):
        tg.subagent_decide(call(tool, agent=agent, command=command), str(root))


@pytest.mark.parametrize("agent", [W, "general-purpose", "made-up-type"])
@pytest.mark.parametrize("command", PUSH_REFUSED)
def test_every_other_push_form_is_refused_with_the_allowed_form(root, agent, command):
    for tool in ("Bash", "PowerShell"):
        reason = refused(tg.subagent_decide, call(tool, agent=agent, command=command), str(root))
        assert "git push [-u] origin <branch>" in reason


def test_a_hook_cwd_does_not_matter_to_a_push(root, tmp_path):
    for cwd in (None, tmp_path, tmp_path / "missing"):
        tg.subagent_decide(call("Bash", agent=W, cwd=cwd, command="git push origin issue/x"), str(root))
        refused(tg.subagent_decide, call("Bash", agent=W, cwd=cwd, command="git push origin HEAD"), str(root))


def test_the_integration_branch_comes_from_the_config(root):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["integration_branch"] = "Trunk"
    put_config(root, cfg)
    refused(tg.subagent_decide, call("Bash", agent="made-up-type", command="git push origin trunk"), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, command="git push origin TRUNK"), str(root))
    tg.subagent_decide(call("Bash", agent=W, command="git push origin issue/x"), str(root))


def test_pushes_are_not_judged_for_an_agent_with_no_push_rule(root):
    tg.subagent_decide(call("Bash", agent=R, command="git status"), str(root))
    refused(tg.subagent_decide, call("Bash", agent=R, command="git push origin issue/x"), str(root))


def test_the_scanner_keeps_only_the_push_arguments():
    assert flags("git push origin main 2>&1")["pushes"] == [["origin", "main"]]
    assert flags("git push 2>&1 && git status")["git"] == {"push", "status"}
    assert flags("git -C d push -u origin x > f")["pushes"] == [["-u", "origin", "x"]]
    assert flags("git push >")["pushes"] == [[]]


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


def test_worker_push_refusal_names_the_allowed_form_and_the_protected_branch(root):
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="git push origin main"), str(root))
    assert "git push [-u] origin <branch>" in reason and "not main;" in reason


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


# -- shell writes to a governing path (brief ceo-trio-20261211-4, lane N6) -----------------------------------------------

WRITE_FORMS = [
    "echo x > {t}", "echo x >> {t}", "echo x >{t}", "echo x>>{t}", "echo x 1> {t}", "echo x &> {t}", "echo x 2>{t}",
    "echo x >| {t}", "echo x | tee {t}", "echo x | tee -a {t}", "echo x | tee -a /dev/null {t}",
    "cp /tmp/a {t}", "cp -f /tmp/a {t}", "cp -t {t} /tmp/a", "mv /tmp/a {t}", "mv {t} /tmp/a",
    "install -m 644 /tmp/a {t}", "ln -s /tmp/a {t}", "ln -sf /tmp/a {t}", "sed -i 's/a/b/' {t}",
    "sed -i.bak 's/a/b/' {t}", "sed -ni 's/a/b/p' {t}", "sed --in-place -e 's/a/b/' {t}", "dd if=/tmp/a of={t}",
    "dd of={t} if=/tmp/a", "truncate -s 0 {t}", "touch {t}", "rm {t}", "rm -f {t}", "rm -- {t}",
    "cd x && echo y > {t}", "bash -c 'echo x > {t}'", "FOO=1 tee {t}",
    "Set-Content {t} 'x'", "Set-Content -Path {t} -Value 'x'", "Add-Content -LiteralPath {t} -Value x",
    "'x' | Out-File {t}", "Out-File -FilePath {t}", "New-Item {t} -ItemType File", "New-Item -Path {t} -Force",
    "Copy-Item C:/a.txt {t}", "Copy-Item -Path C:/a.txt -Destination {t}", "Move-Item C:/a.txt {t}",
    "Move-Item {t} C:/a.txt", "Remove-Item {t}", "sc {t} x", "ni {t}",
]
# a governing path at several depths and in several spellings
GOVERNING_TARGETS = [".claude/settings.local.json", "./.claude/settings.local.json", ".claude/trio.json",
                     ".claude/agents/x.md", "sub/.claude/settings.local.json", "a/b/c/.claude/settings.local.json",
                     ".worktrees/x/.claude/trio.json", ".worktrees/x/.claude/settings.local.json",
                     "tools/../.claude/trio.json", ".CLAUDE/Settings.Local.JSON"]


def _forms(root, tail):
    """One tail written as a relative, a Windows, a forward-slash and a Git Bash path."""
    base = str(root)
    forms = [tail, p(root, tail), base.replace("\\", "/") + "/" + tail]
    if os.name == "nt":
        forms.append("/" + base[0].lower() + base[2:].replace("\\", "/") + "/" + tail)
    return forms


@pytest.mark.parametrize("form", WRITE_FORMS)
def test_shell_write_forms_to_governing_paths_are_refused_for_every_guard(root, form):
    for tail in GOVERNING_TARGETS:
        for target in _forms(root, tail):
            for tool in ("Bash", "PowerShell"):
                command = form.format(t=target)
                reasons = [
                    refused(tg.role_decide, "ceo-trio-tl", call(tool, command=command, cwd=root), str(root)),
                    refused(tg.subagent_decide, call(tool, agent=W, command=command, cwd=root), str(root)),
                    refused(tg.subagent_decide, call(tool, agent="general-purpose", command=command, cwd=root),
                            str(root)),
                ]
                for reason in reasons:
                    assert "shell command may not write" in reason and "governing" in reason, (command, reason)


def test_the_refusal_names_the_path_and_the_rule(root):
    reason = refused(tg.role_decide, "ceo-trio-cto", call("Bash", command="echo x > .claude/trio.json", cwd=root),
                     str(root))
    assert ".claude/trio.json" in reason and "governing path" in reason and "(I6)" in reason
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="tee sub/.claude/settings.local.json",
                                              cwd=root), str(root))
    assert "sub/.claude/settings.local.json" in reason and "governing file" in reason and "(I6)" in reason


@pytest.mark.parametrize("command", [
    "cat .claude/settings.local.json", "cat .claude/trio.json | grep x", "grep -r hooks .claude/",
    "cp .claude/trio.json /tmp/y", "cp .claude/settings.local.json /tmp/y", "cp -r .claude /tmp/backup",
    "head -3 .claude/agents/x.md > /tmp/out.txt", "diff .claude/trio.json /tmp/y 2>&1", "ls .claude",
    "sed 's/a/b/' .claude/trio.json", "sed -n 1,3p .claude/trio.json > /tmp/x", "git diff -- .claude/trio.json",
    "git status", "echo hi > tools/a.py", "echo hi >> docs/a.md", "touch tools/new.py", "rm tools/old.py",
    "tee /tmp/x < .claude/trio.json", "wc -l .claude/trio.json 2>/dev/null", "cp tools/a.py tools/b.py",
    "dd if=.claude/trio.json of=/tmp/x", "mv tools/a.py tools/b.py", "cp x .", "ln -s ../tools/a.py link",
    "echo '.claude/settings.local.json' > /tmp/notes.txt", "grep settings.local.json docs/a.md",
    "python -m pytest tools -q 2>&1 | tail -3", "git commit -m 'touch .claude/trio.json in docs'",
    "Get-Content .claude/trio.json", "Copy-Item .claude/trio.json C:/tmp/y", "Set-Content tools/a.py 'x'",
    "Get-ChildItem .claude | Out-File C:/tmp/list.txt", "cp $SRC $DEST", "echo x > $OUT",
])
def test_honest_shell_commands_pass(root, command):
    for tool in ("Bash", "PowerShell"):
        tg.role_decide("ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        tg.subagent_decide(call(tool, agent=W, command=command, cwd=root), str(root))


def test_a_relative_target_is_read_against_the_hooks_cwd(root):
    work = root / ".worktrees" / "w1"
    (work / "tools").mkdir(parents=True)
    refused(tg.subagent_decide, call("Bash", agent=W, command="echo x > .claude/trio.json", cwd=work), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, command="echo x > ../.claude/trio.json", cwd=work / "tools"),
            str(root))
    tg.subagent_decide(call("Bash", agent=W, command="echo x > a.txt", cwd=work), str(root))
    tg.subagent_decide(call("Bash", agent=W, command="echo x > ../a.txt", cwd=work / "tools"), str(root))


def test_a_settings_local_name_is_refused_outside_the_repository_too(root, tmp_path):
    target = str(tmp_path / "outside" / ".claude" / "settings.local.json")
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command="echo x > " + target), str(root))
    for agent in (W, R, "general-purpose"):
        refused(tg.subagent_decide, call("Bash", agent=agent, command="tee " + target), str(root))


def test_ceo_gated_shell_writes_are_refused_for_a_role_and_when_the_agent_lists_the_class(root):
    command = "echo x >> CLAUDE.md"
    reason = refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))
    assert "CEO-gated" in reason and "CLAUDE.md" in reason
    tg.subagent_decide(call("Bash", agent=W, command=command, cwd=root), str(root))  # the worker's config: governing only
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    refused(tg.subagent_decide, call("Bash", agent=W, command="cp /tmp/a skills/x/SKILL.md", cwd=root), str(root))


def test_the_reviewer_gets_the_protected_classes_for_shell_writes_too(root):
    for command in ("echo x > .claude/trio.json", "echo x > CLAUDE.md", "tee skills/x/SKILL.md",
                    "Set-Content .claude/agents/x.md 'y'", "echo x > .claude/settings.local.json"):
        for tool in ("Bash", "PowerShell"):
            refused(tg.subagent_decide, call(tool, agent=R, command=command, cwd=root), str(root))
    for command in ("cat .claude/trio.json", "cp .claude/trio.json /tmp/y", "echo x > /tmp/review.md",
                    "git diff main...HEAD > /tmp/d.txt"):
        tg.subagent_decide(call("Bash", agent=R, command=command, cwd=root), str(root))


def test_a_broken_config_refuses_a_shell_write_inside_the_repository_only(root):
    (root / ".claude" / "trio.json").write_text("not json", encoding="utf-8")
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command="echo x > tools/a.py", cwd=root), str(root))
    tg.role_decide("ceo-trio-tl", call("Bash", command="echo x > /tmp/a.py", cwd=root), str(root))
    tg.role_decide("ceo-trio-tl", call("Bash", command="git status", cwd=root), str(root))


def test_the_hook_main_refuses_a_shell_write_end_to_end(root):
    hook = json.dumps(call("Bash", agent=W, command="echo '{}' > .claude/settings.local.json", cwd=root))
    out, err = io.StringIO(), io.StringIO()
    assert tg.main(["subagent"], hook, {"CLAUDE_PROJECT_DIR": str(root)}, out, err) == 0
    decision = json.loads(out.getvalue())["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny" and "settings.local.json" in decision["permissionDecisionReason"]


# -- the review's folds: here-documents, worktrees, folders, cd, Tee-Object, the root -------------------------------------

HEREDOC_NOTES = [
    "cat > notes.md <<'EOF'\necho '{}' > .claude/settings.local.json\nEOF",
    "cat > notes.md <<EOF\n> CLAUDE.md is gated\ncp x .claude/trio.json\nEOF\ngit status",
    "cat >> docs/n.md <<-\"END\"\n\t> .claude/trio.json\n\tEND\n",
    "cat <<'MSG' | wc -l\nUse tee .claude/trio.json, not that.\n> .claude/trio.json\nMSG",
]


@pytest.mark.parametrize("command", HEREDOC_NOTES)
def test_here_document_bodies_are_not_commands(root, command):
    tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))
    tg.subagent_decide(call("Bash", agent=W, command=command, cwd=root), str(root))


def test_a_command_after_the_here_document_is_still_read(root):
    command = "cat > notes.md <<'EOF'\nquoted\nEOF\necho x > .claude/trio.json"
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, command="cat <<'EOF' > .claude/trio.json\nx\nEOF", cwd=root),
            str(root))
    tg.subagent_decide(call("Bash", agent=W, command="cat <<< 'x' > a.txt", cwd=root), str(root))


@pytest.mark.parametrize("command", ["rm -rf .worktrees/w1", "rm -rf .worktrees/w1/", "rm -r .WORKTREES/w1",
                                     "Remove-Item -Recurse .worktrees\\w1",
                                     "Remove-Item -Recurse -Force .\\.worktrees\\w1"])
def test_removing_a_worktree_folder_passes(root, command):
    for tool in ("Bash", "PowerShell"):
        tg.role_decide("ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        tg.subagent_decide(call(tool, agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["rm -rf .worktrees", "rm -rf .worktrees/w1/.claude", "rm .worktrees/w1/CLAUDE.md"])
def test_other_removals_under_worktrees_are_still_judged(root, command):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["rm -rf skills/trio", "rm -r skills", "mv skills/trio /tmp/t", "rm -rf skills/other",
                                     "Remove-Item -Recurse skills\\trio", "Move-Item skills/trio C:/tmp/t",
                                     "mv .claude /tmp/c", "rm -rf .claude", "del skills\\trio"])
def test_removing_or_moving_a_folder_that_holds_protected_files_is_refused(root, command):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    for tool in ("Bash", "PowerShell"):
        refused(tg.role_decide, "ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        refused(tg.subagent_decide, call(tool, agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["rm -rf tools", "rm -rf docs/old", "rm -rf board/x", "mv tools/a.py tools/b.py",
                                     "ls skills/trio", "cp -r skills/trio /tmp/t"])
def test_removals_of_unprotected_folders_and_reads_of_protected_ones_pass(root, command):
    tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["rm -rf .", "rm -rf ./", "Remove-Item -Recurse .", "mv . /tmp/r",
                                     "rm -rf {root}", "Remove-Item -Recurse {root}"])
def test_removing_the_repository_root_is_refused(root, command):
    command = command.format(root=str(root))
    for tool in ("Bash", "PowerShell"):
        reason = refused(tg.role_decide, "ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        assert "repository root" in reason
        refused(tg.subagent_decide, call(tool, agent=W, command=command, cwd=root), str(root))


def test_the_root_named_as_something_not_removed_passes(root):
    tg.role_decide("ceo-trio-tl", call("Bash", command="cp tools/a.py .", cwd=root), str(root))
    tg.role_decide("ceo-trio-tl", call("Bash", command="ls .; echo x > a.txt", cwd=root), str(root))


@pytest.mark.parametrize("command", ["cd .claude && echo x > trio.json", "cd .claude; tee settings.json",
                                     "cd /tmp && cd {root}/.claude && echo x > t",
                                     "cd .claude\necho x > trio.json", "cd {root}/.claude && rm trio.json",
                                     "Set-Location .claude; Set-Content trio.json 'x'"])
def test_a_literal_cd_changes_where_a_relative_target_lands(root, command):
    command = command.format(root=str(root).replace("\\", "/"))
    for tool in ("Bash", "PowerShell"):
        refused(tg.role_decide, "ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        refused(tg.subagent_decide, call(tool, agent=W, command=command, cwd=root), str(root))


def test_a_cd_to_an_unprotected_folder_and_a_variable_cd_do_not_refuse(root):
    for command in ("cd tools && echo x > a.py", "cd docs; cat ../.claude/trio.json", "cd $D && echo x > trio.json",
                    "cd /tmp && echo x > trio.json"):
        tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))


def test_tee_object_is_read(root):
    for command in ("'x' | Tee-Object -FilePath .claude/settings.local.json", "Tee-Object .claude/trio.json",
                    "Get-Date | Tee-Object -FilePath C:/tmp/x.txt -Variable v; Tee-Object -FilePath .claude/trio.json"):
        refused(tg.subagent_decide, call("PowerShell", agent=W, command=command, cwd=root), str(root))
    tg.subagent_decide(call("PowerShell", agent=W, command="Get-Date | Tee-Object -FilePath C:/tmp/x.txt -Variable v",
                            cwd=root), str(root))


def test_the_name_rule_reason_says_it_covers_the_shell_wherever_the_file_is(root, tmp_path):
    target = str(tmp_path / "outside" / "settings.local.json")
    reason = refused(tg.role_decide, "ceo-trio-tl", call("Bash", command="echo x > " + target), str(root))
    assert "wherever it is" in reason and "file tool" in reason and "/trio window" in reason


# -- lane N6-tail: mv sources, the cwd note, delimiters, sed scripts, New-Item -Name, shell here-documents --------------

MV_HONEST = ["mv /tmp/notes.md .", "mv /tmp/a.txt ./", "mv -f /tmp/a.txt .", "move C:/tmp/a.txt .",
             "Move-Item -Path C:/tmp/a.txt -Destination .", "Move-Item C:/tmp/a.txt .", "mv tools/a.py tools/b.py",
             "mv -t . /tmp/a.txt", "cd {work} && mv sub/helper.py ."]


@pytest.mark.parametrize("command", MV_HONEST)
def test_a_mv_destination_is_written_not_removed(root, command):
    work = root / ".worktrees" / "w1"
    (work / "sub").mkdir(parents=True, exist_ok=True)
    command = command.format(work=str(work).replace("\\", "/"))
    for tool in ("Bash", "PowerShell"):
        tg.role_decide("ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        tg.subagent_decide(call(tool, agent=W, command=command, cwd=root), str(root))
    tg.subagent_decide(call("Bash", agent=W, command=command, cwd=work), str(root))


def test_a_worker_may_move_a_file_into_a_ceo_gated_folder_it_does_not_replace(root):
    tg.subagent_decide(call("Bash", agent=W, command="mv tools/a.py skills/trio/", cwd=root), str(root))


@pytest.mark.parametrize("command", ["mv x .claude/", "mv x .claude/trio.json", "mv -t .claude x", "mv .claude/trio.json /tmp/y",
                                     "move x .claude\\", "Move-Item x .claude\\", "Move-Item -Path x -Destination .claude/",
                                     "Move-Item -Path .claude/trio.json -Destination C:/tmp/y", "mv skills/trio /tmp/t"])
def test_a_mv_into_or_out_of_a_protected_path_is_still_refused(root, command):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    for tool in ("Bash", "PowerShell"):
        refused(tg.role_decide, "ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        refused(tg.subagent_decide, call(tool, agent=W, command=command, cwd=root), str(root))


def test_a_refused_relative_name_says_how_it_was_read(root):
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="cd /tmp/s && echo x > .claude/trio.json",
                                              cwd=root), str(root))
    assert "relative" in reason and "session folder" in reason and str(root) in reason
    assert "`cd`" in reason and "full path" in reason and "scratch" in reason
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="rm -rf .", cwd=root), str(root))
    assert "session folder" in reason


def test_a_refused_full_path_has_no_relative_note(root):
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="echo x > " + p(root, ".claude/trio.json"),
                                              cwd=root), str(root))
    assert "session folder" not in reason


@pytest.mark.parametrize("command", ["cat > n.md <<'END-NOTE'\necho x > .claude/trio.json\nEND-NOTE",
                                     "cat > n.md <<END-NOTE\necho x > .claude/trio.json\nEND-NOTE\ngit status",
                                     "cat > n.md <<-'E.OF'\n\techo x > .claude/trio.json\n\tE.OF",
                                     "cat > n.md <<\"__x\"\n> CLAUDE.md\n__x"])
def test_here_document_delimiters_may_hold_a_dash_or_a_dot(root, command):
    tg.subagent_decide(call("Bash", agent=W, command=command, cwd=root), str(root))


def test_a_command_after_a_dashed_delimiter_is_read(root):
    refused(tg.subagent_decide, call("Bash", agent=W, command="cat <<END-NOTE\nx\nEND-NOTE\necho x > .claude/trio.json",
                                     cwd=root), str(root))


@pytest.mark.parametrize("command", ["sed -i 's~a/b~c~g' board/BACKLOG.md", "sed -i 's/a/b/' tools/a.py",
                                     "sed -i -e 's~a~b~' tools/a.py", "sed -ni 's/CLAUDE.md/x/p' docs/a.md",
                                     "sed -i.bak '/.claude/d' tools/a.py", "sed -i -f /tmp/script.sed tools/a.py",
                                     "sed --in-place --expression='s~a~b~' tools/a.py"])
def test_a_sed_script_is_not_read_as_a_file(root, command):
    tg.subagent_decide(call("Bash", agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["sed -i 's/a/b/' .claude/trio.json", "sed -i -e 's~a~b~' .claude/trio.json",
                                     "sed -ie 's/a/b/' .claude/trio.json", "sed -i -f /tmp/s.sed .claude/trio.json",
                                     "sed --in-place --expression=s/a/b/ .claude/trio.json",
                                     "sed -i 's/a/b/' tools/a.py .claude/trio.json"])
def test_a_sed_in_place_on_a_protected_file_is_still_refused(root, command):
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["New-Item -Path . -Name CLAUDE.md", "New-Item -Path .claude -Name trio.json -ItemType File",
                                     "ni -Path .claude -Name x.json", "New-Item -Path . -Name '.claude'",
                                     "Push-Location .claude; Set-Content trio.json x",
                                     "Push-Location .claude; New-Item -Name trio.json"])
def test_new_item_name_and_push_location_are_read(root, command):
    refused(tg.role_decide, "ceo-trio-tl", call("PowerShell", command=command, cwd=root), str(root))


def test_new_item_with_a_name_in_an_unprotected_place_passes(root):
    for command in ("New-Item -Path tools -Name a.py", "New-Item -Path C:/tmp -Name CLAUDE.md",
                    "New-Item -Name a.txt", "Push-Location tools; Set-Content a.py x"):
        tg.role_decide("ceo-trio-tl", call("PowerShell", command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["bash <<'EOF'\necho x > .claude/trio.json\nEOF",
                                     "cat <<EOF | sh\ntee .claude/settings.json\nEOF",
                                     "sh -s <<'EOF'\ncp /tmp/a .claude/x.json\nEOF",
                                     "pwsh -Command - <<'EOF'\nSet-Content .claude/trio.json x\nEOF",
                                     "bash <<EOF\nrm .claude/trio.json\nEOF"])
def test_a_here_document_fed_to_a_shell_is_read_as_commands(root, command):
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


def test_a_here_document_fed_to_a_shell_with_honest_commands_passes(root):
    tg.role_decide("ceo-trio-tl", call("Bash", command="bash <<'EOF'\necho hi > /tmp/x\ncat .claude/trio.json\nEOF",
                                       cwd=root), str(root))


# -- lane N6-fix: renames, delimiter edge cases, which shell reads a body --------------------------------------------------

@pytest.mark.parametrize("command", ["Rename-Item skills/trio trio-old", "Rename-Item -Path skills\\trio -NewName trio-old",
                                     "rni skills/trio trio-old", "ren skills\\trio trio-old", "rename skills/trio trio-old",
                                     "Rename-Item .claude old-claude", "Rename-Item CLAUDE.md OLD.md"])
def test_renaming_a_protected_folder_or_file_is_refused(root, command):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    for tool in ("Bash", "PowerShell"):
        refused(tg.role_decide, "ceo-trio-tl", call(tool, command=command, cwd=root), str(root))
        refused(tg.subagent_decide, call(tool, agent=R, command=command, cwd=root), str(root))
        refused(tg.subagent_decide, call(tool, agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["Rename-Item tools/a.py b.py", "rni docs/a.md b.md", "ren tools\\a.py b.py"])
def test_renaming_an_unprotected_file_passes(root, command):
    tg.role_decide("ceo-trio-tl", call("PowerShell", command=command, cwd=root), str(root))
    tg.subagent_decide(call("PowerShell", agent=W, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", ["echo $((1<<2)) > .claude/trio.json", "x=$((1<<2)); echo x > .claude/trio.json\ny",
                                     "echo $((x<<y))\necho x > .claude/trio.json",
                                     "cat <<\\EOF\nquoted\nEOF\necho x > .claude/trio.json",
                                     "cat <<\\END-1\nquoted\nEND-1\necho x > .claude/trio.json"])
def test_arithmetic_shifts_and_backslash_delimiters_do_not_hide_a_later_write(root, command):
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


def test_a_backslash_delimiter_still_skips_its_body(root):
    tg.subagent_decide(call("Bash", agent=W, command="cat > n.md <<\\EOF\necho x > .claude/trio.json\nEOF\n", cwd=root),
                       str(root))


def test_a_shell_elsewhere_on_the_line_does_not_make_the_body_commands(root):
    for command in ("bash -c 'echo start' ; cat > n.md <<'EOF'\nmv .claude old\nEOF",
                    "sh -c true && cat > n.md <<'EOF'\nmv .claude old\nEOF",
                    "cat > n.md <<'EOF' ; bash -c true\nmv .claude old\nEOF",
                    "echo hi | cat > n.md <<'EOF'\nmv .claude old\nEOF"):
        tg.subagent_decide(call("Bash", agent=W, command=command, cwd=root), str(root))
        tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))


def test_a_shell_fed_by_the_heredoc_or_its_pipe_still_reads_the_body(root):
    for command in ("bash <<'EOF'\nmv .claude old\nEOF", "cat <<'EOF' | bash\nmv .claude old\nEOF",
                    "cat <<EOF | tee /tmp/x | sh\nmv .claude old\nEOF", "echo a; sh <<EOF\nmv .claude old\nEOF"):
        refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


# -- who may start claude (the CEO's ruling, brief ceo-trio-20261211-4, lane N6-fix). The tests only drive the guard
# with hook JSON; none of them starts claude. -----------------------------------------------------------------------

import tempfile  # noqa: E402


@pytest.fixture
def scratch():
    """A folder outside the project's parent: the temp folder itself, not the one pytest's tmp_path lives in."""
    folder = tempfile.mkdtemp(prefix="trio-scratch-")
    yield Path(folder)
    import shutil
    shutil.rmtree(folder, ignore_errors=True)


CLAUDE_FORMS = ["claude", "claude -p 'hi'", "claude -p hi --max-budget-usd 1", "claude.exe -p hi",
                "/usr/local/bin/claude -p hi", "C:\\Users\\x\\.local\\bin\\claude.exe -p hi",
                "'C:/Program Files/claude/claude.exe' -p hi", "npx @anthropic-ai/claude-code -p hi",
                "npx -y @anthropic-ai/claude-code@latest -p hi", "pnpm dlx @anthropic-ai/claude-code",
                "bash -c 'claude -p hi'", "sh -c \"cd /tmp && claude -p hi\"", "cmd /c claude -p hi",
                "cmd /c \"claude -p hi\"", "pwsh -c claude", "pwsh -Command 'claude -p hi'", "powershell -c claude -p hi",
                "FOO=1 claude -p hi", "env X=1 claude -p hi", "cd /tmp; claude -p hi", "echo a && claude", "echo | claude",
                "& claude -p hi", "& 'C:\\bin\\claude.exe' -p hi", "Start-Process claude", "Start-Process -FilePath claude.exe",
                "Start-Process claude -ArgumentList '-p','hi'", "saps claude", "start claude -p hi", "bash <<'EOF'\nclaude -p hi\nEOF"]


@pytest.mark.parametrize("command", CLAUDE_FORMS)
def test_a_worker_or_a_reviewer_or_any_sub_agent_never_starts_claude(root, command):
    for agent in (W, R, "general-purpose", "made-up-type"):
        for tool in ("Bash", "PowerShell"):
            reason = refused(tg.subagent_decide, call(tool, agent=agent, command=command, cwd=root), str(root))
            assert "ruling on Claude starts" in reason and "never start claude" in reason


def test_a_sub_agent_start_is_refused_even_with_the_cap_and_a_scratch_folder(root, scratch):
    command = "cd %s && claude -p hi --max-budget-usd 1" % str(scratch).replace("\\", "/")
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=scratch), str(root))
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W] = {}
    put_config(root, cfg)  # whatever the entry says
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=scratch), str(root))


@pytest.mark.parametrize("command", CLAUDE_FORMS)
def test_the_cto_and_the_architect_never_start_claude(root, scratch, command):
    for role in ("ceo-trio-cto", "ceo-trio-architect"):
        reason = refused(tg.role_decide, role, call("Bash", command=command, cwd=scratch), str(root))
        assert "ruling on Claude starts" in reason
    refused(tg.role_decide, "ceo-trio-cto",
            call("Bash", command="claude -p hi --max-budget-usd 2", cwd=scratch), str(root))


def sc(scratch):
    return str(scratch).replace("\\", "/")


def test_the_tl_may_start_the_capped_form_in_a_scratch_fixture(root, scratch):
    for command in ("claude -p 'hi' --max-budget-usd 1", "claude --max-budget-usd 0.5 -p hi",
                    "claude --print --max-budget-usd=2 hi", "claude.exe -p hi --max-budget-usd 1.25",
                    "cd %s && claude -p hi --max-budget-usd 1" % sc(scratch),
                    "cd /nowhere; cd %s; claude -p hi --max-budget-usd 1" % sc(scratch),
                    "bash -c 'cd %s && claude -p hi --max-budget-usd 1'" % sc(scratch),
                    "cd %s && claude -p hi --max-budget-usd 1 --add-dir %s" % (sc(scratch), sc(scratch))):
        tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=scratch), str(root))
    tg.role_decide("ceo-trio-tl", call("Bash", command="cd %s && claude -p hi --max-budget-usd 1" % sc(scratch),
                                       cwd=root), str(root))  # the window sits in the project; the cd moves it out
    tg.role_decide("ceo-trio-tl", call("PowerShell", command="Set-Location %s; & claude -p hi --max-budget-usd 1"
                                       % sc(scratch), cwd=root), str(root))


@pytest.mark.parametrize("command", ["claude", "claude -p hi", "claude --max-budget-usd 1", "claude hi --max-budget-usd 1",
                                     "claude -p hi --max-budget-usd 0", "claude -p hi --max-budget-usd -3",
                                     "claude -p hi --max-budget-usd abc", "claude -p hi --max-budget-usd inf",
                                     "claude -p hi --max-budget-usd", "claude --version", "claude mcp list"])
def test_the_tl_may_not_start_claude_without_the_cap(root, scratch, command):
    reason = refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=scratch), str(root))
    assert "max-budget-usd" in reason and "ruling on Claude starts" in reason


def test_the_tl_may_not_start_claude_outside_a_scratch_fixture(root, scratch, tmp_path):
    capped = "claude -p hi --max-budget-usd 1"
    sibling = tmp_path / "sibling"
    sibling.mkdir()
    inside = root / "tools"
    inside.mkdir()
    worktree = root / ".worktrees" / "w1"
    worktree.mkdir(parents=True)
    for folder in (root, inside, worktree, tmp_path, sibling, tmp_path.parent):
        reason = refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=capped, cwd=folder), str(root))
        assert "scratch fixture" in reason and "ruling on Claude starts" in reason
    for command in ("cd %s && %s" % (str(root).replace("\\", "/"), capped), "cd %s && %s" % (str(tmp_path).replace("\\", "/"), capped),
                    "pushd %s; %s" % (str(sibling).replace("\\", "/"), capped),
                    "cd %s && cd %s && %s" % (sc(scratch), str(root).replace("\\", "/"), capped),
                    "cd $WORK && " + capped, "cd && " + capped, "cd ~ && " + capped, "cd - && " + capped):
        refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=scratch), str(root))
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command="cd tools && " + capped, cwd=root), str(root))
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=capped), str(root))  # no cwd: cannot prove it
    refused(tg.role_decide, "ceo-trio-tl", call("PowerShell", command="Set-Location %s; & %s"
                                                % (str(root).replace("\\", "/"), capped), cwd=scratch), str(root))


def test_the_scratch_definition_is_outside_the_parent_and_not_above_it(root, tmp_path, scratch):
    assert tg.is_scratch(str(scratch), str(root))
    assert not tg.is_scratch(str(root), str(root))
    assert not tg.is_scratch(str(root / "a" / "b"), str(root))
    assert not tg.is_scratch(str(tmp_path), str(root))            # the project's parent
    assert not tg.is_scratch(str(tmp_path / "sibling"), str(root))  # inside the parent
    assert not tg.is_scratch(str(tmp_path.parent), str(root))      # above the parent: it contains the project
    assert not tg.is_scratch(os.path.splitdrive(str(root))[0] + os.sep, str(root))   # a drive root


def test_the_tl_may_not_add_the_project_to_the_capped_start(root, scratch):
    base = "cd %s && claude -p hi --max-budget-usd 1 " % sc(scratch)
    rootp = str(root).replace("\\", "/")
    for extra in ("--add-dir " + rootp, "--add-dir=" + rootp, "--add-dir %s/tools" % rootp,
                  "--add-dir %s --add-dir %s" % (sc(scratch), rootp), "--add-dir %s %s" % (sc(scratch), rootp),
                  "--add-dir " + str(root.parent).replace("\\", "/"), "--add-dir $PROJECT", "--add-dir ~/x"):
        reason = refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=base + extra, cwd=scratch), str(root))
        assert "--add-dir" in reason and "ruling on Claude starts" in reason


def test_start_process_is_not_the_tls_form_and_is_refused_for_every_role(root, scratch):
    capped = "Start-Process claude -ArgumentList '-p','hi','--max-budget-usd','1' -WorkingDirectory %s" % sc(scratch)
    for role in ("ceo-trio-cto", "ceo-trio-architect", "ceo-trio-tl"):
        refused(tg.role_decide, role, call("PowerShell", command=capped, cwd=scratch), str(root))


HONEST_CLAUDE_WORDS = ["cat CLAUDE.md", "ls .claude", "ls -la .claude/skills", "cat .claude/trio.json", "cd .claude && ls",
                       "ls ~/.claude", "ls ~/.claude/projects", "cat /home/x/.claude/settings.json", "type CLAUDE.md",
                       "Get-Content .claude\\trio.json", "cp CLAUDE.md /tmp/c.md", "ls C:/Users/x/.claude",
                       "cd ~/.claude/projects/p && ls", "cat docs/claude-notes.md", "git diff -- skills/claude-x",
                       "cat docs/CLAUDE.md.bak", "ls /home/x/claude/projects", "cat C:\\x\\claude\\a.txt",
                       "echo claude_x claude-foo claudeish xclaude claude.md", "git log --oneline -3"]
# the accepted price of the raw-text rule: any match of the word, even in a command that only mentions it
HONEST_MENTIONS_REFUSED = ["git log --grep claude", "git log --grep=claude --oneline", "echo claude", "which claude",
                           "git log --format=%s --grep 'claude starts'", "command -v claude", "where claude",
                           "grep -r claude docs", "Select-String claude docs\\a.md", "python -m pytest tools -k claude",
                           "bash -c 'echo claude'", "Write-Output claude", "cat ~/.claude/claude", "ls /usr/bin/claude",
                           "npm view @anthropic-ai/claude-code version",
                           "npm ls @anthropic-ai/claude-code", "npm install -g @anthropic-ai/claude-code",
                           "cat > n.md <<'EOF'\nclaude -p hi\nEOF", "cat <<EOF | wc -l\nclaude\nEOF",
                           "echo 'the claude session'", "echo \"claude\""]


@pytest.mark.parametrize("command", HONEST_CLAUDE_WORDS)
def test_words_that_only_contain_claude_pass_for_every_caller(root, command):
    for tool in ("Bash", "PowerShell"):
        for role in ("ceo-trio-cto", "ceo-trio-architect", "ceo-trio-tl"):
            tg.role_decide(role, call(tool, command=command, cwd=root), str(root))
        for agent in (W, R, "general-purpose"):
            tg.subagent_decide(call(tool, agent=agent, command=command, cwd=root), str(root))


@pytest.mark.parametrize("command", HONEST_MENTIONS_REFUSED)
def test_a_command_that_only_mentions_the_word_is_refused_and_told_to_rephrase(root, command):
    for agent in (W, R):
        reason = refused(tg.subagent_decide, call("Bash", agent=agent, command=command, cwd=root), str(root))
        assert "rephrase" in reason and "ruling on Claude starts" in reason
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))
    refused(tg.role_decide, "ceo-trio-cto", call("Bash", command=command, cwd=root), str(root))


WRAPPERS_IN_FRONT = ["timeout 600", "timeout -s KILL 30", "timeout --kill-after=5 60s", "stdbuf -oL", "stdbuf -o L -e0", "nice",
                     "nice -n 10", "winpty", "env X=1", "env X=1 Y=2", "xargs", "xargs -n1", "time", "sudo", "nohup",
                     "timeout 600 stdbuf -oL nice -n5", "command", "exec"]


@pytest.mark.parametrize("wrapper", WRAPPERS_IN_FRONT)
def test_a_wrapper_in_front_does_not_hide_a_claude_start(root, scratch, wrapper):
    for command in (wrapper + " claude -p hi", wrapper + " claude.exe -p hi --max-budget-usd 1",
                    wrapper + " /usr/bin/claude -p hi", wrapper + " npx @anthropic-ai/claude-code -p hi"):
        for agent in (W, R, "general-purpose"):
            refused(tg.subagent_decide, call("Bash", agent=agent, command=command, cwd=scratch), str(root))
        for role in ("ceo-trio-cto", "ceo-trio-architect"):
            refused(tg.role_decide, role, call("Bash", command=command, cwd=scratch), str(root))
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=wrapper + " claude -p hi", cwd=scratch), str(root))
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=wrapper + " claude hi --max-budget-usd 1", cwd=scratch),
            str(root))
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=wrapper + " claude -p hi --max-budget-usd 1", cwd=root),
            str(root))


@pytest.mark.parametrize("wrapper", ["timeout 600", "stdbuf -oL", "nice -n 5", "winpty", "env X=1", "time", "xargs",
                                     "timeout 600 stdbuf -oL"])
def test_the_tl_may_start_the_capped_form_behind_a_wrapper(root, scratch, wrapper):
    tg.role_decide("ceo-trio-tl", call("Bash", command=wrapper + " claude -p hi --max-budget-usd 1", cwd=scratch),
                   str(root))
    tg.role_decide("ceo-trio-tl", call("Bash", command="cd %s && %s claude -p hi --max-budget-usd 1" % (sc(scratch), wrapper),
                                       cwd=root), str(root))


def test_a_whole_number_budget_before_a_redirect_is_read(root, scratch):
    for command in ("claude -p hi --max-budget-usd 1 < /dev/null", "claude -p hi --max-budget-usd 2 > /tmp/out.txt",
                    "claude -p hi --max-budget-usd 3 2>&1", "claude -p hi --max-budget-usd 1 >> /tmp/o 2>/dev/null",
                    "claude --max-budget-usd 1 -p hi 1<&0", "claude -p hi --max-budget-usd 5 | tee /tmp/o"):
        tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=scratch), str(root))
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command="claude -p hi --max-budget-usd 0 < /dev/null", cwd=scratch),
            str(root))


def test_a_descriptor_glued_to_the_operator_is_still_not_an_argument(root):
    out = tg._simple_commands("cat x 2>/dev/null; echo 3 > f; ls 1>&2")
    assert out == [("cat", ["x"]), ("echo", ["3"]), ("ls", [])]


@pytest.mark.parametrize("command", ["timeout 60 git push origin main", "timeout -s KILL 60 git push origin main",
                                     "nice -n 5 git push --force origin HEAD", "stdbuf -oL git push origin main",
                                     "winpty git push origin main", "xargs git push origin main",
                                     "env X=1 timeout 5 git -C x push origin main"])
def test_git_push_is_read_through_a_wrapper(root, command):
    for agent in (W, "general-purpose"):
        refused(tg.subagent_decide, call("Bash", agent=agent, command=command, cwd=root), str(root))


def test_an_allowed_push_behind_a_wrapper_still_passes(root):
    tg.subagent_decide(call("Bash", agent=W, command="timeout 60 git push origin issue/x", cwd=root), str(root))
    tg.subagent_decide(call("Bash", agent=W, command="timeout 60 git status", cwd=root), str(root))


def test_other_refusals_are_read_through_a_wrapper(root):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    for command in ("timeout 30 rm -rf skills/trio", "timeout 60 git merge x", "nice python tools/merge.py b",
                    "timeout 5 tee .claude/settings.json"):
        refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))
        refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))


def test_npm_views_are_not_starts_but_runners_are(root, scratch):
    for command in ("npx @anthropic-ai/claude-code -p hi", "npx -y @anthropic-ai/claude-code@latest", "bunx @anthropic-ai/claude-code",
                    "pnpm dlx @anthropic-ai/claude-code", "npm exec @anthropic-ai/claude-code -- -p hi",
                    "yarn dlx @anthropic-ai/claude-code", "bun x @anthropic-ai/claude-code"):
        refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=scratch), str(root))
        refused(tg.role_decide, "ceo-trio-cto", call("Bash", command=command, cwd=scratch), str(root))


def test_an_open_arithmetic_hides_a_here_document_but_a_closed_one_does_not(root):
    refused(tg.subagent_decide, call("Bash", agent=W, command="x=$((1+2)); cat <<EOF\nq\nEOF\necho x > .claude/trio.json",
                                     cwd=root), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, command="echo $((1+2)) && cat <<'EOF' > .claude/trio.json\nx\nEOF",
                                     cwd=root), str(root))
    tg.subagent_decide(call("Bash", agent=W, command="echo $((1+2)) && cat > n.md <<'EOF'\necho x > .claude/trio.json\nEOF",
                            cwd=root), str(root))


@pytest.mark.parametrize("command", ["cmd /c ren skills\\trio old", "cmd /c del .claude\\trio.json",
                                     "cmd /c echo x > .claude\\trio.json", "pwsh -c Set-Content .claude/trio.json x",
                                     "powershell -Command Remove-Item .claude/trio.json"])
def test_the_write_scan_reads_an_unquoted_shell_command(root, command):
    cfg = json.loads(json.dumps(CONFIG))
    cfg["sub_agents"][W]["no_write"] = ["governing", "ceo_gated"]
    put_config(root, cfg)
    refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=root), str(root))
    refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


def test_the_refusal_does_not_cite_i6_for_a_claude_start(root):
    reason = refused(tg.subagent_decide, call("Bash", agent=W, command="claude -p hi", cwd=root), str(root))
    assert "(I6)" not in reason


def test_the_hook_main_refuses_a_start_end_to_end(root):
    hook = json.dumps(call("Bash", agent=W, command="claude -p hi", cwd=root))
    out, err = io.StringIO(), io.StringIO()
    assert tg.main(["subagent"], hook, {"CLAUDE_PROJECT_DIR": str(root)}, out, err) == 0
    decision = json.loads(out.getvalue())["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny" and "ruling on Claude starts" in decision["permissionDecisionReason"]


# -- the raw-text rule (the CTO's ruling /cto/31): every form from both reviews, for every role --------------------------

RAW_FORMS = [
    "Start-Process wt -ArgumentList 'claude'", "Start-Process pwsh -ArgumentList '-NoExit','-Command','claude'",
    "Start-Process cmd -ArgumentList '/c','claude -p hi'", "Start-Process -FilePath powershell -ArgumentList '-c claude'",
    "Start-Process -FilePath claude.exe", "saps wt -ArgumentList claude", "Start-Process claude",
    "npx.cmd @anthropic-ai/claude-code -p hi", "npm.cmd exec @anthropic-ai/claude-code", "pnpm.cmd dlx @anthropic-ai/claude-code",
    "npx --yes @anthropic-ai/claude-code@latest", "out=`claude -p hi`", "echo `claude -p hi`", "x=$(claude -p hi)",
    "{claude -p hi}", "& {claude -p hi}", "$sb = {claude -p hi}; & $sb", "(claude -p hi)", "if true; then claude; fi",
    "'claude' -p hi", "\"claude\" -p hi", "& \"claude\" -p hi", "Invoke-Expression 'claude -p hi'", "iex \"claude\"",
    "pwsh -NoProfile -Command \"claude -p hi\"", "powershell -c {claude}", "cmd /c \"claude -p hi\"", "cmd /c claude",
    "bash -lc 'claude -p hi'", "wt claude", "wt.exe -d . claude", "start /b claude", "/usr/bin/claude -p hi",
    "C:\\Users\\x\\bin\\claude.exe -p hi", "C:/x/claude.cmd -p hi", "claude.ps1 -p hi", 
    "env -i claude -p hi", "find . -exec claude {} \\;", "echo hi | claude -p", "claude\n", "echo a\nclaude -p hi\n",
    "x=claude; $x -p hi", "python -c \"import os; os.system('claude -p hi')\"",
    "cat > run.sh <<'EOF'\nclaude -p hi\nEOF", "git log --grep=claude",
]


@pytest.mark.parametrize("command", RAW_FORMS)
def test_every_form_that_names_claude_is_refused_for_every_role_and_agent(root, scratch, command):
    for tool in ("Bash", "PowerShell"):
        for role in ("ceo-trio-cto", "ceo-trio-architect"):
            reason = refused(tg.role_decide, role, call(tool, command=command, cwd=scratch), str(root))
            assert "ruling on Claude starts" in reason
        for agent in (W, R, "general-purpose", "made-up-type"):
            reason = refused(tg.subagent_decide, call(tool, agent=agent, command=command, cwd=scratch), str(root))
            assert "ruling on Claude starts" in reason


@pytest.mark.parametrize("command", RAW_FORMS)
def test_the_tl_is_refused_every_form_that_is_not_the_one_plain_start(root, scratch, command):
    refused(tg.role_decide, "ceo-trio-tl", call("PowerShell", command=command, cwd=scratch), str(root))


@pytest.mark.parametrize("command", ["{claude -p hi --max-budget-usd 1}", "out=`claude -p hi --max-budget-usd 1`",
                                     "Start-Process claude -ArgumentList '-p','hi','--max-budget-usd','1'",
                                     "npx.cmd @anthropic-ai/claude-code -p hi --max-budget-usd 1",
                                     "Invoke-Expression 'claude -p hi --max-budget-usd 1'",
                                     "claude -p 'ask claude' --max-budget-usd 1",
                                     "claude -p hi --max-budget-usd 1 && claude -p again --max-budget-usd 1",
                                     "claude -p hi --max-budget-usd 1; echo claude", "echo claude; claude -p hi --max-budget-usd 1",
                                     "claude -p hi --max-budget-usd 1 --append-system-prompt claude",
                                     "bash -c 'claude -p hi --max-budget-usd 1' && claude -p x --max-budget-usd 1"])
def test_the_tl_passes_only_when_the_raw_match_is_the_one_parsed_start(root, scratch, command):
    reason = refused(tg.role_decide, "ceo-trio-tl", call("Bash", command=command, cwd=scratch), str(root))
    assert "ruling on Claude starts" in reason


def test_the_tls_one_plain_start_still_passes_and_may_skip_permissions(root, scratch):
    for command in ("claude -p hi --max-budget-usd 1", "timeout 600 claude -p hi --max-budget-usd 1",
                    "claude -p hi --max-budget-usd 1 --dangerously-skip-permissions",
                    "claude --dangerously-skip-permissions -p hi --max-budget-usd 2 --model x < /dev/null",
                    "cd %s && env X=1 claude -p hi --max-budget-usd 1 2>&1 | tee /tmp/o" % sc(scratch)):
        tg.role_decide("ceo-trio-tl", call("Bash", command=command, cwd=scratch), str(root))


@pytest.mark.parametrize("text,expect", [
    ("claude", True), ("/usr/bin/claude", True), ("C:\\x\\claude.exe", True), ("{claude", True), ("`claude", True),
    ("'claude'", True), ('"-Command claude"', True), ("claude.cmd", True), ("claude.bat", True), ("a claude b", True),
    ("(claude)", True), ("=claude", True), (";claude", True), ("claude\n", True), ("x/claude", True),
    ("CLAUDE.md", False), (".claude/x", False), ("~/.claude/projects", False), ("claude-foo", False),
    ("claude_x", False), ("xclaude", False), ("1claude", False), ("claudeish", False), ("claude.md", False),
    ("claude/x", False), ("claude\\x", False), ("/home/claude/x", False), ("claude.exe.bak", False),
    ("claude.exe/x", False), ("my-claude", False), ("my_claude", False), ("a.claude", False),
    ("@anthropic-ai/claude-code", True), ("npx @anthropic-ai/claude-code@latest", True),
    ("claude-code", False), ("x-claude-code-y", False), ("https://claude.com/claude-code", False),
    ("CLAUDE", False), ("Claude", False), ("Claude.EXE", False), ("claude.BAT", False), ("Co-Authored-By: Claude Opus", False),
])
def test_the_raw_pattern(text, expect):
    assert bool(tg._claude_matches(text)) is expect


def test_echo_git_push_is_no_push_but_a_wrapped_one_still_is(root):
    for command in ("echo git push origin main", "printf 'git push origin main'", "grep 'git push' docs/a.md",
                    "cat docs/git push.md", "man git push"):
        tg.subagent_decide(call("Bash", agent=W, command=command, cwd=root), str(root))
    for command in ("xargs git push origin main", "parallel git push origin main", "timeout 5 git push origin main"):
        refused(tg.subagent_decide, call("Bash", agent=W, command=command, cwd=root), str(root))


# -- prose is not a start: the commit trailer and PR footer the standard requires (the CTO's ruling /cto/33) ------------

EVERY_CALLER = [("role", "ceo-trio-tl"), ("role", "ceo-trio-cto"), ("role", "ceo-trio-architect"), ("agent", W),
                ("agent", R), ("agent", "made-up-type")]
TRAILER = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
PROSE_PASSES = [
    'git commit -m "Change the guard\n\n%s"' % TRAILER,
    "git commit -m 'Change the guard' -m '%s'" % TRAILER,
    "git commit -q -F - <<'EOF'\nChange the guard\n\n%s\nEOF" % TRAILER,
    'git commit -m "$(cat <<\'EOF\'\nChange the guard\n\n%s\nEOF\n)"' % TRAILER,
    'gh pr create --title t --body "Notes\n\n\U0001F916 Generated with [Claude Code](https://claude.com/claude-code)"',
    'git commit -m "Document how Claude Code starts sessions"', 'echo "Claude Code is a tool"',
    "echo Claude", "echo CLAUDE", "cat CLAUDE.md", "ls .claude",
]
STILL_REFUSED = ["claude -p hi", "echo claude", "npx @anthropic-ai/claude-code", "npx @anthropic-ai/claude-code -p hi",
                 "Start-Process pwsh -ArgumentList '-Command','claude'", "git commit -m x && claude -p hi",
                 "timeout 600 claude -p hi"]


def _call_as(kind, name, command, root, scratch):
    if kind == "role":
        return tg.role_decide, (name, call("Bash", command=command, cwd=scratch), str(root))
    return tg.subagent_decide, (call("Bash", agent=name, command=command, cwd=scratch), str(root))


@pytest.mark.parametrize("command", PROSE_PASSES)
def test_prose_and_trailers_that_say_claude_in_capitals_pass_for_every_caller(root, scratch, command):
    for kind, name in EVERY_CALLER:
        if name == R and command.startswith(("git commit",)):
            continue  # the reviewer never commits (its own rule); the claude rule is what is under test
        fn, args = _call_as(kind, name, command, root, scratch)
        fn(*args)


@pytest.mark.parametrize("command", STILL_REFUSED)
def test_a_lowercase_start_is_still_refused_for_every_caller(root, scratch, command):
    for kind, name in EVERY_CALLER:
        fn, args = _call_as(kind, name, command, root, scratch)
        if name == "ceo-trio-tl" or kind == "agent" or "cto" in name or "architect" in name:
            refused(fn, *args)


def test_the_reviewer_may_name_claude_in_prose_but_not_commit(root, scratch):
    reason = refused(tg.subagent_decide, call("Bash", agent=R, command='git commit -m "%s"' % TRAILER, cwd=scratch),
                     str(root))
    assert "commit" in reason and "ruling on Claude starts" not in reason


def test_a_capitalised_start_passes_the_scanner_a_named_limit(root, scratch):
    tg.subagent_decide(call("Bash", agent=W, command="Claude -p hi", cwd=scratch), str(root))
