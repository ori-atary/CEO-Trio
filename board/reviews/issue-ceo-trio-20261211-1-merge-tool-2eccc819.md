---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-merge-tool
head: 2eccc81990541eeb362051213c24708a10bb55dc
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane C at 2eccc819: FAIL (one security Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), judged strictly.

**What this change does:** `tools/merge.py`, `tools/test_merge.py`, `docs/merge-tool.md`: fetch and pin the head;
read classes and records from `origin/main` only; conditions 1, 2 and 4; refuse governing paths, record folders,
unusual modes, ignored names and names outside the plain set; merge in a scratch worktree; the full suite on the
merge result; push that exact commit; fast-forward the main checkout with `--ff-only --no-overwrite-ignore`.

**Stage 1: PASS.**

**Evidence (local bare remotes only):** suite `286 passed, 4 skipped`; all 30 real records parse; 17 crafted names
and modes refused; a base moved mid-suite caught (exit 3, origin unchanged); a branch failing only once merged with
the current base refused; a local ignored file kept (exit 4).

## Must fix
1. **Security:** a crafted merge commit (`git merge -s ours`) lets unreviewed code, or CEO-gated text the CEO never
   approved, merge with a PASS bound to an earlier head (`tools/merge.py:324-338`, `:516-528`). Reproduced for code
   (run e1) and for `skills/trio/STANDARD.md` with the go bound to the approved head (run e2): both exit 0. Cause:
   each commit is compared with its first parent only (also in consult `-3` §7). Fix: refuse any commit in
   `origin/main..<head>` with more than one parent; a test for each case.

## Should fix
1. `git worktree prune` on every exit can drop another worktree's admin entry (`:424`; run e5). Drop it.
2. The CEO's "not in use until lane D" is policy only: with today's config a docs-only branch adding
   `docs/.claude/settings.json` merged (run e4). Refuse unless `origin/main`'s config lists `**/.claude/**` governing
   and `**/CLAUDE.md` CEO-gated; a test.

## Nice to have
1. A failing scratch-folder removal after a successful push turns the result into exit 1 ("nothing pushed");
   catch `OSError` in `Scratch.close`.

**Not checked:** Linux; two copies of the tool at once; a slow or failing network remote; the waiver and `ceo_only`
paths by fresh runs (read and the worker's tests only).
