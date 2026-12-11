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
    (".", "governing"),
    # git names are classed literally: a worktree prefix is not stripped
    (".worktrees/x/docs/payload.py", "governing"),
    (".worktrees/x/board/reviews/fake.md", "governing"),
    (".worktrees/x/README.md", "governing"),
    (".worktrees/x/.claude/trio.json", "governing"),
    (".claude", "code"),
    (".worktrees/x", "governing"),
])
def test_classify(path, expected):
    assert tp.classify(path, CONFIG) == expected


@pytest.mark.parametrize("bad", ["docs/../.claude/settings.json", "docs\\..\\.claude\\x", "..", "a/.."])
def test_classify_dotdot_raises(bad):
    with pytest.raises(tp.PathError):
        tp.classify(bad, CONFIG)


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
    nested = {p[3:] for patterns in config["paths"].values() for p in patterns if p.startswith("**/")}
    for name, patterns in config["paths"].items():
        for pattern in patterns:
            hit = pattern.replace("**", "d/e").replace("*", "x")
            expected = name
            if name == "code" and pattern == "skills/**/*.py":
                hit = "skills/d/e/f.py"
            assert tp.classify(hit, config) == expected, (name, pattern, hit)
            if pattern in nested or pattern.startswith(("**/", ".git/")):
                continue  # a top-level pattern the config also lists at any depth: `zz/` keeps its class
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


@pytest.mark.parametrize("pattern", [
    ".claude\\**", "/.claude/**", "docs/", "/", "a//b", "./docs/**", "docs/./x", "../x", "a/../b", ".", "..",
])
def test_parse_bad_pattern(pattern):
    _bad(json.dumps({"paths": {**CONFIG["paths"], "governing": [pattern]}}))


def test_load_file_with_bom(tmp_path):
    f = tmp_path / "c.json"
    f.write_bytes(b"\xef\xbb\xbf" + json.dumps(CONFIG).encode())
    assert tp.load_config(f) == CONFIG


def test_errors_are_value_errors():
    assert issubclass(tp.ConfigError, ValueError) and issubclass(tp.PathError, ValueError)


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
    (r / ".git").mkdir()
    (tmp_path / "outside").mkdir()
    return r


def _abs(root, tail):
    return str(root) + os.sep + tail


def test_inputs_with_odd_separators(root):
    assert tp.to_repo_relative(_abs(root, "a/b.py"), root) == "a/b.py"
    assert tp.to_repo_relative(_abs(root, "a\\b.py"), root) == "a/b.py"
    assert tp.to_repo_relative(_abs(root, "./a//b.py"), root) == "a/b.py"
    assert tp.to_repo_relative(_abs(root, "sub/../a.py"), root) == "a.py"
    assert tp.to_repo_relative(_abs(root, "sub/.."), root) == "."


def test_absolute_inside(root):
    assert tp.to_repo_relative(str(root / "sub" / "f.py"), root) == "sub/f.py"
    assert tp.to_repo_relative(str(root), root) == "."


def test_absolute_outside_and_escape(root):
    assert tp.to_repo_relative(str(root.parent / "outside" / "f"), root) is None
    assert tp.to_repo_relative(_abs(root, "../outside/f"), root) is None
    assert tp.to_repo_relative(_abs(root, "sub/../../f"), root) is None
    assert tp.to_repo_relative(_abs(root, "..\\f"), root) is None
    # a sibling sharing the root's name as a prefix is outside
    (root.parent / "repo2").mkdir()
    assert tp.to_repo_relative(str(root.parent / "repo2" / "f"), root) is None


@pytest.mark.parametrize("bad", ["a/b.py", ".claude/trio.json", "../x", ".", "", "~/x", "~", "~\\x", None, 5, b"/x"])
def test_non_absolute_or_non_string_raises(root, bad):
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(bad, root)


def test_classify_non_string_raises():
    for bad in (None, 5, b"x"):
        with pytest.raises(tp.PathError):
            tp.classify(bad, CONFIG)


