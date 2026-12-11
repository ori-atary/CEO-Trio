---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-guard-fix
head: 47a974eb0edfa4962e09466725b04b7a5fa702ca
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane N6-fix at 47a974eb: FAIL (`timeout` hides a claude start)

Recorded by the TL from the reviewer's own result (a fresh reviewer, against the CEO's guard bar; reviewed together
with N2a-anchors, separate verdicts). About 120 hook-shaped calls for worker, reviewer, TL, CTO and Architect, in Bash
and PowerShell; every rename form and claude start passes on the base and is refused at the head. The follow-ups of
`...-guard-tail-9703dbed.md` (Should fix 1, Nice 1 and 2) are closed.

## Must fix
1. `tools/trio_guard.py:594-610`, root `:61`, `:204-205` (`WRAPPERS`): `timeout` is not read as a wrapper, so
   `timeout 600 claude -p ...` passes for a worker, a reviewer, the CTO and an uncapped TL start in the project. Not a
   crafted input: the machine rules tell agents to wrap runs in `timeout`. Same root: `timeout 60 git push origin main`
   (worker), `timeout 30 rm -rf skills/trio` (TL), older. Fix: strip `timeout` (options and duration), `stdbuf`,
   `nice`, `winpty` in `_parse`; a negative test per caller. Marked ceo_only because the docs had named it a limit;
   the fold closes it, so no waiver is asked.

## Should fix
1. `trio_guard.py:197-198`: a whole-number budget before a redirect (`--max-budget-usd 1 < /dev/null`) is dropped as
   a descriptor, so the TL's own permitted form is refused with a wrong reason.

## Nice to have
1. `:534`, `:604`: `npm view` / `npm ls` of the package are refused as starts; count only the runners.
2. `:399`: any `((` earlier on the line stops a here-document body being skipped.
3. `:552-563`: the unquoted `cmd /c` reading is not used by the write scan (`cmd /c ren skills\trio old` passes).
4. `:539`: `CLAUDE_RULE` cites I6; the ruling is not I6.
5. `docs/trio-guard.md:118`, `:163-164`: unwrapped lines.

**Not checked:** live runs; Linux, macOS; PowerShell's shortened parameters; a real hook's cwd. One `test_merge.py`
test failed once under load and passed three reruns (a flake, outside this lane).
