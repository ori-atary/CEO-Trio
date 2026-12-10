"""Tests for tools/trio_paths.py (brief ceo-trio-20261211-1, lane A1)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import trio_paths as tp  # noqa: E402

REAL_CONFIG = TOOLS.parent / ".claude" / "trio.json"
CONFIG = {
    "paths": {
        "code": ["skills/**/*.py", "install.ps1", "tools/**"],
        "docs": ["README.md", "NOTICE", "docs/**", "board/**"],
        "ceo_gated": ["skills/trio/STANDARD.md", "skills/*/SKILL.md", "CLAUDE.md", "LICENSE"],
        "governing": [".claude/**"],
    }
}


@pytest.mark.parametrize("path,expected", [
    # governing: hit, deep hit, case and separator, near miss
    (".claude/trio.json", "governing"),
    (".claude/a/b/c.md", "governing"),
    (".CLAUDE/trio.json", "governing"),
    (".claude\\settings.json", "governing"),
    ("claude/trio.json", "code"),
    (".claudex/trio.json", "code"),
    # ceo_gated: each pattern, near misses
    ("skills/trio/STANDARD.md", "ceo_gated"),
    ("skills/trio/standard.md", "ceo_gated"),
    ("skills/trio/OTHER.md", "code"),
    ("skills/trio/SKILL.md", "ceo_gated"),
    ("skills/a/b/SKILL.md", "code"),
    ("skills/SKILL.md", "code"),
    ("CLAUDE.md", "ceo_gated"),
    ("docs/CLAUDE.md", "docs"),
    ("LICENSE", "ceo_gated"),
    ("LICENSE.txt", "code"),
    # code
    ("skills/x.py", "code"),
    ("skills/a/b/c.py", "code"),
    ("skills/x.txt", "code"),
    ("install.ps1", "code"),
    ("install.ps2", "code"),
    ("tools/trio_paths.py", "code"),
    ("tools/a/b/c.txt", "code"),
    ("toolsx/a.txt", "code"),
    # docs
    ("README.md", "docs"),
    ("README.mdx", "code"),
    ("NOTICE", "docs"),
    ("docs/a/b.md", "docs"),
    ("board/x.md", "docs"),
    ("board/a/b/c.md", "docs"),
    ("boardx/x.md", "code"),
    # in no list
    ("unlisted/file.bin", "code"),
    ("x", "code"),
    (".", "code"),
    # worktree prefix is stripped
    (".worktrees/x/.claude/trio.json", "governing"),
    (".WORKTREES/x/.claude/trio.json", "governing"),
    (".worktrees/x/skills/trio/SKILL.md", "ceo_gated"),
    (".worktrees/x/board/y.md", "docs"),
    (".worktrees/x/.worktrees/y/.claude/z", "governing"),
    (".worktrees/x", "code"),
])
def test_classify(path, expected):
    assert tp.classify(path, CONFIG) == expected


def test_most_protective_class_wins():
    config = {"paths": {k: ["a/**"] for k in tp.CLASSES}}
    assert tp.classify("a/b", config) == "governing"
    config["paths"]["governing"] = []
    assert tp.classify("a/b", config) == "ceo_gated"
    config["paths"]["ceo_gated"] = []
    assert tp.classify("a/b", config) == "code"
    config["paths"]["code"] = []
    assert tp.classify("a/b", config) == "docs"


def test_todays_config_parses_and_classifies():
    config = tp.load_config(REAL_CONFIG)
    for name, patterns in config["paths"].items():
        for pattern in patterns:
            hit = pattern.replace("**", "d/e").replace("*", "x")
            expected = name
            if name == "code" and pattern == "skills/**/*.py":
                hit = "skills/d/e/f.py"
            assert tp.classify(hit, config) == expected, (name, pattern, hit)
            near = "zz/" + hit
            assert tp.classify(near, config) == "code", near


# -- parsing ---------------------------------------------------------------

def _bad(text):
    with pytest.raises(tp.ConfigError):
        tp.parse_config(text)


def test_parse_good():
    assert tp.parse_config(json.dumps(CONFIG))["paths"]["governing"] == [".claude/**"]


@pytest.mark.parametrize("text", [
    "", "not json", "[]", "null", "{}", '{"paths": null}', '{"paths": []}', '{"paths": "x"}',
    json.dumps({"paths": {k: v for k, v in CONFIG["paths"].items() if k != "governing"}}),
    json.dumps({"paths": {**CONFIG["paths"], "docs": "docs/**"}}),
    json.dumps({"paths": {**CONFIG["paths"], "code": [1]}}),
    json.dumps({"paths": {**CONFIG["paths"], "code": [""]}}),
    json.dumps({"paths": {**CONFIG["paths"], "code": None}}),
])
def test_parse_bad(text):
    _bad(text)


def test_parse_none_raises_config_error():
    _bad(None)


def test_load_missing_file(tmp_path):
    with pytest.raises(tp.ConfigError):
        tp.load_config(tmp_path / "nope.json")


def test_load_file(tmp_path):
    f = tmp_path / "c.json"
    f.write_text(json.dumps(CONFIG), encoding="utf-8")
    assert tp.load_config(f) == CONFIG


# -- to_repo_relative --------------------------------------------------------

@pytest.fixture
def root(tmp_path):
    r = tmp_path / "repo"
    (r / "sub").mkdir(parents=True)
    (tmp_path / "outside").mkdir()
    return r


def test_relative_inputs(root):
    assert tp.to_repo_relative("a/b.py", root) == "a/b.py"
    assert tp.to_repo_relative("a\\b.py", root) == "a/b.py"
    assert tp.to_repo_relative("./a//b.py", root) == "a/b.py"
    assert tp.to_repo_relative("sub/../a.py", root) == "a.py"
    assert tp.to_repo_relative(".", root) == "."
    assert tp.to_repo_relative("sub/..", root) == "."


def test_absolute_inside(root):
    assert tp.to_repo_relative(str(root / "sub" / "f.py"), root) == "sub/f.py"
    assert tp.to_repo_relative(str(root), root) == "."


def test_absolute_outside_and_escape(root):
    assert tp.to_repo_relative(str(root.parent / "outside" / "f"), root) is None
    assert tp.to_repo_relative("../outside/f", root) is None
    assert tp.to_repo_relative("sub/../../f", root) is None
    assert tp.to_repo_relative("..\\f", root) is None
    # a sibling sharing the root's name as a prefix is outside
    (root.parent / "repo2").mkdir()
    assert tp.to_repo_relative(str(root.parent / "repo2" / "f"), root) is None


def test_worktree_target_end_to_end(root):
    rel = tp.to_repo_relative(str(root / ".worktrees" / "x" / ".claude" / "trio.json"), root)
    assert rel == ".worktrees/x/.claude/trio.json"
    assert tp.classify(rel, CONFIG) == "governing"


@pytest.mark.skipif(os.name != "nt", reason="Windows case and name rules")
def test_windows_case_and_trailing_dot(root):
    assert tp.to_repo_relative(str(root).upper() + "\\SUB\\F.PY", root).lower() == "sub/f.py"
    rel = tp.to_repo_relative(".claude/trio.json. ", root)
    assert tp.classify(rel, CONFIG) == "governing"


def _link(target, link):
    """Directory symlink, or a junction on Windows when symlinks are not permitted."""
    try:
        os.symlink(target, link, target_is_directory=True)
    except (OSError, NotImplementedError):
        if os.name != "nt":
            pytest.skip("symlinks not permitted here")
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                       check=True, capture_output=True, timeout=60)


def test_link_cannot_disguise(root, tmp_path):
    _link(root / "sub", root / "link")
    assert tp.to_repo_relative("link/f.py", root) == "sub/f.py"
    _link(tmp_path / "outside", root / "esc")
    assert tp.to_repo_relative("esc/f.py", root) is None
    (root / ".claude").mkdir()
    _link(root / ".claude", root / "innocent")
    rel = tp.to_repo_relative("innocent/trio.json", root)
    assert tp.classify(rel, CONFIG) == "governing"


# -- importing under -I --------------------------------------------------------

def test_import_under_isolated_mode():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import trio_paths; "
            "print(trio_paths.classify('.claude/x', {'paths': {'governing': ['.claude/**'], "
            "'ceo_gated': [], 'code': [], 'docs': []}}))")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(TOOLS)],
                         capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "governing", out.stderr


def test_isolated_mode_without_caller_path_fails():
    out = subprocess.run([sys.executable, "-I", "-c", "import trio_paths"],
                         capture_output=True, text=True, cwd=str(TOOLS), timeout=60)
    assert out.returncode != 0
