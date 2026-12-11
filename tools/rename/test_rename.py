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
    "install.py": "# skills/trio or skills/atrio\nSKILLS = ('trio',)\nGENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\n",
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
    # one file per keep anchor of the real map, so the map finds every entry's file in the fixture
    "tools/test_install.py": "OLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')\n",
    "skills/compaction-roleopt/test_roleopt_differential.py":
        "        for d in (self.root / 'proj' / '.claude' / 'trio' / 'seats',\n",
    "docs/adopting.md": "**Two generations of names.** The old and the new makes the machine match the checkout it is run from.\n",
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


def test_the_map_keeps_the_installer_table(repo, tmp_path):
    run(repo, tmp_path / "g.patch")
    assert (repo / "install.py").read_text() == "# skills/trio or skills/atrio\nSKILLS = ('atrio',)\nGENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\n"


def test_anchored_lines_are_kept(repo, tmp_path):
    (repo / "install.py").write_text("# skills/trio or skills/atrio\nGENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\nSKILL = 'trio'\n")
    (repo / "tools" / "test_install.py").write_text("x = 'trio'\nOLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')\n")
    git(repo, "add", "tools/test_install.py")
    run(repo, tmp_path / "g.patch")
    assert (repo / "install.py").read_text() == "# skills/trio or skills/atrio\nGENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\nSKILL = 'atrio'\n"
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
    want = "# The ATRIO standard (v2.3, in force since 2027-01-02; renamed; no rule changed)\n"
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


# ---------------------------------------------------------------- lane N2a-tail (review ded847fe)

def _map_with(tmp_path, **extra):
    import copy
    import json
    data = copy.deepcopy(NM.data)
    for k, v in extra.items():
        data[k] = data.get(k, []) + v
    f = tmp_path / "map.json"
    f.write_text(json.dumps(data), encoding="utf-8")
    return f, lib.NameMap(data)


REGION = [{"paths": ["x.md"], "from_pattern": "^BEGIN", "to_pattern": "^END", "reason": "test"}]


def test_a_keep_region_without_its_end_stops_the_script_and_the_check(repo, tmp_path):
    mapfile, nm = _map_with(tmp_path, keep_regions=REGION)
    ok = "a trio\nBEGIN\nkept trio.json\nEND\nb\n"
    assert lib.transform_text(ok, nm, "x.md") == "a trio\nBEGIN\nkept trio.json\nEND\nb\n"
    broken = "BEGIN\nkept trio.json\nno end here\n"
    with pytest.raises(lib.KeepRegionError):
        lib.transform_text(broken, nm, "x.md")
    with pytest.raises(lib.KeepRegionError):
        list(lib.text_violations(broken, nm, "x.md"))
    (repo / "x.md").write_text(broken)
    git(repo, "add", "x.md")
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--map", str(mapfile), "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert snapshot(repo) == before and not (tmp_path / "g.patch").exists()


def test_history_needs_a_real_brief_id(tmp_path):
    assert lib.is_history("board/briefs/ceo-trio-20261211-4.md", NM)
    assert lib.is_history("board/briefs/ceo-trio-20261211-4/lanes.md", NM)
    assert not lib.is_history("board/briefs/ceo-trio-<yyyymmdd>-<n>.md", NM)
    assert not lib.is_history("board/briefs/ceo-trio-notes.md", NM)
    # board/** is exempt as a whole (its owners convert it), so a template there is untouched either way;
    # a template path elsewhere is renamed
    assert lib.transform_path("board/briefs/ceo-trio-<yyyymmdd>-<n>.md", NM) == "board/briefs/ceo-trio-<yyyymmdd>-<n>.md"
    assert lib.transform_path("docs/ceo-trio-<yyyymmdd>-<n>.md", NM) == "docs/atrio-<yyyymmdd>-<n>.md"
    assert lib.transform_text("see issue/ceo-trio-<slug> and issue/ceo-trio-20261211-4-x\n", NM) == \
        "see issue/atrio-<slug> and issue/ceo-trio-20261211-4-x\n"
    assert lib.transform_text("see board/briefs/ceo-trio-<id>.md\n", NM) == "see board/briefs/atrio-<id>.md\n"
    assert list(lib.text_violations("issue/ceo-trio-<slug>", NM))
    assert not list(lib.text_violations("issue/ceo-trio-20261211-4-x board/briefs/ceo-trio-20261211-4/a.md", NM))


