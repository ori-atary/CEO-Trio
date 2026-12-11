---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-guard-fix
head: 2bf6744549b13819822ac24cf7f5574e72b9c4ba
class: high-assurance
stage: 2
round: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane N6-fix at 2bf67445 (round 2): FAIL (`Start-Process` is exempt from the any-word rule)

Recorded by the TL from the reviewer's own result (a fresh reviewer, against the CEO's guard bar; reviewed together
with -rename-absent, separate verdicts). About 560 hook-shaped calls for every role in Bash and PowerShell.

**Round 1 is closed:**
- `timeout 600 claude -p` and the same start behind `stdbuf`, `nice`, `winpty`, `env`, `nohup`, `time`, `xargs`,
  `bash -c`, `cmd //c`, `$( )`, a here-document fed to a shell and the package runners are all refused.
- Pushes and writes behind wrappers are refused.
- The TL's budget before a redirect passes.
- Nice-to-haves 1 to 4 are closed.

**Merge onto f33b18f:** clean. `1548 passed, 4 skipped` without `test_merge.py`; `171 passed, 3 skipped` with it alone.

## Must fix
1. `tools/trio_guard.py:666-669`: the `Start-Process`/`saps` branch checks only the program it starts, and its `elif`
   skips the any-word check. So `Start-Process wt -ArgumentList 'claude'`, `Start-Process pwsh -ArgumentList
   '-NoExit','-Command','claude'`, `Start-Process cmd -ArgumentList '/c','claude -p hi'` and the `-FilePath powershell`
   form pass for every role. These are plausible on this machine's main shell. `docs/trio-guard.md:179-184` is false
   for this branch.

## Should fix
1. `:636-639`, `:632-633`: `npx.cmd` and `npm.cmd` are not read as package runners (`_base` strips only `.exe`).
2. `:229`, `:575-580`: a backtick substitution (`` out=`claude -p hi` ``) and a script block with no space
   (`{claude -p hi}`) are missed.

## Nice to have
1. `:835-841`: `echo git push origin main` is refused as a push.
2. No test covers the forms above.
3. `docs/trio-guard.md:180` is 121 characters, and `:165-166` breaks mid-sentence.

**For the CTO (not a finding):** the TL's allowed form also accepts `--dangerously-skip-permissions`.

**Not checked:** live runs; Linux and macOS; a real hook's cwd and stdin.
