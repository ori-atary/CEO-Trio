---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-tail
head: df3a4e72c163d12a6e2f776f0167d8430d178887
class: high-assurance (output CEO-gated)
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of lane N2a-tail at df3a4e72: FAIL (an open keep-marker block is still silent)

Recorded by the TL from the reviewer's own result (a fresh reviewer). Full suite at the head: `1109 passed,
4 skipped`. The script on a fresh clone: 8 renames, 27 edits, 11 governing files to the patch, nothing under
`.claude/**`, `board/**` or the consults. With the patch applied: `1110 passed, 3 skipped`, the check live and
0 problems. The patch is byte-identical to b3ae5bc's, and a second run changes nothing.

**ded847fe's items:** Should-fixes 2 to 4 are closed. Nice-to-haves 1 to 3 and 5 are closed. Nice-to-have 4 is
closed for Latin-1 and still open for UTF-16 (Should fix 1).

## Must fix
1. `tools/rename/rename_lib.py:196-203` (script) and `:308-313` (check): a `rename:keep-begin` with no
   `rename:keep-end` exempts the rest of the file in both tools, silently (proved: the check gave `[]`, and the script
   exited 0 and left the file). Fix: if the block is still open at the end of the file, raise `KeepRegionError` with
   the begin line; tests for both tools.

## Should fix
1. `rename_lib.py:232-233`: any NUL-holding file counts as binary, so a UTF-16 text file (with a BOM) is skipped by
   both tools, silently (proved). Fix: treat a NUL-holding file as bad unless the map lists it (none is tracked
   today), or at least a `FF FE`/`FE FF` start.

## Nice to have
1. `name_map.json:46`, `:50`: the real-id entry masks the id first, so the longer branch-name and history-link
   patterns never match; put them first.
2. `rename_lib.py:257-284`: still silent: `ceotrio`, `CEOTRIO`, `TrioGuard`, `ATRIO=1`, `skill:ATRIO`. A Markdown
   reference definition `[ATRIO]: https://...` is flagged (a false positive).
3. `name_map.json:127-131`: `CEOTrio` maps to `ATRIO`, so `CEOTrio()` becomes a form the check rejects, and
   `class CEOTrio:` becomes an upper-case identifier, against the casing rule. No occurrence today.

**Not checked:** WSL; the README swap; the N3+D patch beyond the script's renames; the run on the frozen head; any
live run.
