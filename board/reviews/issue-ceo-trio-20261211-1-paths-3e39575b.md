---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: 3e39575be61149f680b686860f088d08419d68a9
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane A1 at 3e39575b (round 4, under the CEO's guard bar): FAIL (one security Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), briefed on
`board/decisions/2026-12-11-guard-review-bar.md`. Suite at the head, outside the repository: `162 passed`.

**What this change does:** closes the name set (printable ASCII, none of `: < > " | ? *`, no trailing dot or space):
`to_repo_relative` refuses outside names, `classify` returns `code`; ASCII-only folding; non-ASCII patterns refused;
`root` validated; undecodable config raises `ConfigError`.

**Stage 1: PASS** (option 1 of `lanes.md`, as the CTO approved).

**Evidence:** no tracked name at the head, none in the repository's history, and none of 24,517 names in a large
repository on this machine falls outside the set, so it refuses no plausible honest name. Removing the closed-set
check fails 9 tests. Every earlier Must-fix (rounds 1 to 3) is resolved and still holds.

## Must fix
1. **Security (I5): a crafted git name merges unreviewed** (`tools/trio_paths.py:161`, since 7f8fd2e5). `classify`
   turns `\` into `/` and drops `.` and empty segments before the closed-set check, but in a git name `\` is not a
   separator. Reproduced with `git mktree`: a root entry `docs\payload.py` (accepted by `git fsck --strict`) classes
   `docs`, so the branch reads docs-only; `docs/./payload.py` does too. Under the CEO's ruling a crafted name must
   never merge unreviewed through the merge tool. Fix: split raw names on `/` only; a `\`, empty or `.` segment is
   outside the set. Tests for both names.

## Should fix
1. **Named limit, new this round:** an outside-set name under a governing or CEO-gated folder (for example
   `.claude/agents/réviewer.md`) is classed `code`, so it would merge after a review alone, with no CEO's go (I6).
   Fix, same edit as Must fix 1: for an outside-set name return the more protective of `code` and the class of its
   normalised form.

## Nice to have
1. `root` accepts a subfolder or a parent of the main checkout; require `.git` to be a directory.
2. The stray-colon check and `_real`'s not-absolute check have no test that fails without them (each is redundant
   with the closed set); pin one or say so.
3. Named limit: ASCII folding classes `DOCS/payload.py` as docs on a case-sensitive (Linux) checkout. By design.

**Accepted limit:** an honest non-ASCII name is refused by the guard (costs one rename; the approved approach).

**Not checked:** Linux and macOS; whether GitHub refuses the `.`-segment tree; the `file_path` form PreToolUse
receives (A2); no live run.
