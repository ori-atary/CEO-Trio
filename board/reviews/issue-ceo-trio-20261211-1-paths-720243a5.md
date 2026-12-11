---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: 720243a5920c7730a7bfe5abe170e5a832e87905
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane A1 at 720243a5 (round 3, whole module): FAIL (one security Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier, reading the whole module as
the CTO required). Suite at the head, outside the repository: `128 passed`. The lane's third failed round.

**What this change does:** `tools/trio_paths.py` and its tests; this round moves the `.worktrees/<slug>/` strip from
`classify` into `to_repo_relative` (consult `-6`).

**Stage 1: PASS.**

**Earlier findings:** round 1 Must fix 1 and Should fix 1 to 3 resolved and still holding (real writes through
`\\?\`, Git Bash and 8.3 forms classed as they land); round 2 Must fix 1 and Should fix 1 resolved (each pinned:
reverting fails 1 to 9 tests); `.git/**` open for lane D.

## Must fix
1. **Security: Unicode case folding** (`tools/trio_paths.py:134`, rule at `:25`). `full_match(case_sensitive=False)`
   folds non-ASCII letters that NTFS and git keep distinct: `docſ/payload.py`, `NOTıCE`, `NOTİCE` all class `docs`;
   they are names in no list, so code. Reproduced in a scratch repository with the real config: a branch adding them
   reads as docs-only, so it would merge unreviewed (I5); and a role could write `docſ/new_tool.py` under a `docs/**`
   allowlist (I1). Needs a deliberate character choice. Fix proposed: fold ASCII only, match exactly, refuse
   non-ASCII patterns; tests.

## Should fix
1. `root` is never checked (`:110-111`): a Git Bash root, an empty root, or the worker's own worktree as root each
   make a governing write in the main checkout read as outside. Validate `root`; state it is the main checkout.
2. A stream suffix on a new file's last segment (`SKILL.md::$DATA`) drops its class; no forbidden write passes with
   today's config. Refuse a segment containing `:` on Windows.
3. The trailing-dot rule (`:120`) has no test that fails without it.

## Nice to have
- `load_config` raises `UnicodeDecodeError`, not `ConfigError`, on a UTF-16 file (still fails closed).
- `\\?\<root>\board.\x.py` is classed `board/x.py`; refusing a trailing dot or space would be cleaner.
- For lane C's docs: `--name-only` hides file modes (a symlink under `docs/` classes docs).

**Not checked:** Linux and macOS; the `file_path` form PreToolUse receives (A2); `subst` and mapped drives; hard
links; per-folder case sensitivity.
