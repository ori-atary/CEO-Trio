---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-installer
head: ebec5afbd9d9c2ab47c12dd4e4db2765b4d76279
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N1 at ebec5afb (round 2): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer). Suite at the head: `843 passed, 11 skipped`
(Windows); `tools/test_install.py` 53 passed on Windows and in WSL `ceo-trio-test`. It merges into main without
a conflict. Stage 1 passes: the adopted design, renames nothing, dormant on today's names (probed), no `.claude/**`.

**The previous review (a21940f4):** S1 to S4 and the three Nice-to-haves are closed (the migration doc's half of
Nice 1 belongs to N4). The Architect's bar for S1 is met, including a dangling foreign link and `--replace`.

## Must fix
None.

## Should fix
1. `install.py:432-434`, `:464`: after a migration the closing "Next:" line names the old profile path. A user who
   follows it creates `ceo-trio/LOCAL.md`, and the next run refuses with "Both profile folders exist". Reproduced on
   Windows and WSL. Fix: a separate variable for the values check; keep `prof` as the new path; a test.
2. `install.py:261-287`, `:451-460`: the old link is removed before the folder rename. A handle open in `ceo-trio/`
   (Windows) makes the rename fail and leaves neither skill link. A second run converges, so nothing is lost. Fix:
   plan the rename before the removal; "Run the installer again to finish" on failure; a test.
3. `install.py:268-270`, `:278-283`: when the other generation's path is a real folder, the block message offers
   `--uninstall` and `--old-checkout`, which do not help. Fix: its own message.

## Nice to have
1. `install.py:73`: a stray untracked file in the other generation's skill folder makes the installer refuse
   ("holds both"); detect by `skills/<name>/SKILL.md`.
2. `docs/adopting.md:47`, `install.py:9-12`: the docs do not state the whole-run block.
3. `install.py:275-277`: with both profile folders and a foreign old link, the message omits the way past.

**Probes:** 16 on Windows (real junctions) and 13 in WSL (real symlinks); old to new to old to new with backups and
private files lost no byte. **Not checked:** UNC targets, file symlinks on Windows, the stage-2 copy of the
per-project folder, the rename script's output applied to `install.py`, a merge with lane P (0376e28).

**The TL's disposition:** merge at this head (accepted on STANDARD §6). The three Should-fixes and the Nice-to-haves
go to a follow-up lane, N1-tail, reviewed before the cut-over (the I-tail precedent of brief 2).