def test_a_logo_file_name_maps_to_atrio():
    assert lib.transform_path("CEO-Trio_LOGO.jpg", NM) == "atrio_LOGO.jpg"
    assert lib.transform_text("see CEO-Trio.png and CEO-Trio_x", NM) == "see atrio.png and atrio_x"
    assert lib.transform_text("It is CEO-Trio. Next", NM) == "It is ATRIO. Next"


@pytest.mark.parametrize("text", ["MyTrio", "the CEOTrioGuard", "x.Trio", "the trio guard: refused", "a trio guard"])
def test_more_old_forms_are_flagged(text):
    assert list(lib.text_violations(text, NM)), text


@pytest.mark.parametrize("text", ["import ATRIO", "from ATRIO import x", "ATRIO = 1", "ATRIO()", "skill: ATRIO", "[ATRIO]",
                                  "role: ATRIO"])
def test_more_upper_case_identifier_forms_are_flagged(text):
    assert list(lib.text_violations(text, NM)), text


@pytest.mark.parametrize("text", ["[ATRIO](docs/x.md)", "ATRIO (the standard)", "Note: ATRIO is a name", "A project's trio."])
def test_these_still_pass(text):
    assert not list(lib.text_violations(text, NM)), text


def test_camel_case_brand_is_renamed():
    assert lib.transform_text("the CEOTrio page", NM) == "the ATRIO page"


def test_patch_out_inside_the_repo_is_refused(repo):
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--patch-out", str(repo / "g.patch")]) == 2
    assert snapshot(repo) == before and not (repo / "g.patch").exists()


