---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-merge-checks
head: 4edfe42877fb4a44d9d0b0b5949d18dcc62becd2
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [S1]
---
# Review of lane N2b at 4edfe428: FAIL (the guard probe never sends a main-window call)

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly; an earlier reviewer was stopped
at the budget hold before a verdict). Suite at the head: `1241 passed, 4 skipped`; merged onto main 97e2413:
`1503 passed, 4 skipped`. Invisible text, `board/**` main-only and lane C's leftovers hold under strict probing
(tag, zero-width, private-use and unassigned characters in nested and gated files refused; `board` in odd case,
renames, deletes refused). Lane C's closed routes stay closed.

## Must fix
1. `tools/merge.py:307-310`: both probe calls carry an `agent_type`, so the guard's main-window branch is never run.
   Proved: a guard changed only in that branch to exit 2, or to deny, merged with a PASS. Once armed, that guard
   blocks every window, the governance window included (finding A9). Fix: a first probe call with no `agent_type` and
   the real hook fields; a test built from that mutation.

## Should fix
1. **For the CEO:** control characters (category Cc) hide text too. `STANDARD.md` holding an escape sequence that
   hides a sentence, and a carriage return that overwrites a line in a nested `CLAUDE.md`, both merged with a PASS
   and a go. Fix: also refuse Cc other than TAB, LF, and CR before LF. Main holds none today.
2. `docs/merge-tool.md:275-281`: the "Planned, not built" section lists what this lane built.

## Nice to have
1. `tools/merge.py:291`: an unused `run=` parameter.
2. `:311`: `PYTHONDONTWRITEBYTECODE` has no effect under `-I`.
3. `:487-494`: a malformed `main_only` is checked only when there is a name to check; validate it next to the config
   gate.
4. `:54`: `GUARD_ENTRY` is a constant, not the path the result's hook runs.
5. The `role` entry is not probed.

**The two judgement calls:** the reviewer agrees with both. A non-UTF-8 gated or governing file is refused even when
binary, and `docs/board/x` is not refused.

**Not checked:** Linux; live runs; whether a terminal hides the escape-sequence text (the bytes were checked); two
copies of the tool at once.
