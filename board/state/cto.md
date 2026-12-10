# CTO state

Written only by the CTO, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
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
- 2026-12-11: the CEO's go to add the pytest plugin-autoload rule to the installation profile. Done.
- 2026-12-11: a grant of $120 for `ceo-trio-20261211-1`: `board/decisions/2026-12-11-grant-ceo-trio-20261211-1.md`.

## Work in flight (agent task ids, brief ids)
- `ceo-trio-20261211-1` (backlog 1, 1b, 2 and 3, plus lane 0): sent to the TL as message
  `ceo-trio-20261211-1/1` on 2026-12-11, with the idle notice.
- Lane D needs the CEO to open a `/trio` window once the TL's patch is ready. Ask then, not before.
- Each CEO-gated merge needs a recorded go first. Lane 0's go is recorded. A lane that changes a `SKILL.md` (lane B
  may change the gauge's) needs a new go: ask the CEO when the TL reports it.
- Go records name branch and head (consult `/3` §7). The lane 0 go is bound; lane E's go gets its keys at review.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- The TL's lane 0 report: accepted. Architect A4 to A6: ruled as scope `/4`, acked. TL sequencing: lanes A1 and B
  first; A2 and C after A1 merges (`lanes.md`, 170b42b). `/5` acked. A1 FAIL at 7f8fd2e5: one security Must-fix (Windows path forms that write into the repo were
  classed as outside it). A second review round was approved by the CTO (about $4). B built at 44780a2b and in review.
- Spend read on 2026-12-11 at about 01:50: the TL window and its six sub-agents come to about $20 (call count times
  the profile's per-call price; approximate).
- The TL's acks of `ceo-trio-20261211-1/1` and `/2`. Lane plan: `board/briefs/ceo-trio-20261211-1/lanes.md`. Lane A
  on Opus, with the reason recorded; a revised per-lane estimate was asked for.
- The Architect's check-in with findings A1 to A3: ruled, backlog items 9, 3 and 4.

## Messages drafted, not sent

## Files outside the repo
- The pre-install skill copies sit in a dated backup folder in the installation folder.

## Honest misses
- 2026-12-11: I offered the CEO to commit their edit to the standard myself. The standard and the CTO's allowlist
  route CEO-gated edits through the TL on a branch. I told the CEO and routed it as lane 0.

## Lessons
- Before offering to do an act, check it against the role's allowlist (STANDARD §2 I1): an offer the CEO accepts is
  not a licence to step outside the role.

## Local procedures
- Reading a window's spend until item 7 exists: count the distinct assistant message ids in its session transcript
  and multiply by the installation profile's per-call price for its model. This is an approximation; say so.

## Checklist
- [x] Ack for `ceo-trio-20261211-1/1` received.
- [x] The TL's revised estimate (a4c5395): lane A starts on Sonnet; lanes total about $90. With the TL window,
  read at 24 Opus calls (about $5) so far, the projection is $110 to $115 of $120. The TL asks before any second
  review round. A raise is the CTO's, once, by at most $60 (STANDARD §10).
- [x] The pytest plugin-autoload rule added to the installation profile.
- [x] Lane 0 merged and accepted; stash dropped.
- [ ] Lane D patch ready; the CEO opens `/trio`.
- [ ] Product acceptance on the TL's report.
