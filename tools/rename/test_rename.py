"""Tests for the rename script and the transform on a small fixture repository (brief ceo-trio-20261211-4, N2a)."""
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rename as rn  # noqa: E402
import rename_lib as lib  # noqa: E402

NM = lib.NameMap.load()

FILES = {
    "README.md": "# CEO Trio\r\n\r\nCEO Trio gives a project's trio a standard.\r\nClone github.com/x/CEO-Trio.git then `cd CEO-Trio`.\r\n",
    "CLAUDE.md": "Holds the CEO trio standard (`skills/trio/STANDARD.md`). Run /trio. Its own\ntrio is here.\n",
    "skills/trio/SKILL.md": "---\nname: trio\n---\nUse TRIO_PY and ~/.claude/ceo-trio/LOCAL.md.\n",
    "skills/trio/STANDARD.md": "# The CEO trio standard\nSee tools/trio_guard.py, .claude/trio.json, .claude/trio/seats and trio_paths.\n",
    "skills/compaction-roleopt/SKILL.md": "Keep compaction-roleopt, roleopt.json and ROLEOPT_STATE_DIR. Seats: .claude/trio/seats\n",
    "tools/trio_guard.py": 'MSG = "trio guard: refused"\nSKILL = \'trio\'\nOLD = "issue/ceo-trio-20260101-1-x"\n',
    "tools/test_trio_guard.py": "import trio_guard\nSKILLS = Path('Skills/Trio/Skill.MD')\n",
    "install.py": ("SKILLS = ('trio',)\n"
                  "# rename:keep-begin\nOLD_GENERATION = ('trio', 'ceo-trio')\n# rename:keep-end\n"
                  "OLD2 = 'trio'  # rename:keep\n"),
    ".claude/trio.json": '{"roles": ["ceo-trio-cto", "ceo-trio-tl"]}\n',
    ".claude/skills/ceo-trio-cto/SKILL.md": "---\nname: ceo-trio-cto\n---\nCEO Trio's CTO. See ceo-trio-20260101-1.\n",
    ".claude/roleopt.json": '{"keys": ["ceo-trio-cto"]}\n',
    "docs/trio-guard.md": "# trio guard\nThe trio's guard. A trio of roles.\n## Live test record\nran trio_guard.py\n### sub\ntrio.json\n## After\nsee trio.json\n",
    "docs/migrating-to-atrio.md": "from trio to atrio, formerly CEO Trio\n",
    "docs/standard-vs-readme.md": "CEO Trio as it was\n",
    "docs/consults/atrio-x.md": "trio.json\n",
    "README2.md": "ATRIO, formerly CEO Trio.\n",
    "board/briefs/ceo-trio-20260101-1.md": "# Brief ceo-trio-20260101-1 of CEO Trio\n",
    "board/briefs/ceo-trio-20260101-1/lanes.md": "trio trio\n",
    "board/reviews/issue-ceo-trio-20260101-1-x.md": "review of the trio guard\n",
    "board/decisions/2026-01-01-a.md": "CEO-Trio ruling, ceo-trio-cto\n",
    "docs/consults/ceo-trio-20260101-1-1.md": "consult about trio.json\n",
    "board/BACKLOG.md": "Item for ceo-trio-20260101-1 and the ceo-trio-tl role. See docs/consults/ceo-trio-20260101-1-1.md\n",
    "board/state/cto.md": "The CEO Trio's CTO wrote ceo-trio-cto here, in .claude/trio.json terms.\n",
    "tools/rename/note.md": "the old name trio stays in the rename tools\n",
}


def git(repo, *a):
    return subprocess.run(["git"] + list(a), cwd=str(repo), check=True, capture_output=True, text=True).stdout


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.invalid")
    git(r, "config", "user.name", "t")
    git(r, "config", "core.autocrlf", "false")
    for p, text in FILES.items():
        f = r / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))
    git(r, "add", "-A")
    git(r, "commit", "-qm", "fixture")
    return r


def snapshot(r):
    return {p: (r / p).read_bytes() for p in lib.tracked_files(r)}


def run(r, patch):
    return rn.main(["--repo", str(r), "--patch-out", str(patch)])


def test_paths_are_renamed_with_git(repo, tmp_path):
    assert run(repo, tmp_path / "g.patch") == 0
    files = set(lib.tracked_files(repo))
    assert "skills/atrio/SKILL.md" in files and "skills/trio/SKILL.md" not in files
    assert "tools/atrio_guard.py" in files and "tools/test_atrio_guard.py" in files
    assert "docs/atrio-guard.md" in files
    assert git(repo, "status", "--porcelain").count(" -> ") >= 4  # git saw renames