@pytest.mark.parametrize("bad", ["2026-13-45", "2026-02-30", "20261211", "2026-1-1", "soon"])
def test_in_force_must_be_a_real_date(repo, tmp_path, bad):
    (repo / "skills" / "trio" / "STANDARD.md").write_text("# The CEO trio standard (v2.2, in force since 2026-12-11)\n")
    git(repo, "add", "-A")
    assert rn.main(["--repo", str(repo), "--in-force", bad, "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert (repo / "skills" / "trio" / "STANDARD.md").exists()


def test_a_non_utf8_file_is_a_problem_not_a_silent_skip(repo, tmp_path):
    (repo / "docs" / "latin.md").write_bytes(b"caf\xe9 trio_guard\n")
    git(repo, "add", "-A")
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert snapshot(repo) == before  # nothing written
    assert lib.file_kind(repo / "docs" / "latin.md", "docs/latin.md", NM) == "bad"
    assert any("docs/latin.md: not strict UTF-8" in b for b in lib.check_repo(repo, lib.NameMap.load()))


@pytest.mark.parametrize("name,data", [
    ("utf16le.md", "\ufefftrio_guard here\n".encode("utf-16-le")),
    ("utf16be.md", "\ufefftrio_guard here\n".encode("utf-16-be")),
    ("nulbyte.py", b"x = 1\x00 trio\n"),
    ("pic.dat", b"\x89PNG\r\n\x1a\n\x00\x00trio"),
])
def test_any_nul_or_non_utf8_file_stops_unless_the_map_lists_it(repo, tmp_path, name, data):
    (repo / "docs" / name).write_bytes(data)
    git(repo, "add", "-A")
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert snapshot(repo) == before
    assert any("docs/%s: not strict UTF-8" % name in b for b in lib.check_repo(repo, lib.NameMap.load()))
    # listed in the map: a binary file; only its name is checked, and the script goes on
    mapfile, nm = _map_with(tmp_path, binary_paths=[{"glob": name, "reason": "test"}])
    assert not any(name in b for b in lib.check_repo(repo, nm))
    assert rn.main(["--repo", str(repo), "--map", str(mapfile), "--patch-out", str(tmp_path / "g.patch")]) == 0
    assert (repo / "docs" / name).read_bytes() == data


def test_a_listed_binary_is_never_read_as_text_even_when_it_decodes(repo, tmp_path):
    ascii_pdf = b"%PDF-1.4 trio_guard CEO Trio /trio\n"
    (repo / "docs" / "doc.pdf").write_bytes(ascii_pdf)
    git(repo, "add", "-A")
    assert lib.read_text(repo / "docs" / "doc.pdf", "docs/doc.pdf", NM) is None
    assert run(repo, tmp_path / "g.patch") == 0
    assert (repo / "docs" / "doc.pdf").read_bytes() == ascii_pdf
    assert not any("doc.pdf" in b for b in lib.check_repo(repo, NM))


def test_a_folder_named_like_a_binary_type_hides_nothing(repo, tmp_path):
    (repo / "docs" / "x.png").mkdir()
    (repo / "docs" / "x.png" / "notes.md").write_text("old trio_guard here\n")
    git(repo, "add", "-A")
    assert lib.file_kind(repo / "docs/x.png/notes.md", "docs/x.png/notes.md", NM) == "text"
    assert any("docs/x.png/notes.md:1" in b for b in lib.check_repo(repo, NM))
    run(repo, tmp_path / "g.patch")
    assert (repo / "docs/x.png/notes.md").read_text() == "old atrio_guard here\n"


def test_no_tracked_file_of_this_repository_is_binary_or_not_utf8():
    root = HERE.parent.parent
    for path in lib.tracked_files(root):
        assert lib.file_kind(root / path, path, NM) in ("text", "binary", "missing"), path


# every spelling of a hand marker stops both tools (the map is the only way to keep text)
SPELLINGS = [
    "# rename:keep", "# rename:keep-begin", "# rename:keep-end", "RENAME KEEP", "# RENAME: KEEP_BEGIN", "rename.keep-begin",
    "renamekeep", "renamekeep-begin", "rename::keep:begin", "rename:keep:begin", "rename:keep\u2013begin",
    "rename:keep\tbegin", "rename:keep -begin", "rename:keepbegin", "rename:keep-beginning", "Rename:Keep", "rename:keep begin",
    "rename\u2014keep", "rename\u00a0keep", "RENAME\tKEEP", "rename - keep", "rename/keep", "rename_keep_end", "rename=keep",
    "keep:rename", "KEEP-RENAME", "re\u200bname:keep", "rename:ke\u200dep", "\uff52\uff45\uff4e\uff41\uff4d\uff45:keep",
    "rename:keep-begin rename:keep-end", "# rename: keep", "<!-- rename:keep-begin -->", "// rename  keep", "rename\n:keep",
    "rename\nkeep", "rename:" + " " * 30 + "keep", "rename\n\n\n:\nkeep", "rename1keep", "rename:\u00adkeep", "rename\u202e:keep",
    "r\u0435name:keep", "renam\u0435:k\u0435\u0435p", "RENAME__KEEP", "rename|keep", "rename;keep-begin"
]


@pytest.mark.parametrize("text", SPELLINGS)
def test_every_marker_spelling_stops_both_tools(text):
    with pytest.raises(lib.KeepRegionError):
        lib.transform_text("x\n" + text + "\ny\n", NM, "docs/a.md")
    with pytest.raises(lib.KeepRegionError):
        list(lib.text_violations("x\n" + text + "\ny\n", NM, "docs/a.md"))


def test_a_stop_names_the_line():
    with pytest.raises(lib.KeepRegionError) as e:
        lib.transform_text("a\nb\n# rename:keep\n", NM, "docs/a.md")
    assert "docs/a.md:3" in str(e.value)


def test_no_marker_is_valid_any_more():
    src = "trio_guard\n# rename:keep-begin\ntrio_guard\n# rename:keep-end\n"
    with pytest.raises(lib.KeepRegionError):
        lib.transform_text(src, NM, "a.py")


def test_prose_without_both_words_is_fine():
    assert lib.transform_text("We rename the file and keep nothing.\nKeep this. Rename that\n", NM, "a.md")


def test_a_marker_in_a_tracked_file_stops_the_script_before_any_write(repo, tmp_path):
    (repo / "docs" / "m.md").write_text("trio_guard\n# rename:keep\ntrio_guard\n")
    git(repo, "add", "-A")
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert snapshot(repo) == before
    with pytest.raises(lib.KeepRegionError):
        lib.check_repo(repo, lib.NameMap.load())


def test_the_rename_tools_themselves_are_exempt_from_the_stop(repo, tmp_path):
    (repo / "tools" / "rename" / "n.md").write_text("rename:keep and RENAME KEEP\n")
    git(repo, "add", "-A")
    assert run(repo, tmp_path / "g.patch") == 0
    assert not any("tools/rename" in b for b in lib.check_repo(repo, lib.NameMap.load()))


def test_history_is_exempt_from_the_stop(repo, tmp_path):
    (repo / "board" / "decisions" / "z.md").write_text("rename:keep\n")
    (repo / "docs" / "consults" / "c.md").write_text("rename:keep\n")
    git(repo, "add", "-A")
    assert run(repo, tmp_path / "g.patch") == 0


def test_longer_protected_patterns_come_first():
    pats = [p["pattern"] for p in NM.data["protected"]]
    assert pats.index("ceo-trio-\\d{8}-\\d+") > max(i for i, p in enumerate(pats) if p.startswith(("issue[", "(?:board/")))
    # a whole branch name is history, suffix included
    assert not list(lib.text_violations("issue/ceo-trio-20261211-4-rename-trio-x", NM))


@pytest.mark.parametrize("text", ["ceotrio", "CEOTRIO", "TrioGuard", "ATRIO=1", "skill:ATRIO", "name:ATRIO"])
def test_still_silent_forms_are_flagged(text):
    assert list(lib.text_violations(text, NM)), text


def test_a_markdown_reference_definition_passes():
    assert not list(lib.text_violations("[ATRIO]: https://example.invalid/atrio", NM))
    assert list(lib.text_violations("see [ATRIO] here", NM))


@pytest.mark.parametrize("src,want", [
    ("CEOTrio()", "atrio()"), ("class CEOTrio:", "class atrio:"), ("x = CEOTrio", "x = atrio"), ("CEOTrio.run", "atrio.run"),
    ("the CEOTrio page", "the ATRIO page"), ("CEOTrioGuard", "atrioGuard"), ("TrioGuard", "atrioGuard"),
])
def test_camel_forms_never_become_upper_case_identifiers(src, want):
    assert lib.transform_text(src, NM, "x.py") == want


# the old-name corpus: whatever the script converts must then pass the check (the backstop)
CONVERTIBLE = [
    "Run /trio now", "see trio_guard.py", "CEO Trio", "TRIO_PY=1", "ceo-trio-cto", "the CEO trio standard",
    "import trio_guard", "from trio_paths import x", "CEOTrio()", "class CEOTrio:", "the CEOTrio page", "CEOTrioGuard",
    "TrioGuard", "x = CEOTrio", "CEO-Trio_LOGO.jpg", "Skills/Trio/Skill.MD", "issue/ceo-trio-<slug>",
    "the trio guard: refused", "trio guard failed closed", "name: trio", "SKILL = 'trio'", "cd CEO-Trio",
    "a `/trio` command", "A /trio run", "run a /ceo-trio-cto window", "A `/trio` again",
    "~/.claude/ceo-trio/LOCAL.md", ".claude/trio/seats/x.json", "edit the trio.json", "one trio.py", "the trio/PROFILE.md",
    "git clone https://github.com/x/CEO-Trio.git", "for the CEO trio: x", "a project's CEO trio", "the old trio_guard",
    "ceo-trio-reviewer and ceo-trio-worker", "docs/trio-guard.md", ".claude/trio_backup_20260101/",
]
# forms the script cannot know how to convert: both the input and the output stay flagged for a human
NEEDS_A_HUMAN = ["MyTrio", "x.Trio", "ceotrio", "CEOTRIO"]
# text that is already right: the script leaves it alone and the check passes it
ALREADY_RIGHT = ["A project's trio.", "The Agentic Trio", "ATRIO_PY=1", "[ATRIO](x.md)", "atrio_guard.py", "the ATRIO standard",
                 "[ATRIO]: https://example.invalid", "issue/ceo-trio-20261211-4-x", "ceo-trio-test", "a trio of roles"]


@pytest.mark.parametrize("src", CONVERTIBLE)
def test_property_converted_output_passes_the_check(src):
    out = lib.transform_text(src, NM, "docs/x.py")
    assert not list(lib.text_violations(out, NM, "docs/x.py")), (src, out)


@pytest.mark.parametrize("src", NEEDS_A_HUMAN)
def test_property_unconvertible_forms_stay_flagged(src):
    out = lib.transform_text(src, NM, "docs/x.py")
    assert list(lib.text_violations(src, NM)) and list(lib.text_violations(out, NM)), (src, out)


@pytest.mark.parametrize("src", ALREADY_RIGHT)
def test_property_right_text_is_left_alone_and_passes(src):
    assert lib.transform_text(src, NM, "docs/x.py") == src
    assert not list(lib.text_violations(src, NM)), src


@pytest.mark.parametrize("src,want", [
    ("a `/trio` command", "an `/atrio` command"), ("A `/trio` command", "An `/atrio` command"),
    ("a /trio run", "an /atrio run"), ("A /trio run", "An /atrio run"),
    ("use a /ceo-trio-cto window", "use an /atrio-cto window"),
    ("a /trio/x path", "an /atrio/x path"),
    ("a trio of roles", "a trio of roles"), ("a /compaction-roleopt run", "a /compaction-roleopt run"),
    ("data /trio", "data /atrio"), ("an /atrio already", "an /atrio already"),
])
def test_the_article_follows_the_new_command(src, want):
    out = lib.transform_text(src, NM, "docs/x.md")
    assert out == want
    assert lib.transform_text(out, NM, "docs/x.md") == out  # idempotent
    assert not list(lib.text_violations(out, NM, "docs/x.md"))


@pytest.mark.parametrize("name", ["logo.jpg", "x/LOGO.PNG", "a.jpeg", "b.gif", "c.ico", "d.webp", "e.pdf"])
def test_a_tracked_image_with_nul_bytes_passes_the_script_and_the_check(repo, tmp_path, name):
    img = repo / "docs" / name
    img.parent.mkdir(parents=True, exist_ok=True)
    data = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00 trio trio_guard \x00\x01"
    img.write_bytes(data)
    git(repo, "add", "-A")
    assert lib.file_kind(img, "docs/" + name, NM) == "binary"
    assert not any(name in b for b in lib.check_repo(repo, NM))
    assert run(repo, tmp_path / "g.patch") == 0
    assert img.read_bytes() == data  # the bytes are never touched


def test_a_tracked_image_name_is_still_renamed_and_checked(repo, tmp_path):
    (repo / "CEO-Trio_LOGO.jpg").write_bytes(b"\xff\xd8\x00\x00")
    git(repo, "add", "-A")
    assert any(b.startswith("CEO-Trio_LOGO.jpg: path") for b in lib.check_repo(repo, NM))  # the name is checked
    assert run(repo, tmp_path / "g.patch") == 0
    assert (repo / "atrio_LOGO.jpg").read_bytes() == b"\xff\xd8\x00\x00"
    assert not (repo / "CEO-Trio_LOGO.jpg").exists()


# one line model in both tools: a CR, a form feed or U+2028 is not a line break
@pytest.mark.parametrize("sep", ["\r", "\x0c", "\u2028", "\x0b", "\x1c"])
def test_one_line_model_in_both_tools(repo, tmp_path, sep):
    text = "trio_guard" + sep + "plain" + sep + "x = 'trio'" + sep
    assert [b for b, _ in lib.split_lines(text)] == [text]
    (repo / "docs" / "odd.md").write_bytes(text.encode("utf-8"))
    git(repo, "add", "-A")
    assert run(repo, tmp_path / "g.patch") == 0
    out = (repo / "docs" / "odd.md").read_bytes().decode("utf-8")
    assert out == "atrio_guard" + sep + "plain" + sep + "x = 'atrio'" + sep
    assert not [b for b in lib.check_repo(repo, NM) if "odd.md" in b]  # what the script wrote passes the check


def test_crlf_is_one_ending_and_survives():
    src = "trio_guard\r\nx\r\n"
    assert [(b, e) for b, e in lib.split_lines(src)] == [("trio_guard", "\r\n"), ("x", "\r\n")]
    assert lib.transform_text(src, NM, "a.md") == "atrio_guard\r\nx\r\n"


# the article: the script fixes what it can see on one line; the check also finds what it cannot
ARTICLE_FIXED = {
    "a  `/trio`": "an  `/atrio`", "a\t/trio": "an\t/atrio", "a **/trio**": "an **/atrio**", "a [/trio](x)": "an [/atrio](x)",
    'a "/trio"': 'an "/atrio"', "A  `/trio`": "An  `/atrio`", "a /ceo-trio-tl": "an /atrio-tl",
}


@pytest.mark.parametrize("src,want", ARTICLE_FIXED.items())
def test_the_article_rule_covers_spaces_tabs_and_markup(src, want):
    out = lib.transform_text(src, NM, "docs/a.md")
    assert out == want
    assert not list(lib.text_violations(out, NM, "docs/a.md"))


@pytest.mark.parametrize("text", ["a /atrio", "a  /atrio", "a\t/atrio", "A `/atrio`", "a **/atrio**", "a [/atrio]", 'a "/atrio"',
                                  "a\n/atrio", "a\n\n`/atrio`", "a   \n  /atrio"])
def test_the_check_finds_a_before_the_new_command(text):
    assert list(lib.text_violations(text, NM, "docs/a.md")), text


@pytest.mark.parametrize("text", ["an /atrio", "An `/atrio`", "a data /atrio", "a /compaction-roleopt", "area /atrio", "ba /atrio"])
def test_the_check_passes_a_correct_article(text):
    assert not list(lib.text_violations(text, NM, "docs/a.md")), text


def test_a_line_break_between_article_and_command_is_left_for_a_human():
    src = "use a\n/trio window\n"
    out = lib.transform_text(src, NM, "docs/a.md")
    assert out == "use a\n/atrio window\n"  # the script cannot see across a line
    assert list(lib.text_violations(out, NM, "docs/a.md"))  # the check does


@pytest.mark.parametrize("src,want", [("return CEOTrio", "return atrio"), ("CEOTrio[0]", "atrio[0]"), ("@CEOTrio", "@atrio"),
                                      ("CEOTrio2", "atrio2"), ("trioGuard", "atrioGuard"), ("trioguard", "atrioguard")])
def test_more_code_forms(src, want):
    assert lib.transform_text(src, NM, "x.py") == want
    assert not list(lib.text_violations(want, NM, "x.py"))


@pytest.mark.parametrize("text", ["CEOTrios", "trioGuard", "trioguard", "triopaths"])
def test_the_check_finds_these_joined_forms(text):
    assert list(lib.text_violations(text, NM)), text


# ---------------------------------------------------------------- lane N2a-anchors (review 7b1d07f1)

ROOT = HERE.parent.parent


def _entries():
    for kind in ("keep_lines", "keep_regions", "record_sections"):
        for i, e in enumerate(NM.data.get(kind, [])):
            yield kind, i, e


@pytest.mark.parametrize("kind,i,entry", list(_entries()), ids=lambda v: v if isinstance(v, str) else None)
def test_every_anchor_of_the_map_matches_in_the_real_tree(kind, i, entry):
    """Each entry must find its text in at least one of its listed paths, on the old names and on the renamed branch."""
    files = set(lib.tracked_files(ROOT))
    present = [p for p in entry["paths"] if p in files]
    assert present, "%s #%d: none of %s is tracked" % (kind, i, entry["paths"])
    one = {k: ([entry] if k == kind else []) for k in ("keep_lines", "keep_regions", "record_sections")}
    import copy
    data = copy.deepcopy(NM.data)
    data.update(one)
    assert lib.unmatched_anchors(ROOT, files, lib.NameMap(data)) == []


def test_the_whole_map_has_no_unmatched_anchor_in_the_real_tree():
    assert lib.unmatched_anchors(ROOT, lib.tracked_files(ROOT), NM) == []


FAULTS = {
    "keep_lines": {"paths": ["docs/trio-guard.md"], "pattern": "^THIS LINE IS NOT THERE", "reason": "fault"},
    "keep_regions": {"paths": ["docs/trio-guard.md"], "from_pattern": "^NO SUCH START", "reason": "fault"},
    "record_sections": {"paths": ["docs/trio-guard.md"], "heading": "No such heading", "reason": "fault"},
}


@pytest.mark.parametrize("kind", sorted(FAULTS))
def test_an_unmatched_anchor_stops_the_script_and_fails_the_check(repo, tmp_path, kind):
    mapfile, nm = _map_with(tmp_path, **{kind: [FAULTS[kind]]})
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--map", str(mapfile), "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert snapshot(repo) == before and not (tmp_path / "g.patch").exists()
    bad = lib.check_repo(repo, nm)
    assert any(b.startswith("map: map entry %s" % kind) and "matches nothing" in b for b in bad)


def test_a_reworded_real_anchor_stops_the_script(repo, tmp_path):
    (repo / "install.py").write_text("# skills/trio or skills/atrio\nGENS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))\n")
    git(repo, "add", "install.py")
    before = snapshot(repo)
    assert rn.main(["--repo", str(repo), "--patch-out", str(tmp_path / "g.patch")]) == 2
    assert snapshot(repo) == before
    assert any("keep_lines" in b and "GENERATIONS" in b and "install.py" in b for b in lib.check_repo(repo, NM))


def test_an_entry_whose_files_are_all_absent_is_a_problem(repo, tmp_path):
    entry = {"paths": ["docs/no-such-file.md"], "pattern": "^x", "reason": "an entry for a file that is not there"}
    mapfile, nm = _map_with(tmp_path, keep_lines=[entry])
    bad = lib.unmatched_anchors(repo, lib.tracked_files(repo), nm)
    assert bad == [m for m in bad if "none of its listed paths is tracked" in m]
    assert len([m for m in bad if "docs/no-such-file.md" in m]) == 1


def test_one_shared_binary_glob_test():
    assert lib.is_binary_listed("a/b/logo.PNG", NM) and lib.is_binary_listed("x.pdf", NM)
    assert not lib.is_binary_listed("docs/x.png/notes.md", NM) and not lib.is_binary_listed("png", NM)
    assert "any(fnmatch.fnmatchcase" not in (HERE / "rename_lib.py").read_text().split("def is_binary_listed")[0]


@pytest.mark.parametrize("src,want", [("Trioguard", "atrioguard"), ("TRIOGUARD", "atrioGUARD"), ("trioPaths", "atrioPaths"),
                                      ("Triopaths", "atriopaths")])
def test_the_joined_guard_forms_in_any_case(src, want):
    assert lib.transform_text(src, NM, "x.py") == want
    assert not list(lib.text_violations(want, NM, "x.py"))


@pytest.mark.parametrize("text", ["Trioguard", "TRIOGUARD", "Triopaths"])
def test_the_check_flags_the_joined_forms_in_any_case(text):
    assert list(lib.text_violations(text, NM, "x.py")), text


@pytest.mark.parametrize("src,want", [
    ("a '/trio'", "an '/atrio'"), ("a _/trio", "an _/atrio"), ("a (/trio)", "an (/atrio)"), ("a <code>/trio</code>", "an <code>/atrio</code>"),
])
def test_more_article_gaps_are_closed(src, want):
    assert lib.transform_text(src, NM, "docs/a.md") == want
    assert not list(lib.text_violations(want, NM, "docs/a.md"))


@pytest.mark.parametrize("text", ["a '/atrio'", "a _/atrio", "a (/atrio)", "a <code>/atrio</code>"])
def test_the_check_finds_these_article_gaps(text):
    assert list(lib.text_violations(text, NM, "docs/a.md")), text


def test_the_stop_tokens_name_their_limits():
    reason = NM.data["stop_tokens"][0]["reason"]
    assert "Files to rename. Keep the old ones." in reason and "renmae:keep" in reason
    with pytest.raises(lib.KeepRegionError):  # the named false stop
        lib.transform_text("Files to rename. Keep the old ones.\n", NM, "docs/a.md")
    assert lib.transform_text("renmae:keep\n", NM, "docs/a.md") == "renmae:keep\n"  # the named miss


def test_the_notes_and_docstrings_are_current():
    assert "file name only" in NM.data["_binary_paths_note"].lower() or "FILE NAME only" in NM.data["_binary_paths_note"]
    assert "keep markers" not in (lib.transform_text.__doc__ or "")
    assert "hand marker" in (lib.KeepRegionError.__doc__ or "")
