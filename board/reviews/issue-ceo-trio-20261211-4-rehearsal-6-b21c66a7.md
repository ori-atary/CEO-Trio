---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rehearsal-6
head: b21c66a70f8e20261719e2287cfb97038d65c6f7
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of N5's runbook branch at b21c66a7: FAIL

Recorded by the TL from the reviewer's own result. Scope: a full stage-2 review of the delta 6539f991..b21c66a (the
fold of the review at 6539f991), and stage 1 for landing the whole branch on `main` after the cut-over.

**Stage 1 passes:** the cut-over record names this runbook, the Architect's doc edits wait for it, and brief 2's lane
V reuses the harness. It cannot land in this form.

**The reviewer's own checks** (outside the repository): the name check passes on `main` alone and fails with 32 hits on
`main` plus the three files; `tools/test_rehearsal.py` passes on `main` plus the branch (35 passed); the dry-run
check, run against `main`'s installer with its prerequisite check stubbed, flags every changing plan line.

## Must fix
1. **Landing breaks the name check on `main`.** The runbook (lines 6, 23, 59-62, 64, 115, 165), `tools/rehearsal.py`
   (46-48, 436, 551) and `tools/test_rehearsal.py` (23-24, 77, 83, 97, 101-102, 146, 301, 310, 317) hold old names.
   The check in `tools/rename/test_name_check.py` is live on today's `main`, and no exemption covers these paths, so
   the required suite goes red. Fix in `tools/rename/name_map.json`: add the runbook to `history_paths` (the record
   of the cut-over as planned and run), and the two harness files to `exempt_paths` (the harness simulates the old
   generation as data). Do not rename the harness's old names: they are the generation it rehearses.

## Should fix
1. The runbook still reads as a plan not yet run (`:6-9`, `:136-140`): "not been run on the real checkout yet", open
   points the cut-over answered, "twice" for a rehearsal that passed three times. Add a status paragraph pointing to
   `board/briefs/ceo-trio-20261211-4/cutover-record.md`, saying names are as before the rename, and close the open
   points.
2. Paths that no longer exist (`:64`, `:115`, `:165` name the guard doc by its old name; `:61` the old config name).
   Line 115 is the lock-out recovery pointer. Point at `docs/atrio-guard.md`, or map old to new in the status
   paragraph.
3. `tools/test_rehearsal.py:422-424`: `test_boot_role_needs_boot_expect_too` leaves `--claude` at its default; if the
   check at `rehearsal.py:699` regressed, pytest would start a real `claude -p` with bypassed permissions. Pass
   `--claude` pointing at a missing file under `tmp_path`.

## Nice to have
1. `runbook:66`: "with nothing linked into it" is false at step 11; `--boot-role` builds the same arguments only, and
   under the scratch config it has no login.
2. `runbook:105-106`: the TL reopens as `/atrio-tl` in every case; step 1's reopen uses `/atrio` after step 7.
3. `test_rehearsal.py:427-429`: add a negative test where the undo's `git diff --quiet` returns 1 and the run stops.
4. The earlier Nice items stand (for example, `arming-variable` cannot fail for a real reason).

## The earlier Should-fix (review at 6539f991)
All ten are resolved; Should 1 and 2 leave the wording slips Nice 1 and 2 above, and Should 9's test is Should 3.

**Not checked:** a full harness run with the real rename script and patch; WSL; the full suite on `main` plus the
branch; the installer's prerequisite path; stage 2 as it ran.
