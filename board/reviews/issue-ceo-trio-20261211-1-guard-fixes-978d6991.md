---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-guard-fixes
head: 978d6991802fe9574f84acd60641455d1a3f0752
class: standard
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of lane A3 at 978d6991: FAIL (one Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), under the CEO's guard bar
and the CTO's ruling that a bare `git push` from a checkout on `main` must be refused.

**What this change does:** `merge.py` counts as a merge only where it runs; a push with no named target is judged by
the checked-out branch (`git symbolic-ref`, 5-second timeout, in the hook's `cwd` or a `git -C` folder), refused when
unreadable; `docs/trio-guard.md` swaps the two old limits for the new ones.

**Stage 1: PASS.**

**Evidence:** suite on an export `568 passed, 1 skipped`; main's A2 tests against the new guard: only expected
changes; 606 crafted hook inputs (worker, `general-purpose`, a made-up type; Bash and PowerShell): merge tool 93 of
99 as required (the 6 under the named heredoc limit), push 477 of 507; a hanging `git` gives up at 5.0 s and refuses.

## Must fix
1. A redirect hides an implicit push (`tools/trio_guard.py:166-199`, `:253-263`, `:278`): `git push 2>&1`, `git
   push 2>&1 | tail -3`, `git push origin HEAD 2>&1`, `git push > out.txt` are allowed from `main`, because the
   scanner keeps `2`, `>&`, `1` as push arguments. A plausible habit, so under the CTO's ruling a Must-fix. Fix: drop
   redirect operators, their target and a leading digit token in `_simple_commands`; the six forms in the tests.

## Should fix
1. `git -C /c/.../.worktrees/x push` (a Git Bash path) is refused as "never pushes to main" (`:386-393`, `:241`):
   convert `/x/...` as `trio_paths._absolute` does; an unreadable branch gets its own reason telling the worker to
   name its branch.
2. `git push origin issue/x HEAD` from `main` is allowed (`:278`): read the branch when any refspec is `HEAD` or `@`.

## Nice to have
- Name as limits: `git push origin :` and `push.default=matching`; `cmd /c python tools/merge.py`, `"$PY" -m merge`,
  `--git-dir`/`--work-tree`; the over-refusal of `$EDITOR tools/merge.py`; the heredoc exception in the merge line.
- `_command_flags` docstring (`:285`) is stale; `978d699`'s message claims a newline change it does not make.

## Named limits (true as documented)
Another folder by other means (`cd ... && git push`); unknown runners; `claude --agent`.

**Not checked:** which `cwd` a real worker's hook input carries (no live run); Linux, macOS, `claude --agent`.
