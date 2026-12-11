---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: 19be3582b8e174755eefd780e8be83e273828443
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane A1 at 19be3582 (round 5, scoped to classify): FAIL (one security Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), judged strictly for the
merge tool and by the CEO's bar for the guard. Suite at the head, outside the repository: `180 passed`.

**What this change does:** `classify` splits raw git names on `/` only; a backslash, empty or `.` segment puts a
name outside the set, and such a name gets the more protective of `code` and its cleaned-up form's class, never docs.
`root` must hold a `.git` folder.

**Evidence:** 25 crafted trees (`git mktree`) through `git diff --no-renames -z --name-only` into `classify`: none
docs except honest names and the named `DOCS/x.py` limit. Checkouts and clones with Git for Windows 2.51.1 on a
drive with short names on.

**Round 4:** Must fix 1 resolved and pinned; Should fix 1 resolved and pinned; both nice-to-haves resolved; the
CTO's pins present.

## Must fix
1. **Security (the CEO's go skipped):** `classify("CLAUDE~1/agents/x.md")` returns `code` (`:181-185`). On a drive
   with short names on, a fresh `git clone` of a tree adding only that name writes `.claude/agents/x.md` with exit 0;
   `CLAUDE~1/settings.json` overwrites `.claude/settings.json` with a "paths have collided" warning only. So a
   governing change would merge after a code review alone. The guard path is not affected (`to_repo_relative`
   expands the short name).

## Should fix
1. The docstring (`:34`) claims a crafted name is never less protected than what it imitates; false for trailing
   dot or space names and, until Must fix 1, short names.

## Named limits
- Trailing dot or space (`LICENSE.`, `skills/trio/STANDARD.md.`) classes `code`. Git for Windows refuses these
  names by default (`core.protectNTFS`); on Linux they are separate files; `code` still forces a review.
- `DOCS/x.py` classes docs (by design, round 4).

**Not checked:** Linux and macOS checkouts; whether GitHub accepts these trees; file modes; no live run.
