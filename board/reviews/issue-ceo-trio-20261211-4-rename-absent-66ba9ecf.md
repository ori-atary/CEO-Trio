---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-absent
head: 66ba9ecffadb2f892715c9cfb94c39bf76b84b5f
class: standard (a one-time tool: the change only, per the CTO)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of -rename-absent at 66ba9ecf: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (reviewed together with N6-fix round 2, separate verdicts).

**What it closes:** a keep entry whose files are all untracked now stops the rename before any write and is a
name-check problem (`...-rename-anchors-19599c41.md`, Should fix 1). The approved README line tests read `README.md`
and run (`...-readme-d143448e.md`, Should fix 1 and Nice 1).

**Evidence:**
- **Injected fault:** with `git mv docs/adopting.md docs/adopting-moved.md`, the head exits 2 and writes nothing;
  the base exits 0 silently.
- **The test changes are honest:** the fixture files hold only the anchors' lines, and no assertion was loosened.
- **The rename on a clone, and on main plus N6-fix:** 9 renames, 28 edits and 11 governing files; the check is live
  with 0 problems, and a second run changes nothing.
- **`tools/rename`:** `331 passed, 1 skipped` at the head; `332 passed` renamed.

## Must fix
None.

## Should fix
None.

## Nice to have
1. `test_rename.py:736-741`: the inverted test does not show that `rn.main` returns 2 and leaves the tree unchanged
   (proved by hand).
2. `test_real_files.py:54-55`: a missing `README.md` would make the approved-line tests skip, not fail.

**Not checked:** the full suite at this head; WSL; the runbook.

**The TL's disposition:** merge at this head; the Nice-to-haves go to the backlog.
