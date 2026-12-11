---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-installer-tail
head: a2a46a63bcb374a434dd76ac8817db1ef884ba57
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N1-tail at a2a46a63: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer). Suite at the head: `849 passed, 11 skipped`
(Windows); `tools/test_install.py` 59 passed in WSL `ceo-trio-test`. Sits on main 71b5fe5; merges without conflict.
All six new tests fail against main's installer, and a mutation restoring the old order fails the new rename test.

**What it does:** closes lane N1's round-2 follow-ups (`issue-ceo-trio-20261211-4-installer-ebec5afb.md`): the
"Next:" line names the new profile path; the profile rename comes before the old link's removal, and every failure
says "Run the installer again to finish"; a real folder at the other generation's path gets its own message; the
both-folders message names the way past; a generation is recognised by `skills/<name>/SKILL.md`; the docstring
states the whole-run block. Round 2's S1, S2, Nice 1 and Nice 3 are closed. S3 is closed except in the both-folders
case (Should fix 1). Nice 2 is closed in the docstring and partly closed in `docs/adopting.md`.

## Must fix
None.

## Should fix
1. `install.py:281-283`: with both profile folders and a real folder (not a link) at `skills/trio`, the "Also, ..."
   clause still offers `--uninstall` and `--old-checkout`. Nothing changes on disk, and the next run gives the right
   message. Fix: add the clause only when `is_link(olink)`.
2. `docs/migrating-to-atrio.md:141-146` (on main, the Architect's): after this merge, the failed-rename row and the
   "Next:" row describe the old installer, and the `--replace` line does not cover the whole-run block for a real
   folder.

## Nice to have
1. `install.py:258-259`: the `plan_install` docstring states the old order.
2. `docs/adopting.md:46-56`: the step list reads as the old order, and the real-folder case is not framed as a
   stop case.

**Probes:** 18 on Windows (real junctions) and 17 in WSL (real symlinks), including a real open handle in the
profile folder during the rename (old link and profile kept; rerun finishes with the private file intact). All
passed except the one behind Should fix 1. **Not checked:** UNC targets, file symlinks on Windows, Windows refusing
the old link's own removal, disk-full partial writes.

**The TL's disposition:** merge at this head. Should fix 1 and Nice 1 are a message and a docstring, with no effect
on data. They are recorded as a finding in the lane file rather than opening a third installer round. Should fix 2
and Nice 2 go to the Architect, who owns those pages.
