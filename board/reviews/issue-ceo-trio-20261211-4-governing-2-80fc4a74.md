---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-governing-2
head: 80fc4a74f6031450e1938731e4f18254a7a43b92
also_read: issue/ceo-trio-20261211-4-governing-tests b04e0c8f154c934c493fb39fb79495b7fce0d658
class: governing
stage: 2
verdict: FAIL
must_fix: [1, 2]
ceo_only: [S2]
---
# Review of lane N3+D at 80fc4a74 (with tests at b04e0c8f): FAIL (stale generated commit; the runbook arms before the interpreter variable exists)

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly). The governing branch touches
`.claude/**` only. Composed tree (main a604e10 + the tests branch + the rename output + this patch): `1806 passed,
1 failed, 3 skipped`; the failure is the name check (Must fix 1).

**Named checks:**
- **(a) PASS.** The patch's own hook commands, run through bash on a fixture of the patched tree: 135 cases, 0
  failures. Write, Edit, redirect, `tee`, `cp` and `mv` into `settings.local.json` at three depths are refused for
  the 3 roles and 4 sub-agent types; honest calls pass; it fails closed when `ATRIO_PY` is unset or the script is
  missing. 18 more mistaken forms refused. The tests branch gives 382 passed live.
- **(b)** No allow rule exists in the repository. The machine side is a private CEO-only point, sent to the CTO.
- **(c) PASS.** All six test-command lines under `.claude/**` read `skills tools`.
- **(d) PASS.** `.gitignore` ignores `.claude/atrio/seats/`, and the gauge writes the seat folder's own ignore file.
- **Config:** the seven required patterns, `.git/**`, `.worktrees/**`, `main_only`, reviewer `no_merge`, brief 3's
  allowlist and the boot text are present. The diff holds no private data.

## Must fix
1. Commit 1 was generated before the article rule; regenerating on current main writes "an `/atrio`" and replaying
   the hand commits conflicts on `.claude/atrio/PROFILE.md:35`. Four sites read "a `/atrio`" and fail the name check,
   which would make every later merge refused. Fix: rebuild on current main and write "an" by hand where needed.
2. The runbook (step 9, `docs/atrio-cutover-runbook.md` on rehearsal-2) applies the patch, which arms the guards at
   once, before the interpreter variable exists. Proved: with it unset the hook exits 2 on a main-window Read, so the
   governance window locks itself. Fix in the runbook: set `ATRIO_PY` in untracked settings and check it from Bash
   before applying; say the patch commit is the arming; fix the undo; name `-governing-2`.

## Should fix
1. The hook matcher syntax (`"*"` in `settings.json:5`; the alternation in the three role skills) has no citation in
   `docs/harness-facts.md` and no test. Fix: a cited row; record at the first boots that the refusal names the path.
2. ceo_only: a machine-settings point about check (b), sent to the CTO privately.

## Nice to have
- `atrio-cto/SKILL.md:59`, `atrio-tl/SKILL.md:69`, `atrio-reviewer.md:33` still describe governing as `.claude/**`
  only.
- `PROFILE.md:36` says the merge tool refuses `board/**`: true only once N2b merges; the freeze waits for N2b.
- A test that runs each hook command through bash with `ATRIO_PY` set and unset.
- The boot self-test counts a "no seat file" refusal as a pass; it should check the reason names the path.
- The CTO and TL both hold `board/briefs/**` (unchanged).
- Once armed, reviewers are refused `git checkout`, `commit` and `merge` everywhere: reviewer briefs use
  `git archive` or a detached worktree.
- `atrio-tl/SKILL.md:46`: a stray line break.
- The dropped live-test allow rule should be recorded in the lane file, citing `/cto/12`.

**Not checked:** live runs (the harness's reading of the matcher, of `onFailure` in skill frontmatter, of mid-session
`env` edits); N6-tail and N2b in the composed tree; Linux.
