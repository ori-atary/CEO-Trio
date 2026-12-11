---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rehearsal-5
head: 6539f991d3569ed6bb8bf1c5b789182bace3571a
class: standard (scoped Sonnet review: the runbook and the harness's checks, `/cto/32`)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of N5 (runbook and rehearsal harness) at 6539f991: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result. The order matches the CTO's (5c ATRIO_PY and reopen, 6 the TL's
merge, 7 the installer, 8 /atrio, 9 the patch is the arming, 12 holders closed then the rename); the hook uses
variables so step 12 does not break it; the final rehearsal log ends PASS.

## Must fix
None.

## Should fix
1. `docs/atrio-cutover-runbook.md:98-106`: the whole-cut-over undo has the CEO in "a plain terminal"; name the actor
   and a window one folder up. Say who pushes the revert of the CEO-gated rename merge (one road per path class).
2. `:62`, `:64`: steps 9 and 11 run headless `claude -p` without saying each is announced with its cap and approved
   by the CEO; step 11's config folder is unnamed (`:122-123` still says "must decide").
3. `:65`: step 12's window one folder up has no role and no `ATRIO_PY`; say what the CEO types and where `<PY>`
   comes from.
4. `:55` against `:59`: board pushes after the frozen head `F` mean step 6 cannot be a fast-forward.
5. Stale text: "draft 1", "nothing run for real", step 8 "decided by the rehearsal", "no role window from 4 to 12",
   the governance window "stays open to step 11".
6. `:62`: pin `9436e34a` and say how `<patch>` is produced and checked.
7. `board/state/architect.md` is in the branch's diff (board is main-only), and the runbook is a `docs/` file under
   the freeze: decide how it lands.
8. `tools/rehearsal.py:38`: `CHANGE_LINE` does not match the installer's `remake` line, so the dry-run checks rest on
   the regex alone (stage 2 is still covered by its link checks).
9. `:270-280`: with no `--boot-expect`, any non-empty boot passes.
10. `:559-575`: the undo check never compares the checkout's tree to the baseline after the revert.

## Nice to have
`arming-variable` cannot fail for a real reason; the seed holds `TRIO_PY`; step 7's `LOCAL.md` check is not
asserted; `untracked-after-rename` is a WARN; the per-project key rule is the harness's own.

**Not checked:** the harness run; the test bodies; the patch's byte identity; WSL; the CEO's window holders.
