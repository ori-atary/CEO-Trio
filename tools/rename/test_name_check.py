"""The ATRIO name check (brief ceo-trio-20261211-4, lane N2a), and its tests on fixtures.

The repository-wide check is dormant only while the old skill (`skills/trio/SKILL.md`, map key
`dormant_while_tracked`) is tracked, and live in any other tree, the renamed branch included. The check lives in the
exempt `tools/rename/`: deleting the tools deletes the check, so a later lane that removes them must move it first. It then
fails on "trio" in any tracked path or text outside history, the rename tools and the kept lists, and on any
mixed-case form of the name. `.claude/**` is exempt only until the governing patch lands (`.claude/atrio.json` tracked).
"""
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rename_lib as lib  # noqa: E402

NM = lib.NameMap.load()
REPO = HERE.parent.parent


def test_repository_name_check():
    try:
        files = lib.tracked_files(REPO)
    except (subprocess.CalledProcessError, OSError) as e:
        pytest.fail("the name check needs a git checkout of the repository (git ls-files failed: %s)" % e)
    if not lib.name_check_is_live(files, NM):
        pytest.skip("dormant: the old names are live (%s is tracked)" % NM.dormant_while)
    bad = lib.check_repo(REPO, NM)
    assert not bad, "old or mixed-case names remain:\n" + "\n".join(bad[:60])


def v(text):
    return list(lib.text_violations(text, NM))


def test_flags_old_names_in_text():
    assert v("Run /trio now") and v("see trio_guard.py") and v("CEO Trio") and v("TRIO_PY")
    assert v("ceo-trio-cto") and v("Trio") and v("a trio-guard")


def test_passes_new_names_and_kept_words():
    assert not v("Run /atrio, the ATRIO standard, atrio_guard.py and ATRIO_PY; compaction-roleopt")
    assert not v("A project's trio. Its own\ntrio. The Agentic Trio. An older trio.")
    assert not v("see ceo-trio-20261211-4 and issue/ceo-trio-20261211-3-x and ceo-trio-test")


@pytest.mark.parametrize("text", [
    "edit the trio.json", "edit the trio/PROFILE.md", "one trio.py", "the trio_guard", "an older trio-guard"])
def test_prose_trio_before_a_name_is_still_flagged(text):
    assert v(text), text


@pytest.mark.parametrize("text", ["A project's trio.", "an older trio. Next", "the trio, and", "its own trio"])
def test_prose_trio_at_a_sentence_end_passes(text):
    assert not v(text), text


def test_dormancy_follows_the_old_skill():
    assert lib.name_check_is_live({"skills/atrio/SKILL.md"}, NM)
    assert lib.name_check_is_live({"README.md"}, NM)  # neither skill tracked: live
    assert not lib.name_check_is_live({"skills/trio/SKILL.md", "skills/atrio/SKILL.md"}, NM)


def test_flags_mixed_case():
    assert v("Atrio") and v("aTrio") and v("ATrio") and v("AtRIO")
    assert not v("atrio ATRIO patriot ATRIO_PY")


@pytest.mark.parametrize("text", [
    "run /ATRIO now", "run /ATRIO-cto", "the ATRIO-cto skill", "name: x ATRIO_guard.py", "ATRIO.json", "ATRIO/seats",
    "skills/ATRIO/SKILL.md", ".claude/ATRIO", "`ATRIO`", "name: 'ATRIO'", "ATRIO-20261211-4", "ATRIO_py", "the ceo-ATRIO",
    "name: ATRIO", "cd ATRIO", "ATRIO.txt", "ATRIO_GUARD.py", "ATRIO_Py", "ATRIO_PY.json", "ATRIO_",
])
def test_flags_upper_case_in_identifier_positions(text):
    assert v(text), text


@pytest.mark.parametrize("text", [
    "# ATRIO, The Agentic Trio", "The ATRIO standard", "ATRIO's guard.", "set ATRIO_PY=python", "ATRIO_STATE_DIR2", "export ATRIO_PY_2=1",
    "ATRIO, the standard - and more", "(ATRIO)", "Skills/ATRIO/Skill.MD", "ATRIO.\nATRIO", '<img alt="ATRIO">', 'the rule is "ATRIO" for the brand',
])
def test_passes_upper_case_brand_and_env_prefix(text):
    assert not v(text), text


def test_upper_case_in_paths():
    assert lib.path_violations("docs/ATRIO-guard.md", NM) and lib.path_violations("skills/ATRIO/SKILL.md", NM)
    assert not lib.path_violations("docs/atrio-guard.md", NM)


def test_line_numbers():
    assert v("ok\nbad trio here")[0][0] == 2


def test_record_section_and_exceptions():
    text = "# T\n## Live test record\ntrio.json\n## Next\nok\n"
    assert not list(lib.text_violations(text, NM, "docs/atrio-guard.md"))
    assert list(lib.text_violations(text, NM, "docs/other.md"))
    assert not v("ATRIO, formerly CEO Trio.")
    assert lib.is_history("docs/standard-vs-readme.md", NM) and lib.is_history("docs/consults/anything.md", NM)
    assert lib.is_tool("docs/migrating-to-atrio.md", NM)


def test_flags_paths():
    assert lib.path_violations("tools/trio_guard.py", NM)
    assert lib.path_violations("skills/Atrio/x", NM)
    assert not lib.path_violations("tools/atrio_guard.py", NM)
    assert not lib.path_violations("board/x/ceo-trio-20261211-1-3.md", NM)


def git(r, *a):
    subprocess.run(["git"] + list(a), cwd=str(r), check=True, capture_output=True)


def make(tmp_path, files):
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q")
    for p, t in files.items():
        (r / p).parent.mkdir(parents=True, exist_ok=True)
        (r / p).write_text(t, encoding="utf-8")
    git(r, "add", "-A")
    return r


def test_check_repo_on_a_fixture(tmp_path):
    r = make(tmp_path, {
        "skills/atrio/SKILL.md": "ok atrio\n",
        "docs/a.md": "fine ATRIO\n",
        "docs/trio-guard.md": "old path\n",
        "docs/b.md": "mentions trio_guard\nand Atrio\n",
        "board/decisions/x.md": "trio is history here\n",
        "board/briefs/ceo-trio-20260101-1/a.md": "trio\n",
        "tools/rename/n.md": "trio\n",
        ".claude/trio.json": "{}\n",
    })
    assert lib.name_check_is_live(lib.tracked_files(r), NM)
    bad = lib.check_repo(r, NM)
    # the fixture holds none of the map's anchor files, so the check also reports those entries; this test reads the rest
    assert any(b.startswith("map: ") and "none of its listed paths is tracked" in b for b in bad)
    joined = "\n".join(b for b in bad if not b.startswith("map: "))
    assert "docs/trio-guard.md: path" in joined
    assert "docs/b.md:1: old name" in joined and "docs/b.md:2: mixed-case" in joined
    assert "board/" not in joined and "tools/rename" not in joined and ".claude" not in joined  # exempt: history, tools, pending .claude
    # once the governing patch has landed, .claude is checked too
    (r / ".claude" / "atrio.json").write_text("{}\n")
    git(r, "add", "-A")
    assert any(b.startswith(".claude/trio.json") for b in lib.check_repo(r, NM))


def test_dormant_while_old_names_live(tmp_path):
    r = make(tmp_path, {"skills/trio/SKILL.md": "trio\n"})
    assert not lib.name_check_is_live(lib.tracked_files(r), NM)
