---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-guard-tail
head: 9703dbedbe5ac0371942fe988b65957987bfffd9
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N6-tail at 9703dbed: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, against the CEO's guard bar). Full suite in a git
clone at the head: `1266 passed, 4 skipped`. 23 of the new tests fail against the base guard. About 75 command lines
through the hook entry (Bash and PowerShell; root, worktree and scratch; worker, reviewer, TL), regressions against
both the head and the base.

**Round 2 of N6 (`issue-ceo-trio-20261211-4-guard-shell-27f69091.md`):** Should-fixes 1 and 2 and Nice 1 to 4 are
closed. `settings.local.json` stays refused for every caller; the merge and push scan is unchanged.

## Must fix
None.

## Should fix
1. `tools/trio_guard.py:228`, `:236-237`, `:295`: `Rename-Item skills/trio trio-old`, `rni` and `ren` pass for the
   reviewer and the TL; they skip the folder check that `rm`, `mv`, `Remove-Item` and `Move-Item` get. Not new.

## Nice to have
1. `trio_guard.py:346`: new in this change. A delimiter starting with a digit or a backslash (`$((1<<2))`,
   `<<\EOF`) waits for an end line that never comes, so a write after it passes (the base refused it).
2. `trio_guard.py:362`: new. Any shell on a here-document's line makes the body read as commands.
3. `docs/trio-guard.md:141`, `:135`, `:142`: one limits line now reads as contradicting line 127; two lines unwrapped.

**Not checked:** live runs; Linux, macOS; PowerShell's shortened parameter names.

**The TL's disposition:** merge at this head. Should-fix 1 and Nice 1 to 3 go to one last micro-fold, reviewed with
lane N2a-anchors before the freeze. Nice 1 is a regression from this lane and is not left behind.
