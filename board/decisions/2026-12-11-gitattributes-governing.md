---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-1
---
# `.gitattributes` is governing, and brief 1's grant rises to $250

**The CEO's words**, after lane C's fourth FAIL at 8c33097f (`board/reviews/issue-ceo-trio-20261211-1-merge-tool-8c33097f.md`):
"Govern .gitattributes", and on the grant: "+$40, to $250".

**The ruling.** It extends `2026-12-11-instruction-files.md` and `2026-12-11-lane-c-import-check.md`, and supersedes
nothing.
- `**/.gitattributes` is governing: it changes only in the CEO's `/trio` window. A checkout attribute (a filter, a
  working-tree encoding) can change an instruction file's bytes after review, so the whole class closes at its one
  file. None exists on `main` today.
- The merge tool also refuses a merge result in which an instruction file carries a `filter` or
  `working-tree-encoding` attribute (`git check-attr --cached`). That covers what is already set.
- Lane C gets one fold (both points, the review's two fail-closed nice-to-haves and the stale doc line), then one
  fresh strict review. The pattern also goes into lane D's patch.

**The grant.** Brief 1's grant goes from $210 to $250 (about $191 spent), which covers lane C's fold, lane D and one
more failed round. The alarm is at $230. A fifth FAIL on lane C holds it for the CEO again.
