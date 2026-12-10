---
name: ceo-trio-tl-oldtonew
description: >
  Hands the Team lead seat of the CEO-Trio repository over: in place at the gauge's 60 % line, so the same window
  boots again as /ceo-trio-tl after the compaction; or to a new window, only when the CEO or the CTO asks. Use when the
  gauge says to run /ceo-trio-tl-oldtonew, when the CEO runs it, or when the CEO or the CTO asks to hand the TL over.
---

# /ceo-trio-tl-oldtonew

The rules: `skills/trio/STANDARD.md` §8.

## In place (the default)
1. Reach a safe step: no merge half-done, no brief unacknowledged, no review verdict unrecorded.
2. Tell the CTO and the Architect, in one line: "TL handing over in place; back after the compaction".
3. Rewrite `board/state/tl.md` in place, under its headings, at most about 150 lines. Never append; history
   goes to git. Write pointers (brief ids, agent task ids, branches, worktrees, heads), not copies. The file is
   public: name a file outside the repo by a placeholder, never a machine path.
4. Run the `handed-off` command that the gauge's 60 % line gives. If no line gave one, run from the repo root, in
   Bash: `"<PY>" -I skills/compaction-roleopt/roleopt_gauge.py handed-off <first 8 of $CLAUDE_CODE_SESSION_ID>`.

The compaction follows, and this window boots again as `/ceo-trio-tl`. Your sub-agents keep running through it.

## To a new window (only when the CEO or the CTO asks)
1. Stop your own sub-agents and verify each one's branch is pushed: they die with this window.
2. Steps 1 to 3 above, with the line "TL handing over to a new window".
3. Run the same `handed-off` command with `--retire`.
4. Tell the CTO: the CEO opens a new window with the TL launch line, then `/ceo-trio-tl`, then closes this one. The
   new session's claim raises the seat's generation.
