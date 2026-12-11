---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-anchors
head: 19599c410bc69c9cc60af24d0625a1ceb5365c13
class: high-assurance (output CEO-gated)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N2a-anchors at 19599c41: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (reviewed together with N6-fix, separate verdicts). A map entry
that matches nothing now stops the script and is a check problem. The script on a fresh clone: 9 renames, 28 edits,
11 governing files; with the patch applied the check is live with 0 problems and the suite gives `1456 passed,
3 skipped`. The version line, `install.py`'s table and `docs/adopting.md`'s two-generation sentence come out right; a
second run changes nothing. `tools/rename` at the head: `331 passed, 1 skipped`.

## Must fix
None.

## Should fix
1. `tools/rename/rename_lib.py:174-175`, `test_rename.py:731`: an entry whose listed files are ALL absent is skipped,
   so a moved file turns kept text into nonsense while the script and the check stay silent (proved with
   `git mv docs/adopting.md ...`). The suite's real-tree test catches it. No entry is in that state today. Fix: report
   "none of its listed paths is tracked"; invert the test.

## Nice to have
1. `name_map.json:182-186`: `TRIOGUARD` becomes `atrioGUARD`, a mixed form the check passes. None in the tree.
2. `a trioGuard` becomes `a atrioGuard`. None in the tree.

**Not checked:** WSL; the frozen-head run; the governing patch beyond applying cleanly; live runs.

**The TL's disposition:** merge at this head. Should fix 1 is folded into a small follow-up reviewed with N6-fix's
next round.
