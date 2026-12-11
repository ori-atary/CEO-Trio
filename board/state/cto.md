# CTO state

Written only by the CTO, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- 2026-12-11: the board contract (brief `ceo-trio-20261211-3`, $80): the standard unfrozen for one section, before
  public release. The seven rules were approved word for word (`board/decisions/2026-12-11-board-contract.md`). The
  source study stays outside the repo. Lane S is released; bind its go at review.
- 2026-12-11: A1 round 7 was approved by the CEO; the Architect's three name rules are folded first
  (`docs/consults/ceo-trio-20261211-1-20.md`), and the rest go to lane C.
- 2026-12-11: milestone public adoption readiness; the standard is frozen
  (`board/decisions/2026-12-11-milestone-public-adoption.md`). Brief `ceo-trio-20261211-2`, $200, Windows plus
  Linux in WSL (`...-grant-and-platforms-ceo-trio-20261211-2.md`). The CEO approves the final README text.
- 2026-12-11: the guard review bar (`board/decisions/2026-12-11-guard-review-bar.md`). Lane F still lands, with its
  go bound to 9d8d4fad.
- 2026-12-11: the CEO approved v2 of the standard; two outside reviews' corrections are folded in (the commit "Add
  the CEO trio standard v2").
- 2026-12-11: publish and install v2.1: `board/decisions/2026-12-11-publish-and-install-v2.1.md`. Done: `main`
  pushed on top of the CEO's README revisions, with the CEO's README kept whole; `install.ps1` run, and the old
  skill copies are backed up in the installation folder.
- 2026-12-11: the CEO's two additions to the standard, with three copy fixes:
  `board/decisions/2026-12-11-standard-additions.md`. Landed as lane 0 of `ceo-trio-20261211-1`: merged at
  7ef331b, PASS at 861ccd61; the CTO accepted it on 2026-12-11 after reading the merged text.
- 2026-12-11: `CLAUDE.md` points at the project profile for the test command:
  `board/decisions/2026-12-11-claude-md-test-command.md`; lane E. Bind the go to the reviewed head before the merge.
- 2026-12-11: the roadmap (M1 home, M2 and M3 the two adopting projects) and the README as the vision:
  `board/decisions/2026-12-11-roadmap-and-vision.md`. The vision line for `CLAUDE.md` was approved verbatim; it is lane E. Its go is
  bound to 33df433a (PASS), and it merges after D.
- 2026-12-11: the vision gaps 1 to 3 (direction stays with the CEO; the CEO accepts milestones; big decisions get
  room): `board/decisions/2026-12-11-vision-gaps-1-to-3.md`. Gap 3 is lane F. Gaps 1 and 2 are the CEO's own README
  edits, with the CTO's suggested wording. Gap 4 waits for item 7.
- 2026-12-11: the CEO's go to add the pytest plugin-autoload rule to the installation profile. Done.
- 2026-12-11: a grant of $120 for `ceo-trio-20261211-1`: `board/decisions/2026-12-11-grant-ceo-trio-20261211-1.md`.

