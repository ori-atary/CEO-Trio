---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename
head: 12ad74f594d35162bf46bba5a3ebeae619f1bd80
class: CEO-gated content (a mechanical delta check, `/cto/32`; the CEO's go binds to this head)
stage: 2
verdict: FAIL (reviewer's word), on the TL's own wrong expectation; the branch's pieces all PASS
must_fix: []
ceo_only: []
---
# Mechanical delta check of the rename branch at 12ad74f5

Recorded by the TL from the reviewer's own result (a Sonnet reviewer, sameness not taste).

**The branch equals its pieces, and nothing else:**
- **Lane E** (030f942): CLAUDE.md only, byte-identical to `git diff 57f7def 33df433a -- CLAUDE.md`, the net of lane
  E's three commits.
- **The rename** (e43a130): main's `rename.py --in-force 2026-12-12` at 030f942 gives tree `c70469b4`, the same tree
  id as e43a130, renames included. No `.claude/` or `board/` path.
- **The README** (4aa0fbb, 12ad74f): `git diff e43a130 12ad74f` touches README.md only. It removes the temporary line
  and its blank line, and sets v2.2 to v2.3 at the badge and in "Project status", matching the converted standard.
- **Nothing else:** no merge commit, and no `board/` or `.claude/` path. The 29 changed paths are exactly the union of
  the pieces.
- **The name check, live:** 0 violations at 4aa0fbb and 12ad74f.
- **Suites:** the full suite at 4aa0fbb, with the script's rename-only `.claude` patch staged, gives `1960 passed,
  391 skipped, 0 failed`. At 12ad74f, `tools/rename` gives 332 passed (only README.md changed). The worker's run
  composed with 9436e34a gave `2351 passed, 3 skipped`.

**The "FAIL":** item 2 of the TL's brief asked the reviewer to confirm that the script's `.claude` patch equals
`git diff 0b3d6bd6 9436e34a -- .claude`. That expectation was wrong. 9436e34a is the rename plus lane D's governing
content plus `settings.json` (the arming), which was reviewed in N3+D (`...-governing-3-9436e34a.md`; its first commit
equals the script's rename). The reviewer found exactly that: 8 files differ by lane D's content and the arming.

**The TL's disposition:** the branch is final at 12ad74f for the CEO's go. The governance window applies 9436e34a, not
the script's patch, as the runbook pins (`-rehearsal-6` b21c66a). No change is needed. The miss in the brief is the
TL's.
