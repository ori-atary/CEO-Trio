---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-guard-fixes
head: 67cac7f14eb928957bc570aff42e013fe393d86a
class: standard
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of lane A3 at 67cac7f1 (round 2): FAIL (one Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier). The lane's second failed
round (STANDARD §6, "No endless loops").

**What this change does:** the scanner drops redirects; the branch is read when any refspec is `HEAD` or `@`; a Git
Bash `-C` folder is converted by a new public `trio_paths.from_git_bash`; an unreadable branch has its own reason.

**Evidence:** suite on an export `601 passed, 1 skipped`; each new rule fails tests when removed; the CTO's pinned
forms are in the tests; `trio_paths` unchanged on 20 of A1's inputs; 50 crafted hook inputs on Bash and PowerShell.

**Round 1:** Must fix 1 resolved and pinned; Should fix 1 and 2 resolved; limits named; docstring fixed.

## Must fix
1. A command substitution hides an implicit push (`tools/trio_guard.py:275-290`): from `main`, `git push -u origin
   $(git branch --show-current)`, `git push origin "$(git rev-parse --abbrev-ref HEAD)"` and the backtick form are
   allowed, and each pushes `main`. A common form, so plausible. Present since 978d6991.

## Should fix
1. PowerShell `git push origin *>&1` from `main` is allowed (`:186-188`).

## Nice to have
- "cannot read the branch in None" when the hook has no cwd; one test's second assertion is too weak.

## Named limits
As documented, plus `python < tools/merge.py` (crafted).

**Not checked:** a real worker's hook `cwd` (no live run); Linux, macOS, `claude --agent`.