## Work in flight (agent task ids, brief ids)
- Brief 1 grant raised by the CTO to $180 (once per milestone; the next raise is the CEO's). Spend about $60 at A1's 4th
  FAIL. A1 failed its 5th review (a short-name alias). Round 6 is approved: a name outside the plain set classes
  governing. If it fails, the lane stops and the design goes to the CEO with the Architect's view. Projection $145 to
  $150 of $180.
- `ceo-trio-20261211-1` (backlog 1, 1b, 2 and 3, plus lane 0): sent to the TL as message
  `ceo-trio-20261211-1/1` on 2026-12-11, with the idle notice.
- Lane D needs the CEO to open a `/trio` window once the TL's patch is ready. Ask then, not before.
- Each CEO-gated merge needs a recorded go first. Lane 0's go is recorded. A lane that changes a `SKILL.md` (lane B
  may change the gauge's) needs a new go: ask the CEO when the TL reports it.
- Go records name branch and head (consult `/3` §7). The lane 0 go is bound; lane E's go gets its keys at review.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- `ceo-trio-20261211-1/9` (scope: lane F, the one standard line of gap 3) to the TL.

## Message ids handled since the last hand-over
- `ceo-trio-20261211-2/2` acked (install.py confirmed). Lanes G and I started. A1's 5th review is at 19be3582.
  The `SKILL.md` gos for lanes G and T go to the CEO as one ask, unless G must merge first.
- `ceo-trio-20261211-2/1` acked. Lane F merged at bd057c9 and accepted. A1's 4th review runs on the CEO's bar.
- `/7` and `/8` acked. Architect: item 10 (c97a7b2) and item 9 (f856417) accepted; A7 ruled (`/8`).
- The TL's lane 0 report: accepted. Architect A4 to A6: ruled as scope `/4`, acked. TL sequencing: lanes A1 and B
  first; A2 and C after A1 merges (`lanes.md`, 170b42b). `/5` acked. A1 FAIL at 7f8fd2e5: one security Must-fix (Windows path forms that write into the repo were
  classed as outside it). A second review round was approved by the CTO (about $4). B merged at a16b644 and accepted (no CEO-gated path). A1
  FAIL again at 7ad0a7d4 (a data-loss Must-fix); option 1 approved: fold, then a third review of the whole module.
  A FAIL stops the lane and comes to the CTO.
- Spend read on 2026-12-11 at about 01:50: the TL window and its six sub-agents come to about $20 (call count times
  the profile's per-call price; approximate).
- The TL's acks of `ceo-trio-20261211-1/1` and `/2`. Lane plan: `board/briefs/ceo-trio-20261211-1/lanes.md`. Lane A
  on Opus, with the reason recorded; a revised per-lane estimate was asked for.
- The Architect's check-in with findings A1 to A3: ruled, backlog items 9, 3 and 4.

## Messages drafted, not sent

## Files outside the repo
- The pre-install skill copies sit in a dated backup folder in the installation folder.

## Honest misses
- 2026-12-11: the roadmap decision first quoted the CEO naming two private projects (ba91bb0), in a public
  repository. Redacted at 677ac60; the names remain in that one commit's history. History was not rewritten.
- 2026-12-11: I offered the CEO to commit their edit to the standard myself. The standard and the CTO's allowlist
  route CEO-gated edits through the TL on a branch. I told the CEO and routed it as lane 0.

## Lessons
- Before offering to do an act, check it against the role's allowlist (STANDARD §2 I1): an offer the CEO accepts is
  not a licence to step outside the role.

## Local procedures
- Message ids under a brief: the CTO uses `<brief>/1` to `/19`, and the TL `/20` up (agreed with the TL on
  2026-12-11, after the two collided on `ceo-trio-20261211-2/2`).
- Reading a window's spend until item 7 exists: count the distinct assistant message ids in its session transcript
  and multiply by the installation profile's per-call price for its model. This is an approximation; say so.

## Checklist
- [ ] Brief 2: the CEO-gated diffs (`skills/*/SKILL.md`, the README text) are collected into as few asks as possible.
- [ ] Brief 2 ends with the acceptance report in the CEO's format (CEO brief §11) and a publication recommendation.
- [ ] Git history: one commit names two private projects. Recommended to the CEO: leave it, with no rewrite.
- [x] Ack for `ceo-trio-20261211-1/1` received.
- [x] The TL's revised estimate (a4c5395): lane A starts on Sonnet; lanes total about $90. With the TL window,
  read at 24 Opus calls (about $5) so far, the projection is $110 to $115 of $120. The TL asks before any second
  review round. A raise is the CTO's, once, by at most $60 (STANDARD §10).
- [x] The pytest plugin-autoload rule added to the installation profile.
- [x] Lane 0 merged and accepted; stash dropped.
- [ ] Lane D patch ready; the CEO opens `/trio`.
- [ ] Product acceptance on the TL's report.
