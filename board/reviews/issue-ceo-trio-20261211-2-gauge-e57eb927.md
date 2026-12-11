---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-gauge
head: e57eb927ae69746f7a8d77202d7fc2b9b29f73bf
class: standard
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: [4]
---
# Review of lane G at e57eb927: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result. This is a fresh reviewer; the first one hung mid-command and was
stopped (backlog item 17). No live run, so the cost was $0. The suite at the head, run on an export: `65 passed, 10
skipped`. The 10 skipped are the differential file, which needs git history; run against the repository read-only,
it gave `10 passed`.

**Evidence:**
- **Differential, main against the head:** the outputs are unchanged except for the two intended changes: a fault
  report when there is no profile and no `usable_tokens`, and the profile's window as the denominator.
- **The SKILL.md hook command, run in bash:** it exits 1 with a message when the interpreter or the script is missing,
  and 0 when healthy.
- **Injected faults:** each is reported once, then kept quiet, and stays silent in `pre-compact`. `status` reports
  UNHEALTHY.

**Stage 1: PASS.** The class is right. The change matches consult §2 and §3 and scope `/2`: the 55/60/65 % lines are
unchanged, and there is no logging framework and no `.claude/**` path.

## Should fix
1. **An unusable state folder is never reported in the window.** At `roleopt_gauge.py:379`, `state_path` runs
   `makedirs` outside the inner `try`, so the fallback at line 398 never runs.
   - Repro: point `ROLEOPT_STATE_DIR` below a file, then send a role prompt at 600k tokens. It exits 0 and prints
     nothing.
   - The test at `test_roleopt_health.py:246-250` does not check the text.
2. **`status` blames installation when the gauge is failing.** At `roleopt_gauge.py:436-437` and `:541-544`, `seen`
   is lost when the parse raises, so `status` says "hooks are not installed" although `last_fault` holds the real
   cause.
3. **Cross-lane:** lane I's `LOCAL.example.md` carries `context_window: 1000000`. Once G merges, that value would
   set the denominator before lane P's live run, which scope `/2` forbids. Order the lanes, or keep the number out
   until P.

## Nice to have
4. **CEO-only.** `SKILL.md:42`: `p=<PY>` is unquoted, so an interpreter path with a space breaks the hook. This was
   already true on main.
5. At `roleopt_gauge.py:387`, a lock that was not taken is still written through after the wait.
6. At `test_roleopt_differential.py:22`, the test silently skips without git history.
7. The `||`-exit test runs a simplified command through cmd.exe; the reviewer's bash run covers that gap.
8. Two items:
   - `docs/gauge-failures.md`: cite the docs for the harness's "hook failed" notice.
   - `state_path`: it ignores `CLAUDE_CONFIG_DIR`, so lane V's isolated run would write gauge state into the real
     folder.

**Merge:** this needs the CEO's go on `skills/compaction-roleopt/SKILL.md` (commit 3b23635), bound to the head that
merges.

**Not checked:** the live hook-failed notice; `CLAUDE_CODE_SESSION_ID` in a real role shell; Linux; lock contention.
