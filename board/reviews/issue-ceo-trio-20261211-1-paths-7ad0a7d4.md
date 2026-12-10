---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: 7ad0a7d4e05a35dfc39b207875bfd88b0343ffae
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane A1 at 7ad0a7d4 (round 2): FAIL (one data-loss Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier). Suite at the head, exported
outside the repository: `115 passed`. This is the lane's second failed round (STANDARD §6, "No endless loops").

**What changed since 7f8fd2e5:** `\\?\`, `//?/` and Git Bash `/x/...` rewritten to a drive path; UNC and device
forms, relative paths, `~` and non-strings refused; impossible config patterns rejected; config read as `utf-8-sig`;
the docstring tells the merge tool to list with `--no-renames -z`.

**Stage 1: PASS.**

**Previous findings:** Must fix 1 resolved (each form confirmed by real writes, and each pinned by tests: the
reviewer put the old code back piece by piece and the tests failed; admin share and `\\?\UNC\` are pinned jointly).
Should fix 1 to 3 resolved. BOM and non-string nice-to-haves resolved. `.git/**` open (lane D's config).

The new refusals of `/tmp/x`, `/x` and `D:rel` are accepted: such a path lands on an unknown drive, and the merge tool
never calls `to_repo_relative`.

## Must fix
1. **Data loss, and a merge that skips review** (`tools/trio_paths.py:120-121`, present since `7f8fd2e5`).
   `classify` strips `.worktrees/<slug>/` from every name, git names included, so `.worktrees/x/docs/payload.py`,
   `.worktrees/x/board/reviews/fake.md` and `.worktrees/x/README.md` come back `docs`; by STANDARD §6 they are code.
   A branch of such paths looks docs-only and needs no review. Reproduced: a force-added `.worktrees/x/docs/a.md` on a
   branch, fast-forwarded in the main checkout, overwrote a worker's uncommitted file with exit 0. Needs intent
   (`.worktrees/` is ignored). Fix proposed: when a prefix was stripped, return the more protective of the class
   found and `code`; tests for the three names.

## Should fix
1. The UNC refusal after `realpath` (`tools/trio_paths.py:105-106`) has no test of its own; it is the only defence
   against a symlink to an admin share. One test stubbing `os.path.realpath`.

## Nice to have
- The docstring says `**` spans zero segments; `classify('.claude')` is `code`. Fix the sentence or pin it.
- `classify` could raise on a `..` segment (`docs\..\.claude\settings.json` gives `docs`).

**Not checked:** Linux and macOS; the `file_path` form the PreToolUse hook receives (lane A2's live test); a real
symlink to an admin share; whether Git for Windows refuses a backslash name at checkout.
