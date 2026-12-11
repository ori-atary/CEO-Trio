---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-govtest-fix
head: 808b5adf51ca0d03b6ab20f5e2c4c77a47560697
class: standard (tests; a scoped review)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of the governing-tests fix at 808b5adf: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result.

**What it fixes:** the final rehearsal found three tests in `tools/test_atrio_governing.py` that walked `.claude/`
with glob, untracked files included. So the interpreter-path check failed once runbook step 5c wrote `ATRIO_PY` into
the untracked `.claude/settings.local.json`. They now list `git ls-files -- .claude`, from the repository root, with a
timeout.

**Evidence:**
- **On the composed tree** (rename plus governing patch, with an untracked `settings.local.json` holding a path):
  `391 passed, 0 skipped`. The old body fails there, the new one passes.
- **Tracked faults still fail:** a machine path, `python.exe`, the old test command, `allowed-tools`, `permissions`.
- **The file lists match:** the old and new sets are identical on clean trees; with `settings.local.json`, the only
  difference is that file.
- **The pytest folder doesn't matter:** the checks list the composed tree's files whichever folder pytest starts in.

## Must fix
None.

## Should fix
None.

## Nice to have
1. `:239`: the grants check lacks `p.is_file()`. A tracked file deleted from disk but not from git crashes the test
   (loudly, safely).
2. A new governing file is checked only once staged, which matches "tracked" and the merge road.

**Not checked:** the full suite (the worker ran it: `2351 passed, 3 skipped` composed); a non-UTF-8 path.

**The TL's disposition:** merge at this head, then re-freeze; Nice 1 goes to the post-cut-over list.