def test_identifiers_and_casing(repo, tmp_path):
    run(repo, tmp_path / "g.patch")
    r = lambda p: (repo / p).read_bytes().decode("utf-8")
    assert r("README.md") == ("# ATRIO\r\n\r\nATRIO gives a project's trio a standard.\r\n"
                              "Clone github.com/x/atrio.git then `cd atrio`.\r\n")  # CRLF kept
    assert r("CLAUDE.md") == "Holds the ATRIO standard (`skills/atrio/STANDARD.md`). Run /atrio. Its own\ntrio is here.\n"
    s = r("skills/atrio/SKILL.md")
    assert "name: atrio" in s and "ATRIO_PY" in s and "~/.claude/atrio/LOCAL.md" in s
    std = r("skills/atrio/STANDARD.md")
    assert "# The ATRIO standard" in std and "tools/atrio_guard.py" in std and ".claude/atrio.json" in std
    assert ".claude/atrio/seats" in std and "atrio_paths" in std
    g = r("tools/atrio_guard.py")
    assert '"atrio guard: refused"' in g and "SKILL = 'atrio'" in g
    assert "issue/ceo-trio-20260101-1-x" in g  # an old branch name is history
    assert "Skills/ATRIO/Skill.MD" in r("tools/test_atrio_guard.py")
    assert ".claude/atrio/seats" in r("skills/compaction-roleopt/SKILL.md")
    assert "Keep compaction-roleopt, roleopt.json and ROLEOPT_STATE_DIR." in r("skills/compaction-roleopt/SKILL.md")
    d = r("docs/atrio-guard.md")
    assert d == ("# atrio guard\nThe trio's guard. A trio of roles.\n## Live test record\nran trio_guard.py\n"
                 "### sub\ntrio.json\n## After\nsee atrio.json\n")  # the record section is kept to its end
    assert (repo / "docs/migrating-to-atrio.md").read_text() == FILES["docs/migrating-to-atrio.md"]
    assert (repo / "docs/standard-vs-readme.md").read_text() == FILES["docs/standard-vs-readme.md"]
    assert (repo / "docs/consults/atrio-x.md").read_text() == FILES["docs/consults/atrio-x.md"]
    assert (repo / "README2.md").read_text() == FILES["README2.md"]
    allfiles = "".join(r(p) for p in lib.tracked_files(repo) if lib.read_text(repo / p) is not None
                       and not lib.is_history(p, NM) and not lib.is_tool(p, NM))  # exempt paths include board/**
    import re
    assert not re.search(r"(?<![A-Za-z])(?!atrio|ATRIO)[Aa][Tt][Rr][Ii][Oo](?![A-Za-z])", allfiles)


def test_history_and_tools_untouched(repo, tmp_path):
    before = snapshot(repo)
    run(repo, tmp_path / "g.patch")
    after = snapshot(repo)
    for p in before:
        if lib.is_history(p, NM) or lib.is_tool(p, NM):
            assert after[p] == before[p], p
    assert "board/briefs/ceo-trio-20260101-1.md" in after
    assert "board/briefs/ceo-trio-20260101-1/lanes.md" in after
    for p in ("board/BACKLOG.md", "board/state/cto.md"):  # the board is main-only: its owners convert it
        assert after[p] == before[p], p


def test_keep_markers(repo, tmp_path):
    run(repo, tmp_path / "g.patch")
    t = (repo / "install.py").read_text()
    assert "SKILLS = ('atrio',)" in t
    assert "OLD_GENERATION = ('trio', 'ceo-trio')" in t
    assert "OLD2 = 'trio'  # rename:keep" in t


def test_anchored_lines_are_kept(repo, tmp_path):
    (repo / "install.py").write_text("GENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\nSKILL = 'trio'\n")
    (repo / "tools" / "test_install.py").write_text("x = 'trio'\nOLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')\n")
    git(repo, "add", "tools/test_install.py")
    run(repo, tmp_path / "g.patch")
    assert (repo / "install.py").read_text() == "GENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\nSKILL = 'atrio'\n"
    assert (repo / "tools" / "test_install.py").read_text() == "x = 'atrio'\nOLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')\n"
    assert not list(lib.text_violations((repo / "install.py").read_text(), NM, "install.py"))
    assert list(lib.text_violations((repo / "install.py").read_text(), NM, "other.py"))


