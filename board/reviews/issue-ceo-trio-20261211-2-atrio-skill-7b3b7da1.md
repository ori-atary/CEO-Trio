---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-atrio-skill
head: 7b3b7da11ab77b4ad4af2f6c7b266234e933c8d9
stage: 2
verdict: FAIL
must_fix: [1, 2]
ceo_only: []
---
# Review of lane T at 7b3b7da1: FAIL

Recorded by the TL from the reviewer's own result. Class: high-assurance. Stage 1 passes: the change serves the
outcome, follows the consult's placement, the class is right, and only `skills/atrio/SKILL.md` is CEO-gated.

## Independent evidence (the reviewer's own, outside the repository)
1. **The merge tool's refactor changes no decision.** `tools/test_merge.py` at 8ef0d39 and at the head: the same
   234 pass, the same 3 fail at both (each needs a `.git` folder, absent from an archive export). A differential
   driver ran each commit's own `merge.py` on the same inputs and compared byte for byte: `guard_entries` on 34
   crafted settings files, and `check_guard_starts` under 4 configs × 8 scripted answer patterns, plus the real
   guard. No input differed.
2. **The check, under injected faults:** a broken guard, a guard that allows everything, a removed hook, a hook
   naming a missing script, bad JSON, no config, missing patterns, no reviewer entry, no interpreter variable: each
   gave a failing line and exit 1. No case wrote into the project. Four cases passed that should not (M2, S1).
3. **Text rule:** only printable ASCII, TAB, LF and § … ≠ → in the five files.

## Must fix
1. `skills/atrio/SKILL.md:99-113`, `:124-128`: a hook can still be written before the check has started its script,
   against `-2/cto/6`. Mode B step 2 has the window write STANDARD §12's files, which include `.claude/settings.json`
   with the sub-agent guard's hook, long before section 4's check; only role-skill hooks are excluded. In a project
   without the guard script that is the lock-out at setup. And section 4 runs the check only where both the guard and
   the check exist, while step 3 stops hooks only where the script is absent or fails, so a project with the guard
   but no check gets the hook unchecked. Fix: step 2 writes no hook in either settings file; section 4 step 3 writes
   no hook where the check did not run or its "guard script: starts" line is not ok; the hook names the script the
   check started.
2. `tools/atrio_check.py:231-241`: a role skill's hook naming a missing script passes as "present" (reproduced with
   `tools/gone.py` in the TL skill). Fix: every script a role-skill hook names must equal the probed guard script and
   exist, else a failing line; one test.

## Should fix
1. `tools/atrio_check.py:155-160`: the settings hook is accepted under `PostToolUse`, with a matcher that never fires,
   or beside a second hook naming a missing script (all reproduced). Fix: use `merge.guard_entries` and turn a
   refusal into a failing line; require `PreToolUse` with matcher `*`.
2. `tools/atrio_check.py:47-50`: the banned-word assertion runs on project names too, so a guard at
   `tools/secure.py` or a role `active-tl` crashes the check with a traceback (reproduced); `assert` also vanishes
   under `-O`. Fix: test the fixed text only, and keep project names out of the test.
3. `tools/atrio_check.py:198-200`, `:268-270`: the agent names `atrio-worker` and `atrio-reviewer` are hard-coded;
   another project's `<p>-worker` fails three lines (reproduced). Fix: find them by their config fields.
4. `skills/atrio/SKILL.md:24`: "the guards refuse a governing write by a role window and by every sub-agent" drops
   "where installed" and the file-tools/drift-guard distinction of STANDARD §2.
5. `skills/atrio/SKILL.md:4`: "the model cannot start it" rests on no test or live run yet (brief DoD 3). Fix: "it is
   set so the model does not start it", or hold the go until live checks 1 and 2 pass.
6. `skills/atrio/SKILL.md:132-133`: a refusal counts as "verified" whoever refused; count it only when the reason is
   the guard's own (it begins `atrio guard:`).

## Nice to have
1. `tools/atrio_check.py:164-165`: with no `tools/merge.py`, `import merge` fails with a traceback before the
   "absent" line can print; catch it.
2. `tools/atrio_check.py:251`: `git check-ignore` has no time limit.
3. `skills/atrio/SKILL.md:121-123`: after the reopen, re-entry lands in mode A's full audit; say "resume at section 4".

**Not checked:** any live run (the model-invocation flag on 2.1.346, the probe flow, a hook in a settings file the
session created); `/compaction-roleopt`'s own writes; the 3 `test_merge.py` tests that need a `.git` folder.
