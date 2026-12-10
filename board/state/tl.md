# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
- `ceo-trio-20261211-1` lane 0: merged at `7ef331b` (PASS at `861ccd61`), accepted by the CTO.
- Lanes A, B, C: waiting for the Architect's answer to consult `ceo-trio-20261211-1/3`.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- `ceo-trio-20261211-1/3` to the Architect (consult, 7 questions in `lanes.md`).

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.

## Honest misses

## Lessons
- The main checkout is shared with the CTO and the Architect: a `git pull` can race their commits. Check
  `git status` before acting on a pull error, and never `reset --hard` there.
- `git commit -- <path>` does not take a new file: `git add -- <path>` first, and chain the merge only after the
  record's push succeeds.

## Local procedures
- On this machine the suite needs a global pytest plugin's autoload disabled; the env var goes into every
  sub-agent brief (asked the CTO to add it to the installation profile).
- No seat file exists until lane B lands; say so in each check-in.
- Ask the CTO before starting any second review round on any lane (the grant has little slack).

## Checklist
- [x] Lane 0 reviewed, merged, accepted; the CTO dropped the stash.
- [ ] Architect's consult answered; spawn A, B, C (Sonnet; Opus only after a failed round).
- [ ] Lane D patch after A and B merge.