@pytest.mark.skipif(os.name != "nt", reason="Windows path forms")
class TestWindowsForms:
    def _gov(self, form, root):
        rel = tp.to_repo_relative(form, root)
        assert rel.lower() == ".claude/trio.json", form
        assert tp.classify(rel, CONFIG) == "governing"

    def test_extended_length_prefix(self, root):
        plain = str(root / ".worktrees" / "x" / ".claude" / "trio.json")
        self._gov("\\\\?\\" + plain, root)
        self._gov("//?/" + plain.replace("\\", "/"), root)
        self._gov("\\\\?\\" + plain.upper(), root)

    def test_git_bash_drive_form(self, root):
        plain = str(root / ".worktrees" / "x" / ".claude" / "trio.json").replace("\\", "/")
        self._gov("/" + plain[0].lower() + plain[2:], root)
        self._gov("/" + plain[0].upper() + plain[2:], root)

    def test_worktree_through_prefix_forms(self, root):
        plain = str(root / ".worktrees" / "x" / ".claude" / "trio.json")
        for form in ("\\\\?\\" + plain, "/" + plain[0].lower() + plain[2:].replace("\\", "/")):
            rel = tp.to_repo_relative(form, root)
            assert tp.classify(rel, CONFIG) == "governing", form

    def test_extended_length_outside_is_outside(self, root):
        assert tp.to_repo_relative("\\\\?\\" + str(root.parent / "outside" / "f"), root) is None

    @pytest.mark.parametrize("form", [
        "\\\\localhost\\D$\\x\\f", "//localhost/D$/x/f", "\\\\?\\UNC\\localhost\\D$\\x\\f",
        "//?/UNC/localhost/D$/x/f", "\\\\server\\share\\f", "\\\\?\\Volume{1}\\f", "/tmp/x", "/x", "/",
        "D:rel\\f",
    ])
    def test_unc_and_unplaceable_forms_raise(self, root, form):
        with pytest.raises(tp.PathError):
            tp.to_repo_relative(form, root)


@pytest.mark.parametrize("tail,expected,cls", [
    (".worktrees/x/.claude/trio.json", ".claude/trio.json", "governing"),
    (".WORKTREES/X/.CLAUDE/trio.json", ".claude/trio.json", "governing"),
    (".worktrees/x/.worktrees/y/.claude/z", ".claude/z", "governing"),
    (".worktrees/x/skills/trio/SKILL.md", "skills/trio/SKILL.md", "ceo_gated"),
    (".worktrees/x/board/y.md", "board/y.md", "docs"),
    (".worktrees/x/a.py", "a.py", "code"),
    (".worktrees/x/docs/a.md", "docs/a.md", "docs"),
    (".worktrees/x", ".worktrees/x", "governing"),
    (".worktrees", ".worktrees", "governing"),
])
def test_worktree_target_end_to_end(root, tail, expected, cls):
    rel = tp.to_repo_relative(_abs(root, tail), root)
    assert rel.lower() == expected.lower()
    assert tp.classify(rel, CONFIG) == cls


def test_realpath_to_unc_is_refused(root, monkeypatch):
    monkeypatch.setattr(os.path, "realpath", lambda p: "\\\\localhost\\X$\\f" if "esc" in str(p) else str(p))
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(_abs(root, "esc"), root)


@pytest.mark.skipif(os.name != "nt", reason="Windows case rules")
def test_windows_case(root):
    assert tp.to_repo_relative(str(root).upper() + "\\SUB\\F.PY", root).lower() == "sub/f.py"


# -- the closed name set and ASCII folding ------------------------------------

@pytest.mark.parametrize("name", ["docſ/x.py", "NOTıCE", "NOTİCE", "docs/é.md", "board./x.py", "docs /x.md",
                                  "CLAUDE.md.", "CLAUDE.md ", "LICENSE.", "skills/trio/STANDARD.md.",
                                  "skills/new/SKILL.md::$DATA", "a:b", "a<b", "a?b", "a*b", "tab\tname",
                                  "ctl\x01", "CLAUDE~1/agents/x.md", "CLAUDE~1/settings.json", "docs/notes.md~",
                                  "docs\\payload.py", "docs/./payload.py", "docs//payload.py", "docs/", "",
                                  "./docs/a.md", ".claude\\settings.json", ".claude/agents/r\u00e9viewer.md",
                                  "skills/x\u00e9/SKILL.md", "docs/x~y.md", "~",
                                  ".worktrees/x/.claude/settings.json", ".WORKTREES/x/.claude/settings.json",
                                  ".git/config", "docs/.git/config", ".GIT/hooks/x", "a/.Git/b", ".git",
                                  ".worktrees/x/CLAUDE.md", ".worktrees/x/docs/a.md", ".worktrees", ".Worktrees/x"])
def test_classify_outside_plain_set_is_governing(name):
    assert tp.classify(name, CONFIG) == "governing"


@pytest.mark.parametrize("name", ["docſ/x.py", "NOTıCE", "NOTİCE", "board./x.py", "CLAUDE.md.", "x:y", "é"])
def test_outside_name_set_raises_on_disk_path(root, name):
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(_abs(root, name), root)


@pytest.mark.skipif(os.name != "nt", reason="Windows name rules")
@pytest.mark.parametrize("tail", ["CLAUDE.md.", "CLAUDE.md ", "skills\\new\\SKILL.md::$DATA", "board.\\x.py"])
def test_windows_dot_space_and_stream_names_raise(root, tail):
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(str(root) + "\\" + tail, root)


