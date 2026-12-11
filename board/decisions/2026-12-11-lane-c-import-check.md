---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-1
---
# The merge tool's import check over-approximates

**The CEO's words**, after lane C's third FAIL at 839457b5 (`board/reviews/issue-ceo-trio-20261211-1-merge-tool-839457b5.md`),
choosing among a blunt rule, patching the seven cases, and dropping the check: "Blunt rule".

**The ruling.** It enforces `2026-12-11-instruction-files.md` and supersedes nothing.
- The merge tool does not parse Markdown. It refuses an instruction file (`CLAUDE.md`, `CLAUDE.local.md`,
  `AGENTS.md`, at any depth) that holds an `@` not preceded by an ASCII letter or digit, and one that is not strict
  UTF-8 or that holds a NUL byte.
- Accepted cost: a harmless `@` in a code example in an instruction file is refused. Main has none today.
- Lane C gets one fold (this rule, a test per hidden-import text from the review, and the stale lines of
  `docs/merge-tool.md`), then one fresh strict review. About $12. Brief 1 lands near $203 of $210, past the $195
  alarm.
