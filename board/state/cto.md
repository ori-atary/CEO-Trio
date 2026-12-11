# CTO state

Written only by the CTO, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path, and never another project's internals.

Last event covered: 2026-12-11, about 07:30 local, the CEO's return. Nothing landed after 97ac10d. The three role
windows were compacted while idle and waited for a prompt (backlog item 16); the lane G and I reviewers hung
without a verdict (item 17). Spend has not moved since the hold.

## Decisions and where each is recorded (all in `board/decisions/`, 2026-12-11)
- v2.1 published and installed (`...-publish-and-install-v2.1.md`); the CEO's additions merged (lane 0).
- A $120 grant for brief 1, raised by the CTO to $180, the one CTO raise this milestone; the next raise is the CEO's.
- `CLAUDE.md`: the test pointer and the vision line (`...-claude-md-test-command.md`), go bound to 33df433a. It
  merges after lane D.
- The roadmap, with the README as the vision (`...-roadmap-and-vision.md`). M1 is home; M2 and M3 are the flagship
  projects, after brief 2's `/trio` fixes.
- Vision gaps 1 to 3 (`...-vision-gaps-1-to-3.md`). Lane F is merged at bd057c9. Gaps 1 and 2 are the CEO's own README
  wording. Gap 4 waits for item 7.
- The public adoption milestone (`...-milestone-public-adoption.md`). The CEO's brief is verbatim in
  `board/briefs/ceo-trio-20261211-2/ceo-brief.md`. $200, Windows plus Linux in WSL
  (`...-grant-and-platforms-...`). A fresh WSL distro `ceo-trio-test` (`...-wsl-test-environment.md`); its Claude
  sign-in, if lane V needs one, is the CEO's.
- The guard review bar (`...-guard-review-bar.md`): guards are judged against mistakes; the merge tool stays strict.
- The board contract (`...-board-contract.md`): §13, seven rules, merged at 9115af6 with the go bound to 9162432c.
  $80.
- The board kit's shape (`...-board-kit-shape.md`): `BOARD.md` is the CEO's front door. Every task carries id, size,
  class, and $, token and time estimates, with measured values at close. Time is estimated for forecasts and
  retrospectives, which the CEO will frame from a future project's needs (backlog item 14). Everything approved
  holds for the standard.
- v2.2 (`...-standard-v2.2.md`): merged at 6763a3f and accepted; the go is bound to 00fbbd3c. README's badge goes to
  lane R; `docs/adopting.md` to the Architect.
- The pytest plugin-autoload rule is in the installation profile.

## Work in flight (brief ids)
- **`ceo-trio-20261211-1` (guards, seats, merge tool, arming; $180).**
  - Lanes 0, B and F are merged and accepted; E is PASS and waits for D.
  - A1 is merged at 1b0d3e0 (round 7, PASS-WITH-MINORS, 230 passed) and accepted. The CEO ruled nested `.claude/`
    governing and nested `CLAUDE.md` CEO-gated (`...-nested-governing-files.md`), applied in lane D. No merge-tool use
    until then.
  - A2 (the guards) is merged at 5f95295 (round 2, 499 passed). Not armed until D; product acceptance after D's live
    tests. A3 (about $8) folds two Should-fixes, including a bare `git push` from main, which must be fixed.
  - A3 failed round 2 at 67cac7f1 (`$(git branch --show-current)`). Approved: an allowlisted push form for workers
    and unknown types, then one scoped review, about $6. A further failure holds for the CEO. The alarm has passed
    (about $162-165). Earlier: A3 failed round 1 at 978d6991 (`git push 2>&1` passed). Brief 1 projects to about $157.
    $160 is an alarm, so keep building; at a projected pass of $180, hold brief 1 and wait for the CEO.
  - C failed round 1 at 2eccc819 (a crafted `-s ours` merge commit). Round 2 is approved: refuse merge commits on
    the branch, and refuse to run until lane D's nested patterns are on main. Brief 1 projects to about $145. C carries the mode, ignored-name and fast-forward checks
    (`docs/consults/ceo-trio-20261211-1-20.md`).
  - D: one `/trio` patch for the CEO's window. It also holds brief 2's lane T `.claude/` changes and brief 3's
    allowlist change.
