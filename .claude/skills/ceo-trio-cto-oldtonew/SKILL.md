---
name: ceo-trio-cto-oldtonew
description: >
  Hands the CTO seat of the CEO-Trio repository over: in place at the gauge's 60 % line, so the same window boots again
  as /ceo-trio-cto after the compaction; or to a new window, only when the CEO or the CTO asks. Use when the gauge says
  to run /ceo-trio-cto-oldtonew, when the CEO runs it, or when the CEO asks to hand the CTO over.
---

# /ceo-trio-cto-oldtonew

The rules: `skills/trio/STANDARD.md` §8.

## In place (the default)
1. Reach a safe step: no merge cleared and half-done, no brief unacknowledged.
2. Tell the Architect and the TL, in one line: "CTO handing over in place; back after the compaction".
3. Rewrite `board/state/cto.md` in place, under its headings, at most about 150 lines. Never append; history
   goes to git. Write pointers (brief ids, agent task ids, paths, commits), not copies. The file is public: name a
   file outside the repo by a placeholder, never a machine path.
4. Run the `handed-off` command that the gauge's 60 % line gives. If no line gave one, run from the repo root, in
   Bash: `"<PY>" -I skills/compaction-roleopt/roleopt_gauge.py handed-off <first 8 of $CLAUDE_CODE_SESSION_ID>`.

The compaction follows, and this window boots again as `/ceo-trio-cto`.

## To a new window (only when the CEO or the CTO asks)
1. Stop your own sub-agents and verify their work is pushed: they die with this window.
2. Steps 1 to 3 above, with the line "CTO handing over to a new window".
3. Run the same `handed-off` command with `--retire`.
4. Tell the CEO: open a new window with the CTO launch line, then `/ceo-trio-cto`, then close this one. The new
   session's claim raises the seat's generation.
