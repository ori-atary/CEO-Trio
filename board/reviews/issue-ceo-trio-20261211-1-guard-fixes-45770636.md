---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-guard-fixes
head: 457706363e25169ca2eca0a077422db3849e6697
class: standard
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane A3 at 45770636 (round 3, scoped to the push rule): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), under the CEO's guard bar.

**What this change does:** the branch-reading code is gone; a worker or an unnamed agent type may push only as
`git push [-u|--set-upstream] origin <branch>`, a plain name that is not `main` in any case, not `HEAD`, not `refs/`,
no `..`; every other push is refused with that form as the reason.

**Evidence:** suite `754 passed`; 139 crafted commands as a worker, `general-purpose` and a made-up type, in Bash and
PowerShell, identical across types; the worker's flow passes; implicit, substitution, refspec, force, mirror, repo,
URL, env-prefixed, subshell, `bash -c`, `cmd /c "..."` and PowerShell forms refused; the merge rule from round 1
holds; odd branch names tested against a local bare remote with real git.

## Must fix
None.

## Named limits (crafted or non-default git settings)
1. `git push origin heads/main` updates `main` (only a `refs/` start is checked).
2. Git settings can redirect the allowed form to `main`: an inline `git -c remote.origin.push=...`, or
   `push.default=upstream`/`tracking` with a branch tracking `origin/main`. The trio's flow is safe (worktrees from
   local `main`, no upstream; git's default `push.default`).
3. Pushes run through another program are not recognised (`timeout`, `nice`, `xargs`, `env -i`, unquoted `cmd /c`,
   `eval`, `pwsh -c`, `iex`, `Start-Process`); this predates the round.

## Should fix
1. `docs/trio-guard.md` does not name limits 1 to 3 and says only `-C` may precede `push`, though any git option is
   accepted: name them (a docs-only tail on this branch). Cheap code that closes classes, refusing a `heads/` branch
   and allowing only `-C` before `push`, is filed as a TL finding in `lanes.md` for the CTO.

## Nice to have
- PowerShell `git push -u origin issue/x *>&1` is refused (safe side).
- Outside this lane: the reviewer's config entry has no `no_merge`, so a reviewer could run `python tools/merge.py`
  (lane D's config).

**Not checked:** a live worker run; Linux, macOS; a GitHub remote.
