---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-governing-3
head: 0b2cd9f8050edd2c5728fd3b344a7b06754d9c35
tests_branch: issue/ceo-trio-20261211-4-governing-tests-2
tests_head: f9776bf5701ab9f601b07b546ffda32fa2593c3d
class: governing
stage: 2
round: 2 (after `...-governing-2-80fc4a74.md`)
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of N3+D at 0b2cd9f8 / f9776bf5: FAIL (the agent texts still tell workers to start claude)

Recorded by the TL from the reviewer's own result (a fresh reviewer, strict). The earlier FAIL's must-fixes are
closed: the patch equals a fresh rename run, and the runbook's arming order is right.

**All ten named checks pass:**
- **(a)** `settings.local.json` writes are refused at three depths for every caller and form (201 probes).
- **(b)** There is no allow rule.
- **(c)** `skills tools` is the test command everywhere.
- **(d)** The seat folder stays ignored.
- **(e)** With `ATRIO_PY` unset each hook exits 2, and the set/unset test catches a removed `|| exit 2`.
- **(f)** No "a /atrio" remains.
- **(g)** `allowed_text` and `main_only` are in the shape the merge tool reads.
- **(h)** Every hook command is readable as `tools/atrio_guard.py`.
- **(i)** All 12 files are inside the allowlist.
- **(j)** The old-name files are removed.

**Composed tree** (main 29c546d + the tests branch + rename + patch): `1766 passed, 0 skipped` with the name check live;
`tools/test_merge.py` 170 passed, 1 failed (outside this head, below).

## Must fix
1. **ceo_only.** `.claude/agents/atrio-worker.md:30-32` and `atrio-reviewer.md:28-29` still tell workers and
   reviewers to run a headless `claude -p`, against the CEO's ruling (`2026-12-11-guard-claude-starts.md`). Fix: "Never
   start `claude` in any form; live tests are the TL's". Align `.claude/atrio/PROFILE.md:10-12` and
   `atrio-tl/SKILL.md:63-65` to the TL's capped form.

## Should fix
1. **The order (outside this head):** the tests branch must merge to main before the freeze, so the rename converts
   it. Composed in the other order, the name check fails and 387 governing tests skip silently.

## Nice to have
1. `atrio-worker.md:23` calls governing "`.claude/**`" alone.
2. `PROFILE.md:4` and `:35-36` are stale about N2b.
3. Commit a1e8ce2's message says it is regenerated at the cut-over; it is identical today.
4. Matcher `*` costs about 0.35 s per call.
5. A fresh clone is blocked until `ATRIO_PY` is set; only `docs/atrio-guard.md` says so.
6. Runbook lines 18-20 still list the dropped allow rule.

## Outside this head, for the TL
Main's rename rewrites `tools/test_merge.py:1116` (`tools/trio_guard.py` to `atrio_guard.py`) inside
`test_the_probe_runs_the_script_the_settings_name_not_the_constant`, so the renamed tree fails that test, and the
runbook's step 4 check would fail. It needs a keep entry or a rewritten test.

**Not checked:** anything live (the frontmatter matcher, `onFailure`, mid-session env, nested skill loading); Linux;
the real config folder.