def test_legal_names_stay_legal(root):
    for name in (".claude/trio.json", "my file-1_a.md", "a/b.c/d~e!f#g$h%i&j(k)l[m]n{o}p,q;r=s+t@u^v`w'x"):
        assert tp.to_repo_relative(_abs(root, name), root) == name


def test_ascii_fold_is_applied_both_sides():
    assert tp.classify(".CLAUDE/trio.json", CONFIG) == "governing"
    assert tp.classify("README.MD", CONFIG) == "code"  # docs match with exact case
    assert tp.classify("README.md", CONFIG) == "docs"
    assert tp.classify("Skills/Trio/Skill.MD", CONFIG) == "ceo_gated"
    config = {"paths": {**CONFIG["paths"], "docs": ["DOCS/**"]}}
    assert tp.classify("DOCS/a.md", config) == "docs"
    assert tp.classify("docs/a.md", config) == "code"


@pytest.mark.parametrize("name,expected", [
    ("docs/.gitattributes", "code"), ("board/.gitignore", "code"), (".gitmodules", "code"),
    ("docs/.GITIGNORE", "code"), ("docs/a/.GitModules", "code"), ("board/x/.gitignore", "code"),
    ("DOCS/x.py", "code"), ("Docs/a.md", "code"), ("BOARD/x.md", "code"), ("readme.md", "code"),
    ("docs/a.md", "docs"), ("docs/.gitkeep", "docs"), ("board/b/.gitignored", "docs"),
    ("skills/.gitignore", "code"), (".claude/.gitignore", "governing"), ("CLAUDE.MD", "ceo_gated"),
])
def test_git_control_files_and_docs_exact_case(name, expected):
    assert tp.classify(name, CONFIG) == expected


def test_parse_refuses_non_ascii_pattern():
    _bad(json.dumps({"paths": {**CONFIG["paths"], "docs": ["docſ/**"]}}, ensure_ascii=False))


# -- root ------------------------------------------------------------------------

def test_root_must_be_an_existing_directory(root, tmp_path):
    f = tmp_path / "afile"
    f.write_text("x")
    for bad in ("", str(tmp_path / "missing"), str(f), "relative/dir", "~", None, 5):
        with pytest.raises(tp.PathError):
            tp.to_repo_relative(_abs(root, "a.py"), bad)


def test_root_without_git_directory_is_refused(root):
    (root / ".git").rmdir()
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(_abs(root, "a.py"), root)
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(_abs(root, "a.py"), root / "sub")


def test_root_that_is_a_worktree_is_refused(root):
    (root / ".git").rmdir()
    (root / ".git").write_text("gitdir: ../elsewhere\n")
    with pytest.raises(tp.PathError):
        tp.to_repo_relative(_abs(root, "a.py"), root)


def test_main_checkout_root_with_git_dir_is_accepted(root):
    assert tp.to_repo_relative(_abs(root, "a.py"), root) == "a.py"


@pytest.mark.skipif(os.name != "nt", reason="Windows path forms")
def test_git_bash_root_form_is_understood(root):
    bash = "/" + str(root)[0].lower() + str(root)[2:].replace("\\", "/")
    assert tp.to_repo_relative(_abs(root, ".claude/x"), bash) == ".claude/x"


# -- config files ---------------------------------------------------------------

def test_load_utf16_raises_config_error(tmp_path):
    f = tmp_path / "c.json"
    f.write_bytes(json.dumps(CONFIG).encode("utf-16"))
    with pytest.raises(tp.ConfigError):
        tp.load_config(f)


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
    assert tp.to_repo_relative(_abs(root, "link/f.py"), root) == "sub/f.py"
    _link(tmp_path / "outside", root / "esc")
    assert tp.to_repo_relative(_abs(root, "esc/f.py"), root) is None
    (root / ".claude").mkdir()
    _link(root / ".claude", root / "innocent")
    rel = tp.to_repo_relative(_abs(root, "innocent/trio.json"), root)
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


def test_every_tracked_path_classes_as_a_plain_match():
    """An independent reading of the config: plain case-insensitive full_match, most protective first."""
    from pathlib import PurePosixPath
    config = tp.load_config(REAL_CONFIG)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=str(TOOLS.parent),
                         capture_output=True, text=True, timeout=60)
    if top.returncode != 0 or os.path.realpath(top.stdout.strip()) != os.path.realpath(str(TOOLS.parent)):
        pytest.skip("not this repository's own checkout")
    out = subprocess.run(["git", "ls-files", "-z"], cwd=str(TOOLS.parent), capture_output=True, timeout=60)
    assert out.returncode == 0
    names = [n.decode("utf-8") for n in out.stdout.split(b"\0") if n]
    assert names
    for name in names:
        expected = "code"
        for cls in tp.CLASSES:
            if any(PurePosixPath(name).full_match(p, case_sensitive=(cls == "docs")) for p in config["paths"][cls]):
                expected = cls
                break
        assert tp.classify(name, config) == expected, name