- **`ceo-trio-20261211-2` (public adoption; $200).**
  - Lanes G and I are in review (I in round 2).
  - T (with brief 3's K and T'), P, R (with R') and V are to come.
  - The `SKILL.md` gos for G and T go to the CEO as one ask.
  - The README text needs the CEO's approval before merge.
- **`ceo-trio-20261211-3` (board contract; $80).** S is merged. V2 is building. K, T', D and R' fold into the lanes
  above.
- **Spend** read about 05:00: about $118 across all three briefs (the TL window plus 28 sub-agents; approximate).
  The TL's split, apportioned and approximate: brief 1 about $79, projected $135 of $180, with the alarm at the
  first second-round FAIL on A2 or C; brief 2 about $32, projected $170 of $200; brief 3 about $8, projected $40 of
  $80.
- **Taffine:** its CTO's note was read where it lives. Adopted: estimates as ranges with $ derived, light estimates
  for S, close-time measures (brief 3 `/5`), and eight `/trio` adoption rules (brief 2 `/3`). Taffine was thanked;
  nothing is asked of it until M1.

- **The CEO is away** from about 05:15 on 2026-12-11 for 5+ hours. The TL and Architect were told: build within
  the grants; CEO-only items queue, holding that lane at its pushed head. On return, give one summary: what
  landed, what is queued for the CEO (with recommendations), and spend against each grant.

- **The CEO is back** (about 07:30). Ruled: the instruction files as recommended (`...-instruction-files.md`);
  brief 1's grant raised to $210 (`...-grant-raise-ceo-trio-20261211-1.md`), alarm $195. Next CEO asks: the `/trio`
  window when lane D's patch has passed review; the `SKILL.md` gos (G, T) as one ask; the README text.

- **ATRIO rename, brief `ceo-trio-20261211-4`, $120** (TL plan $34 P50 / $67 P90). The order was reversed by the
  CEO: rename before arming (`...-rename-before-arming.md`). The GitHub repository is already `atrio`. Casing
  (`...-atrio-casing.md`): ATRIO for the brand and titles, atrio for identifiers, `ATRIO_` for environment variables
  (the CTO's reading). The README draft is approved (`...-readme-atrio.md`); check its six points at the cut-over.
  The standard is v2.3, "renamed; no rule changed", with the CEO's go on its head at the cut-over. N1 and N1-tail are
  merged and accepted. N2a is in review. N2b (the merge tool's guard-starts check, the invisible-text rule
  `...-invisible-text.md`, board/** main-only) follows lane C. N3 plus D is one governing patch, with named checks:
  settings.local.json refused, and the live-test allow rule can't start an unguarded session. N5's rehearsal includes
  a lock-out drill; its runbook is `docs/atrio-cutover-runbook.md`. The cut-over is a `/trio` governance window,
  opened before the merge, which runs the patch, the installer and the arming.
- **Brief 1:** lane C passed round 5 at 154e611c and is merging. $250 grant (`...-gitattributes-governing.md`),
  about $205 spent. The "Locked out" section is written and tested (runs 1 to 4, $0.48 on brief 4).
- **Brief 2:** G and I merged; P is running (rebase onto N1); T, R and V come after the cut-over. About $62 plus P.
- **Next CEO asks:** the `/trio` window at the cut-over (the go on the STANDARD/SKILL/CLAUDE.md heads, lane E
  re-bound, three role commands typed). Tell the Taffine and Mayassist CTOs about the rename then.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- All of `ceo-trio-20261211-1` /1 to /9, `-2/1`, `-2/2` and `-3/1` to `/4` are acked; `-2/3` and `-3/5` acked. `-1/10` (the CEO's rulings, G and I re-reviews) acked 07:33; the TL re-booted and stopped the
  hung reviewers.

## Messages drafted, not sent

## Files outside the repo
- One private CEO item (received 2026-12-11) is queued to start after the ATRIO cut-over. Its record is in the
  installation folder's private area, and it never enters this repository.
- The board contract's source study is a desk file of the CEO's other project. Read it there and never copy it in.
- Pre-install skill copies are in a dated backup in the installation folder.

## Honest misses
- I offered to commit the CEO's standard edit myself; routed it through the TL instead.
- A roadmap decision first quoted two private project names (ba91bb0); redacted at 677ac60, with history not
  rewritten. The CEO was told, and the recommendation is to leave it.
- A go binding was written into the body only, because an edit script matched nothing and had no check; the TL
  caught it.

## Lessons
- Before offering an act, check it against the role's allowlist.
- Quote the CEO's words in public records only after removing other projects' names.
- Every scripted edit asserts that its pattern matched once.

## Local procedures
- Spend until item 7 exists: count the distinct assistant message ids per transcript (the TL window plus its
  sub-agents' folder) times the profile's per-call price. Approximate; say so.
- Message ids: the CTO uses `/1` to `/19` under a brief, and the TL `/20` up, until §13's `<brief-id>/<role>/<n>`
  is used from the next brief on.
- In the shared main checkout: commit only own paths, then `git pull --rebase` and push. A failed `--ff-only` pull
  means another role has uncommitted files; never reset.
- A go record carries `branch:` and `head:` in its front matter.

## Checklist
- [ ] Ask the CEO for the `/trio` window when lane D's patch is ready (one window for all three briefs).
- [ ] One ask for the `SKILL.md` gos (G, T); the README text for the CEO's approval.
- [ ] Brief 2 ends with the acceptance report in the CEO's format and a publication recommendation.
- [ ] M1 acceptance is the CEO's: a clean `/trio` audit here and the live guard tests passing.
- [ ] After M1 and brief 2: `/trio` on the flagships, one at a time.
