"""The transform on this repository's own tracked files (brief ceo-trio-20261211-4, lane N2a, review finding 2).

A name check cannot see a sentence that the rename makes false ("the old names (skills/atrio) and the new ones
(skills/atrio)"). So this test runs the transform on the real files and asserts a list of sentences that must come
through. It holds on both sides of the rename: the old names and the renamed branch both pass. Add a sentence here
when the Architect's read of a trial finds one the rename must keep.
"""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rename_lib as lib  # noqa: E402

REPO = HERE.parent.parent
NM = lib.NameMap.load()

MUST_SURVIVE = [
    ("docs/adopting.md", "The installer knows the old names (`skills/trio`, profile folder `ceo-trio/`) and\n"
                         "the new ones (`skills/atrio`, profile folder `atrio/`), and makes the machine match the checkout it is run from."),
    ("docs/readme-atrio-draft.md", "ATRIO was formerly named CEO-Trio. If you installed it under that name, see"),
    ("docs/readme-atrio-draft.md", "[Moving from CEO Trio to ATRIO](docs/migrating-to-atrio.md)."),
    ("docs/readme-atrio-draft.md", "- [x] Migration from a CEO-Trio installation."),
    ("install.py", "GENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))"),
    ("install.py", "skills/trio or skills/atrio"),
    ("tools/test_install.py", "OLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')"),
]

MUST_NOT_APPEAR = ["ATRIO was formerly named ATRIO", "Moving from ATRIO to ATRIO", "from a ATRIO installation",
                   "old names (`skills/atrio`"]


@pytest.fixture(scope="module")
def converted():
    NM.params["in_force"] = "2027-01-02"
    out = {}
    for path in lib.tracked_files(REPO):
        if lib.is_history(path, NM) or lib.is_tool(path, NM):
            continue
        text = lib.read_text(REPO / path)
        if text is not None:
            out[path] = lib.transform_text(text.replace("\r\n", "\n"), NM, path)
    NM.params.clear()
    return out


@pytest.mark.parametrize("path,sentence", MUST_SURVIVE)
def test_sentence_survives(converted, path, sentence):
    if path not in converted:
        pytest.skip("%s is not in this checkout" % path)
    assert sentence in converted[path]


def test_no_sentence_says_a_name_twice(converted):
    for path, text in converted.items():
        for bad in MUST_NOT_APPEAR:
            assert bad not in text, "%s: %s" % (path, bad)


def test_board_and_exempt_paths_are_never_converted(converted):
    assert not [p for p in converted if p.startswith("board/") or p.startswith("tools/rename/")
                or p == "docs/migrating-to-atrio.md"]
