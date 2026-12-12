---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rehearsal-7
head: 0d4937d12d42bc6916d21628cb6a9f13c21111b7
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of N5's runbook branch, re-cut and folded, at 0d4937d1: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result. The branch re-cuts N5 on `main` (cf9da66 and 7f66ff6 carry the
patch ids of 6539f991 and b21c66a) and folds the review at b21c66a7 in 0d4937d. Scope: a full stage-2 review of
7f66ff6..0d4937d, every earlier finding, and stage 1 for landing now. This is the one fresh review `-4/cto/49`
allows.

**Stage 1 passes;** the class (standard) is right; no governing or CEO-gated path is in the diff; the four files hold
only allowed characters and no personal data, machine path or secret.

**The reviewer's own checks** (outside the repository): `tools/rename/` and `tools/test_rehearsal.py` at the head,
368 passed; on the merge with `main` at 19e4729, the name check and `test_rehearsal.py`, 88 passed, the repository
check live. With a copy of the name map lacking the three new entries, they hide 29 hits, all in the three files and
all intended (the old generation as fixture data, new-then-old lookups, and history in the runbook). A mutation
removing the undo's tree check makes the new test fail.

## Must fix
None.

## Should fix
None.

## Nice to have
1. `docs/atrio-cutover-runbook.md:62` (step 6) names `.claude/atrio.json`, which did not exist until step 9; the
   status paragraph's "except where a line says otherwise" does not mark lines 62, 65, 116 and 166 as current names.
   Fix: "`.claude/trio.json` (now `.claude/atrio.json`)", or list the lines in the status paragraph.
2. `docs/atrio-cutover-runbook.md:67`: `--boot-role` starts the call with the caller's environment merged in
   (`tools/rehearsal.py:161-171`, `:271-277`), so an API key in the environment logs it in and it spends, under its
   cap. Fix: "starts the same call, under a scratch config folder with no login unless an API key is in the
   environment".
3. `tools/rename/name_map.json`: the three exemptions cover whole files, so a later stale name in them is not
   flagged. `keep_lines` or `keep_regions` would be narrower; whole-file exemption is the map's existing practice.

## Earlier findings (review at b21c66a7)
Must 1, Should 1 to 3 and Nice 1 to 3 are resolved; Should 2's config name left Nice 1 above, Nice 1's wording left
Nice 2 above. Nice 4 stands, out of scope.

## The reviewer's own slip, reported by it and checked by the TL
Its first command was blocked by a hook, so its scratch folder was not made; the next command's `cd` failed and its
staging step ran in the main checkout, staging the CEO's two untracked images. It unstaged them at once
(`git rm --cached`). The TL checked: both files are on disk and untracked, the index is empty, and no commit in any
branch holds them.

**Not checked:** the full suite on the merge result (the merge tool runs it); WSL; a full harness run with the real
rename script and patch; any live run; stage 2 and step 13 as they ran.
