# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
- `ceo-trio-20261211-1` lane 0: merged at `7ef331b` (PASS at `861ccd61`), accepted by the CTO.
- A1 (paths): FAIL twice (7f8fd2e5 security, 7ad0a7d4 data-loss); stopped under the §6 loop rule. Waiting for the
  Architect (`/6`, placement of the worktree stripping) and the CTO (option 1: fold plus a third review).
  Worktree `.worktrees/ceo-trio-20261211-1-paths`; its worker keeps context and gets A2 after A1 merges.
- B (seats): merged at `a16b644` (PASS-WITH-MINORS at 44780a2b; minors in the backlog). Installed gauge checked by hand.
- E (CLAUDE.md tests line, scope `/5`): build near lane D; the CTO binds the go to the reviewed head; merge after D.
- C waits for A1's merge.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- `ceo-trio-20261211-1/6` to the Architect (A1 placement); A1 options to the CTO.

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.
- `ceo-trio-20261211-1/3`: answered by the Architect (`docs/consults/ceo-trio-20261211-1-3.md`).
- `ceo-trio-20261211-1/4` (scope: A4 to A6), `/5` (scope: lane E): acked to the CTO.

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.

## Honest misses

## Lessons
- The main checkout is shared with the CTO and the Architect: a `git pull` can race their commits. Check
  `git status` before acting on a pull error, and never `reset --hard` there.
- `git commit -- <path>` does not take a new file: `git add -- <path>` first, and chain the merge only after the
  record's push succeeds.
- Running a script under `MSYS_NO_PATHCONV=1` needs a drive-form script path.

## Local procedures
- On this machine the suite needs a global pytest plugin's autoload disabled; the env var goes into every
  sub-agent brief (asked the CTO to add it to the installation profile).
- No seat file exists until lane B lands; say so in each check-in.
- Ask the CTO before starting any second review round on any lane (the grant has little slack).

## Checklist
- [x] Lane 0 reviewed, merged, accepted; the CTO dropped the stash.
- [x] Architect's consult answered; A1 and B spawned.
- [ ] A1 merged; send A2 to lane A's worker; spawn C.
- [x] After B merged: ran the installed gauge hook by hand in the fixture (claim gen 2 to 3, exit 0).
- [ ] DoD 6 to the Architect: hook input has `session_id` and the typed `/<role>` (2.1.345, lane B live test);
      Git Bash rewrites a typed `/x` into a path unless `MSYS_NO_PATHCONV=1`; the Write tool converts `/d/...`.
- [ ] Lane D patch after A and B merge.
