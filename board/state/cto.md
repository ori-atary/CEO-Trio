# CTO state

Written only by the CTO, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path, and never another project's internals.

Last event covered: 2026-12-12, about 02:55 local. EVERYTHING IS READY FOR THE CUT-OVER, and nothing is running.
Frozen main is 57f7def. Go 1 binds to the rename branch at 12ad74f (delta check PASS,
`board/reviews/issue-ceo-trio-20261211-4-rename-12ad74f5.md`). Go 2 binds to `-governing-3` at 9436e34a (PASS).
The runbook is `-rehearsal-6` at b21c66a, and the final rehearsal passed. The review pack is current. Morning order:
1. the live sitting: DONE 03:30, all four as expected ($1.00; P3 showed a mid-session env edit reaches hooks one call late);
2. both gos: DONE 03:08, `2026-12-12-go-atrio-rename.md` (12ad74f) and `2026-12-12-go-atrio-governing.md` (9436e34a);
3. the cut-over by the runbook, with stage 2 the same session.

## Decisions and where each is recorded (all in `board/decisions/`, 2026-12-11)
- Earlier ones stand: v2.1 publish, roadmap and vision, vision gaps, public adoption, the guard review bar, the board
  contract and kit, v2.2, nested governing files.
- Instruction files (`...-instruction-files.md`); the merge tool's import check over-approximates
  (`...-lane-c-import-check.md`); `.gitattributes` is governing (`...-gitattributes-governing.md`).
- Hidden text (`...-invisible-text.md`): now an allowlist (printable ASCII, TAB, LF, CR before LF, § … ≠ →) in gated,
  governing and instruction files. It lives in `allowed_text` in the governing config and is read from the base.
  Two CTO forward lines (Cc, then the allowlist), both reported to the CEO.
- Live tests (`...-live-test-approvals.md`): the CEO approves each one. The allow rule was dropped (it can't see the
  working folder). The guard decides who may start Claude (`...-guard-claude-starts.md`): workers and reviewers
  never; the TL only in the capped fixture form; lowercase `claude` raw-text match. The TL's live session is not
  sandboxed; it is contained by announce-and-approve (a named limit).
- ATRIO: the rebrand (`...-atrio-rebrand.md`), rename before arming (`...-rename-before-arming.md`), casing
  (`...-atrio-casing.md`; environment variables take the `ATRIO_` prefix, the CTO's reading), README approved and
  live before the cut-over (`...-readme-atrio.md`, its forward line), the GitHub repo already renamed `atrio`, and
  the local folder moved tonight-of-cut-over (stage 2, brief 4).
- Grants: brief 1 is $250; brief 4 went $120, $220, $350, $400, $460, and the CTO may now raise it as needed
  (`...-cto-raises-brief-4.md`, with its own guards: tell the CEO past $550 or at a third non-converging FAIL).

## Work in flight (brief ids)
- **`ceo-trio-20261211-4` (ATRIO rename; about $390 measured at 22:08; grant $460, raise authority held).** Lane plan
  and held heads: `board/briefs/ceo-trio-20261211-4/lanes.md`.
  - Merged and accepted: N1, N1-tail (installer), N2a, N2a-tail, N2a-anchors, -rename-absent (rename tooling), N2b
    (merge-tool checks), the README (live at 3dbda7f, v2.2 badge, "mid-rename" line).
  - N3+D, the governing patch: `issue/ceo-trio-20261211-4-governing-3` at 9436e34a (`.claude/**` only), PASS and
    accepted for the governance window. Its tests branch (f9776bf) was merging at 22:34.
  - In review at 22:25: N6-fix round 3 (1af90b9; claude-start rule, lowercase raw match) and N2b-tail round 2
    (94ad60c; allowlist, 4-tool and in-repo probes).
  - Then: the N6-fix merge, then the **live sitting with the CEO** (TL's capped runs, ≤ $1.10; the TL messages when
    the prompts are up), the N2b-tail merge, the final rehearsal with main's real install.py (stage 2 included), N5's
    Sonnet review, then the freeze: the rename branch built from the script's output, lane E 33df433a and CLAUDE.md's
    `skills tools` line, its suite, and the mechanical delta check.
  - **Before the cut-over:** build the CEO's review pack, a private status-style page. Governing: the diff of
    governing-3 against main, each rule in plain words. CEO-gated: the rename branch's diffs of STANDARD.md (v2.3,
    names only), the SKILL.md files and CLAUDE.md, with mechanical renames as counts and every meaningful line in full.
    The go binds to the heads the CEO read.
  - **Cut-over (morning):** `docs/atrio-cutover-runbook.md`. The `/trio` governance window opens before the merge,
    applies the patch, runs the installer, sets the remote and arms. Each role converts its own board files at its
    hand-over. Stage 2 is the folder: close every role window, VS Code, terminals and Explorer windows, run it from one
    folder up, copy the per-project memory, one trust click. Then the CEO opens `/atrio-cto`, `/atrio-architect` and
    `/atrio-tl`. After it, tell the Taffine and Mayassist CTOs about the rename.
