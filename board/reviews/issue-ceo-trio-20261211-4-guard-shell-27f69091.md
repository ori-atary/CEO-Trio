---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-guard-shell
head: 27f690913b9bdfda0001cf808217a4a5d5c112bd
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N6 at 27f69091 (round 2): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, against the CEO's guard bar). Full suite in a
git clone at the head: `1214 passed, 4 skipped`. About 60 command lines across the TL, the worker and the reviewer,
in Bash and PowerShell, with the cwd at the root, a worktree or scratch; the hook entry run three times.

**Round 1 (`issue-ceo-trio-20261211-4-guard-shell-2b8817eb.md`):** Should-fixes 1 to 7 and Nice 1 and 2 are closed
(Should-fix 7 as the CTO ruled). The merge and push scan still reads here-document bodies where it must.

## Must fix
None.

## Should fix
1. `trio_guard.py:316`, `:342`, `:430-433`, `:445-449`: `mv` and `Move-Item` mark their DESTINATION as removed,
   so `mv /tmp/notes.md .` is refused as "the repository root", and `cd <worktree> && mv sub/helper.py .` is
   refused through the real hook. This is new in the fold. Fix: mark only the sources destructive; tests.
2. `trio_guard.py:420-424`, `:444`, `docs/trio-guard.md:128`: the cautious `cd` reading refuses honest scratch
   work (building a fixture's `.claude/` in scratch) with a reason the agent cannot see through. Keep the cautious
   reading; say in the reason that a relative name was read against the session folder, and that a full path in
   scratch passes.

## Nice to have
1. `trio_guard.py:315`: a here-document delimiter must be a plain identifier (`<<'END-NOTE'` re-reads the body;
   an unquoted `<<END-NOTE` skips the rest of the command).
2. `trio_guard.py:306-309`: a `sed` script holding `~` is read as a file name.
3. `trio_guard.py:239`, `:317`: `New-Item -Path . -Name CLAUDE.md` and `Push-Location` are missed.
4. A body fed to `bash`, `sh` or `pwsh` is skipped by the write scan (named in the docs).

**Not checked:** live runs (the cwd a sub-agent's hook receives after a `cd`); Linux, macOS.

**The TL's disposition:** merge at this head (dormant until armed at the cut-over). Should-fixes 1 and 2 and the
Nice-to-haves go to lane N6-tail, reviewed before the freeze.
