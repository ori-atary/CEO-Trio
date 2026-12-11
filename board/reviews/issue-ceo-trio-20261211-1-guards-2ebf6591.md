---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-guards
head: 2ebf659104b473a42c7689fb3dfed2e4e24adbee
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1, 2]
ceo_only: [1]
---
# Review of lane A2 at 2ebf6591: FAIL (two Must-fixes, one security)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), under the CEO's guard bar.

**What this change does:** `tools/trio_guard.py` with two hook entries: `role <skill>` (allowlists matched with exact
case, never governing or CEO-gated; read-only agent types for the CTO and the Architect; the I8 seat check on writes,
agent starts, messages and merge or push commands) and `subagent` (worker and reviewer file rules keyed on
`agent_type`, plus a command drift guard). Fails closed. `trio_paths.py` gains `check_patterns`, `fold`,
`match_any`; A1's wording folds are in; `docs/trio-guard.md` labels each rule.

**Stage 1: PASS.**

**Evidence:** suite on an export `403 passed, 1 skipped`; 80 crafted hook inputs run as the hook would in a fixture
repo with a worktree and seat files (path forms, allowlists, worktree paths, a replaced holder on Write, push, Agent
and SendMessage); the CEO's patterns `**/.claude/**` and `**/CLAUDE.md` parse and class correctly; 200,000 random
commands through the scanner without a crash.

## Must fix
1. **Security (I6):** an `agent_type` the config does not name passes every rule (`trio_guard.py:330-331`), so a
   `general-purpose` agent the TL starts (a plausible mistake) may write `.claude/trio.json` or `board/reviews/**`;
   the role guard does not run in sub-agents. Fix: refuse a governing-class write for any `agent_type`; a test.
2. `docs/trio-guard.md:35` calls I8 "enforced ... for commands that merge or push"; commands are a drift guard
   (row 40). Drop the clause.

## Should fix
1. On the `subagent` entry, a main-window call (no `agent_type`) is refused when `CLAUDE_PROJECT_DIR` is not a main
   checkout (`:378-384`), against the docstring (`:12`). Return early when there is no `agent_type`.
2. A reviewer may still `git checkout`, `reset`, `switch`, `restore`, `stash` and `clean` (`:48`), which could change
   the live checkout. Add them.
3. `docs/trio-guard.md:69-70`: "Eight runs" against an 11-row table; no cost per run (DoD 3).

## Nice to have
- Shell keywords (`then`, `do`, `else`, `{`, `!`) hide commands; treat them like the existing wrappers.
- `:276` tells a CEO-gated refusal it changes only in a `/trio` window; it changes on a branch with the CEO's go.
- Refusing a role's write to any code-class path would close the `docs/.gitignore` limit.
- `sys.dont_write_bytecode = True` (or `-B`), so the guard writes no `__pycache__` in an adopter's checkout.
- Line lengths over 120 in `docs/path-classes.md`, `docs/trio-guard.md` and three test lines.
- Move the `.claude/worktrees/` refusal to "Named limits".

## Named limits (crafted inputs)
- An escaped quote in a commit message hides a later line from the scanner; backticks hide a command.

**Not checked:** the 11 live runs (no live run granted; taken from the worker's record); Linux and macOS; a seat read
racing the gauge's real replace.