- **`ceo-trio-20261211-1` ($250, about $206):** all merged but D's content, which is inside N3+D. Lane E's go is
  re-bound at the cut-over.
- **`ceo-trio-20261211-2` ($200):** G, I and I-tail merged. P is parked at 0376e28, its live calls batched into the
  live sitting. T, R and V come after the cut-over.
- **Status page for the CEO:** https://claude.ai/artifact/Dk3FGkdxECWzAWR3qLGw4S. Refresh it at big moments. Review pack (built 02:15 from 4aa0fbb and 9436e34a): https://claude.ai/artifact/V9HditXqmfneL7sr2g1KuQ. Rename branch `issue/ceo-trio-20261211-4-rename` at 12ad74f (final; Go 1 binds here); main frozen at 57f7def.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- None open. Last sent: `-4/cto/38` (the split), acked.

## Message ids handled since the last hand-over
- Brief 4: `-4/cto/1` to `/38` sent and acked; the TL's `-4/tl/7` to `/38` handled. Brief 1: `-1/cto/10` to `/14`
  and `-1/tl/22` to `/28` handled.

## Messages drafted, not sent

## Files outside the repo
- One private CEO item (received 2026-12-11) is queued to start after the ATRIO cut-over. Its record is in the
  installation folder's private area, and it never enters this repository.
- Measuring script: `measure-spend.py` in the installation folder's private area (run it with <PY> -I, passing the TL session's transcript folder). It counts distinct assistant
  message ids per transcript since 05:45 UTC times the per-call price and apportions the TL window by sub-agent
  share. Brief by description: lane C → 1; G, I, P → 2; else → 4.
- The board contract's source study is a desk file of the CEO's other project. Read it there and never copy it in.

## Honest misses
- A go binding was written into the body only (an edit script matched nothing); the TL caught it.
- I set the review bar for the one-time rename script to security level: about $63 of reviews for little value.
  Corrected: review depth matches risk.
- I accepted the TL's self-reported spend; it ran about 40% low. Now I measure before every review or fold.

## Lessons
- Before offering an act, check it against the role's allowlist.
- Every scripted edit asserts that its pattern matched once.
- Close the class, not the form: allowlists and raw matches over growing deny-lists (push forms, imports, hidden
  text, claude starts, markers).
- Raise the budget question before the cap, not at it.

## Local procedures
- Spend: run the measuring script before any review or fold the TL asks to start; approximate, so say so.
- Message ids: brief 4 uses `<brief-id>/cto/<n>`; the next is `-4/cto/39`.
- Shared checkout: commit only own paths, then `git pull --rebase --autostash` and push; verify with `git fetch`.
- A go record carries `branch:` and `head:` in its front matter.

## Checklist
- [ ] Live sitting tonight: tell the CEO the moment the TL says the prompts are up.
- [ ] The review pack before the cut-over; the CEO's gos bound to the heads read.
- [ ] The cut-over in the morning, then a brief 4 retro (backlog item 23) with the measured numbers.
- [ ] Brief 2's remaining lanes after the cut-over; its acceptance report and publication recommendation.
- [ ] M1: a clean `/atrio` audit here; then the flagships, one at a time.
- [ ] The private item's discovery after the cut-over.