def test_fenced_blocks_keep_their_columns():
    src = ("```\nskills/trio/        the skill\ntools/trio_guard.py   the guard\ntools/x.py            other\n"
           "docs/trio-guard.md    the page\n```\nskills/trio/  not fenced\n")
    out = lib.transform_text(src, NM)
    assert out == ("```\nskills/atrio/       the skill\ntools/atrio_guard.py  the guard\ntools/x.py            other\n"
                   "docs/atrio-guard.md   the page\n```\nskills/atrio/  not fenced\n")
    assert lib.transform_text(out, NM) == out


def test_a_projects_trio_stays_a_word():
    assert lib.transform_text("audits a project's CEO trio: a CTO", NM) == "audits a project's trio: a CTO"
    assert lib.transform_text("to the CEO trio standard", NM) == "to the ATRIO standard"


def test_standard_version_is_set_once(repo, tmp_path):
    title = "# The CEO trio standard (v2.2, in force since 2026-12-11)\n"
    want = "# The ATRIO standard (v2.3, in force since 2027-01-02; renamed, no rule changed)\n"
    NM.params["in_force"] = "2027-01-02"
    try:
        assert lib.transform_text(title, NM, "skills/trio/STANDARD.md") == want
        assert lib.transform_text(want, NM, "skills/atrio/STANDARD.md") == want  # a second run does not bump it again
        assert lib.transform_text(title, NM, "docs/other.md") == "# The ATRIO standard (v2.2, in force since 2026-12-11)\n"
    finally:
        NM.params.clear()
    with pytest.raises(lib.MissingParam):
        lib.transform_text(title, NM, "skills/trio/STANDARD.md")
    (repo / "skills" / "trio" / "STANDARD.md").write_text(title)
    git(repo, "add", "skills/trio/STANDARD.md")
    assert rn.main(["--repo", str(repo), "--patch-out", str(tmp_path / "g.patch")]) == 2  # no date given: refuses
    assert (repo / "skills" / "trio" / "STANDARD.md").exists()
    assert rn.main(["--repo", str(repo), "--in-force", "soon", "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert run_in_force(repo, tmp_path) == 0
    assert (repo / "skills" / "atrio" / "STANDARD.md").read_text() == want
    git(repo, "add", "-A")
    assert rn.main(["--repo", str(repo), "--patch-out", str(tmp_path / "g2.patch")]) == 0  # no date needed: it no longer fires
    assert (repo / "skills" / "atrio" / "STANDARD.md").read_text() == want


def run_in_force(repo, tmp_path):
    return rn.main(["--repo", str(repo), "--in-force", "2027-01-02", "--patch-out", str(tmp_path / "g.patch")])


def test_installer_generation_literals_survive(repo, tmp_path):
    inst = ('"""Links skills/trio or skills/atrio, see GENERATIONS."""\n'
            "GENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\nSKILL = 'trio'\n")
    tests = ("def test_a():\n    link('trio')\n\nOLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')\n\n"
             "def test_migrate():\n    link('trio'); folder('ceo-trio')\n")
    (repo / "install.py").write_text(inst)
    (repo / "tools" / "test_install.py").write_text(tests)
    git(repo, "add", "install.py", "tools/test_install.py")
    run(repo, tmp_path / "g.patch")
    assert (repo / "install.py").read_text() == inst.replace("SKILL = 'trio'", "SKILL = 'atrio'")
    assert (repo / "tools" / "test_install.py").read_text() == tests.replace("def test_a():\n    link('trio')",
                                                                              "def test_a():\n    link('atrio')")
    for f in ("install.py", "tools/test_install.py"):
        assert not list(lib.text_violations((repo / f).read_text(), NM, f))


def test_idempotent(repo, tmp_path):
    run(repo, tmp_path / "g.patch")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "after the first run")
    before = snapshot(repo)
    head = git(repo, "rev-parse", "HEAD")
    assert run(repo, tmp_path / "g2.patch") == 0
    assert snapshot(repo) == before
    assert git(repo, "rev-parse", "HEAD") == head
    assert git(repo, "status", "--porcelain") == ""
    assert (tmp_path / "g.patch").read_text() == (tmp_path / "g2.patch").read_text()  # same governing patch


def test_claude_goes_to_the_patch_only(repo, tmp_path):
    patch = tmp_path / "g.patch"
    run(repo, patch)
    # nothing under .claude changed in the working tree
    assert (repo / ".claude" / "trio.json").read_text() == FILES[".claude/trio.json"]
    assert not (repo / ".claude" / "atrio.json").exists()
    assert (repo / ".claude" / "skills" / "ceo-trio-cto" / "SKILL.md").exists()
    assert git(repo, "status", "--porcelain", "--", ".claude") == ""
    text = patch.read_text()
    assert "rename to .claude/atrio.json" in text
    assert "rename to .claude/skills/atrio-cto/SKILL.md" in text
    assert "+name: atrio-cto" in text and "+CEO Trio" not in text and "+ATRIO's CTO. See ceo-trio-20260101-1." in text
    # roleopt.json is kept as a name, but its role keys change
    assert '+{"keys": ["atrio-cto"]}' in text
    # and the patch applies to the checkout it came from
    git(repo, "apply", "--check", str(patch))
    git(repo, "apply", str(patch))
    assert (repo / ".claude" / "atrio.json").read_text() == '{"roles": ["atrio-cto", "atrio-tl"]}\n'
    assert not (repo / ".claude" / "trio.json").exists()


def test_patch_defaults_to_a_path_outside_the_repo(repo, tmp_path, monkeypatch):
    out = tmp_path / "outside" / "d.patch"
    out.parent.mkdir()
    monkeypatch.setattr(rn, "DEFAULT_PATCH", str(out))
    assert rn.main(["--repo", str(repo)]) == 0
    assert out.exists() and "rename to .claude/atrio.json" in out.read_text()
    assert not list(repo.glob("**/*.patch"))
    assert not Path(tempfile.gettempdir()).resolve().is_relative_to(repo.resolve())  # the real default is outside


def test_dry_run_changes_nothing(repo):
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--dry-run"]) == 0
    assert snapshot(repo) == before and git(repo, "status", "--porcelain") == ""


def test_refuses_to_overwrite_before_any_write(repo, tmp_path):
    (repo / "tools" / "atrio_paths.py").write_text("mine\n")  # the last of the renames in alphabetical order
    (repo / "docs" / "atrio-guard.md").write_text("mine\n")
    git(repo, "add", "-A")
    before = snapshot(repo)
    with pytest.raises(SystemExit) as e:
        run(repo, tmp_path / "g.patch")
    assert "already exists" in str(e.value)
    assert snapshot(repo) == before  # no earlier rename ran
    assert (repo / "skills" / "trio" / "SKILL.md").exists() and (repo / "tools" / "trio_guard.py").exists()


def test_refuses_when_two_paths_meet(repo):
    with pytest.raises(SystemExit):
        rn.check_destinations(repo, [{"old": "a", "new": "z"}, {"old": "b", "new": "z"}])


def test_approved_readme_lines_come_through_unchanged():
    lines = ["ATRIO was formerly named CEO-Trio. If you installed it under that name, see",
             "[Moving from CEO Trio to ATRIO](docs/migrating-to-atrio.md).",
             "- [x] Migration from a CEO-Trio installation."]
    for path in ("docs/readme-atrio-draft.md", "README.md"):
        text = "\n".join(lines) + "\n"
        assert lib.transform_text(text, NM, path) == text
        assert not list(lib.text_violations(text, NM, path))


def test_review_lines_name_old_generations():
    old = "The installer knows the old names (`skills/trio`).\nPlain CEO Trio line.\n"
    new = lib.transform_text(old, NM, "docs/x.md")
    assert rn.review_lines(old, new) == [(1, "The installer knows the old names (`skills/trio`).",
                                          "The installer knows the old names (`skills/atrio`).")]


def test_alignment_only_in_markdown():
    src = "```\nskills/trio/        the skill\n```\n"
    assert lib.transform_text(src, NM, "docs/a.md") == "```\nskills/atrio/       the skill\n```\n"
    assert lib.transform_text(src, NM, "docs/a.txt") == "```\nskills/atrio/        the skill\n```\n"


def test_the_ceo_trio_takes_no_article():
    assert lib.transform_text("Path classes for the CEO trio: x", NM) == "Path classes for ATRIO: x"
    assert lib.transform_text("the CEO trio standard", NM) == "the ATRIO standard"


@pytest.mark.parametrize("old,new", [
    ("ceo-trio-architect-oldtonew", "atrio-architect-oldtonew"),
    ("/ceo-trio-worker", "/atrio-worker"),
    ("TRIO_PY=1", "ATRIO_PY=1"),
    ("see CEO-Trio/issues and CEO-TRIO", "see atrio/issues and ATRIO"),
    ("a trio here", "a trio here"),
    ("compaction-roleopt", "compaction-roleopt"),
    ("ceo-trio-test", "ceo-trio-test"),
    ("skills/trio/", "skills/atrio/"),
    ("│   ├── trio/", "│   ├── atrio/"),
    ("  test_trio_*.py  their", "  test_atrio_*.py  their"),
    ("ATRIO stands for agentic-trio", "ATRIO stands for agentic-trio"),
])
def test_transform_cases(old, new):
    assert lib.transform_text(old, NM) == new
