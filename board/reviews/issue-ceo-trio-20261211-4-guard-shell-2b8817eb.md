---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-guard-shell
head: 2b8817eb7c1b72bcd79344c6eb694f400a3f2da5
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N6 at 2b8817eb: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, against the CEO's guard bar). Every guard test
passes; the export's only failures are `git ls-files` needing a checkout. The reviewer drove `role_decide` and
`subagent_decide` with four callers, about 55 commands, Bash and PowerShell, and broken configs; it also ran the
script as a hook. **The named check holds:** a redirect, `tee`, `cp` or `mv` to `.claude/settings.local.json` is
refused for every caller, at any depth, inside or outside the repository. A broken or missing config fails closed.

## Must fix
None.

## Should fix
1. `trio_guard.py:152-164`: here-document bodies are read as commands. A `cat > notes.md <<'EOF'` whose body quotes
   `echo '{}' > .claude/settings.local.json`, or a Markdown quote line `> CLAUDE.md is ...`, is refused. Fix: skip
   from `<<[-]?['"]?WORD` to the line that is only `WORD`.
2. `trio_guard.py:328-344`, `:362`: `rm -rf .worktrees/w1` and `Remove-Item -Recurse .worktrees\w1` are refused as
   "a governing path", with a wrong reason. Fix: let `.worktrees/<slug>` through, or give a reason naming
   `git worktree remove`.
3. `trio_guard.py:362`: `rm -rf skills/trio` and `mv skills/trio ...` pass, although the folder holds CEO-gated
   files. Fix: refuse `rm`, `mv`, `Remove-Item`, `Move-Item` when the target is a leading part of a protected pattern.
4. `trio_guard.py:336-339`: a `cd` inside the command is ignored (`cd .claude && echo x > trio.json` passes;
   `cd <scratch> && echo x > CLAUDE.md` is refused). Fix: resolve against the hook's `cwd` and every literal `cd`
   target in the line, or name the limit.
5. `docs/trio-guard.md:118-130`, `trio_guard.py:232`: `Tee-Object -FilePath` is not read; .NET file calls and the git
   forms (`git checkout <ref> -- <path>`, `git restore`, `git rm`, `git mv`) are not named as limits.
6. `docs/trio-guard.md:171` still says a shell command is not covered.
7. `trio_guard.py:560`: the reviewer can still write a governing file from the shell (`echo x > .claude/trio.json`),
   which follows the lane's scope rule but leaves I6 open for its shell writes. A scope point for the CTO.

## Nice to have
1. `rm -rf .` passes (the repository root counts as outside, `trio_guard.py:344`).
2. `trio_guard.py:350-353`: outside the repository, a `settings.local.json` shell write is refused with a "/trio
   window" reason, while the Write tool may write the same file. Word the reason, or say the rule covers the shell.
3. No test reads the live config any more, so one that does not parse would only show when the guard runs. A CTO
   point; lane N2b's guard-starts check on the merge result covers the merge road.

**Not checked:** live runs (whether the hook's `cwd` follows a `cd`, and its value for a sub-agent); Linux, macOS.

**The TL's disposition:** fold before the merge. Should-fixes 1 and 2 would refuse honest daily work once armed.
Then one fresh review.
