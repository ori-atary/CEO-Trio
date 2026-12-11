---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-install
head: 1e3ed8c896f80572ae3a552f7390c59fedb64261
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1, 2]
ceo_only: [1]
---
# Review of lane I at 1e3ed8c8: FAIL (two Must-fixes, one data-loss)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier). Suite at the head, exported:
`51 passed`. Real CLI runs (install, re-run, uninstall with real junctions, temporary config folder) behaved as
specified; `install.ps1 -DryRun` and a missing interpreter behave right.

**What this change does:** `install.py` (check, plan, act; links the two entry-point skills; creates the profile from
the example; refuses what is in the way unless `--replace`; `--uninstall` removes only our links); `install.ps1` as
a thin wrapper; `skills/trio/LOCAL.example.md`; 19 tests; `docs/adopting.md` with the WSL run.

**Stage 1: PASS.**

## Must fix
1. **Data loss:** when `<config>/skills` is itself a link to the checkout's `skills/`, `classify` reports the
   checkout's own `skills/trio` as "a real folder" and advises `--replace`, which then moves the checkout's skill
   folder out of the repository into a backup and crashes (reproduced: 10 files down to 7). Fix: a state for "this is
   the target, reached through a linked parent", always refused, with a test.
2. A failure partway through the actions prints a traceback and never the changes already made, nor where a
   `--replace` backup went (reproduced with an injected link failure). Breaks "report exactly what it changed". Fix:
   on an exception, print the changes so far, the failing action and the backup path; exit 1; a test.

## Should fix
3. `LOCAL.example.md:8-9, :27` says the gauge reads the values block today; that arrives with lane G.
4. `docs/adopting.md:25` says both skills read the profile; with another config folder they do not yet (the
   `SKILL.md` files hard-code the home path).
5. `docs/adopting.md:105` ("32 pass") and `:15` ("Windows 11 is the only platform tested") become false.

## Nice to have
6. The written test command (`pytest skills`) skips `tools/test_install.py` (lane D of brief 1 changes it).
7. The profile's `python` is a native Windows path; hooks run in Git Bash; state the expected form.

**For lane R:** the README's `.\install.ps1` now needs `-Python`; "conflicting installations are backed up" and "does
not generate this file" are no longer true.

**Not checked:** WSL and Linux symlinks (not re-run); a live `claude` run; the `mklink /J` fallback; a cross-volume
`--replace` beyond the injected fault.
