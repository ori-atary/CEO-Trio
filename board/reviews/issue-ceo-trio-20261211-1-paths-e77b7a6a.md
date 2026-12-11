---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: e77b7a6ae709d828b4e2ba6123883adb9515e9a1
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane A1 at e77b7a6a (round 6, scoped to classify): FAIL (one security Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), strict for the merge tool.
Suite at the head, exported: `179 passed, 1 skipped` (the tracked-names test skips outside a checkout; it passed in
a scratch clone).

**What this change does:** any raw git name outside the plain set (closed set, plus no `~` and no backslash) classes
`governing`, which the merge tool always refuses; `docs/path-classes.md` names the cost.

**Evidence:** 44 crafted names via `git mktree` and `git diff --no-renames -z --name-only`: every outside-set name
governing (short names, trailing dot or space, backslashes, streams, look-alike and control characters);
`docs\..\.claude\x` raises. **Honest-name cost (the CTO's condition): zero** outside the set across this
repository's history (68 names) and six large repositories on this machine (161,526 names; counts only).

**Round 5:** Must fix 1 resolved and pinned; Should fix 1 resolved; the trailing dot or space limit closed.

## Must fix
1. **Security:** `classify(".worktrees/x/.claude/settings.json")` returns `code` (`tools/trio_paths.py:179-186`),
   as do `.WORKTREES/x/...`, `.worktrees/x/CLAUDE.md` and `.worktrees/x/skills/trio/STANDARD.md`. In a scratch
   repository with `.worktrees/` ignored and a live worktree `x`, merging a commit adding only that name into the main
   checkout overwrote the worktree's `.claude/settings.json` with exit 0 (both `--no-ff` and `--ff-only`): git treats
   ignored files as safe to overwrite. So a governing change to a worker's hooks would merge after a code review
   alone. Origin: consult `-6`'s premise that a tree holds no worktrees, which is false on the main checkout. Fix
   proposed: a first segment that case-folds to `.worktrees` is outside the plain set (governing); no honest name of
   the 161,526 counted starts with it.

## Nice to have
- `docs/path-classes.md:6-7` leaves out empty and `.` segments from the plain-set definition.
- The tracked-names test skips in an export and fails if run nested in another repository.

## Named limits
- An honest name outside the plain set cannot merge through the merge tool, and the guard refuses a role's write to
  it (the CTO-approved design; stated in the docstring and the doc).
- `DOCS/x.py` classes docs (by design). `classify(".")` is governing (fails closed, harmless).

**Not checked:** Linux and macOS checkouts; GitHub's acceptance of crafted trees; file modes; the callers (not
built); no live run.
