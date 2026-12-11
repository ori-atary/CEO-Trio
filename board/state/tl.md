# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
- A1 (paths): FAIL three times (7f8fd2e5 security, 7ad0a7d4 data-loss, 720243a5 security: Unicode folding).
  Stopped; options with the CTO (`lanes.md`, "A1 after its third failed round"). Worktree
  `.worktrees/ceo-trio-20261211-1-paths`; its worker keeps context and gets A2 after A1 merges.
- B (seats): merged at `a16b644`, accepted by the CTO.
- E (CLAUDE.md): PASS at 33df433a; go bound (39cfa72); merges after lane D.
- F (summary cap, scope `/9`): PASS-WITH-MINORS at 9d8d4fad; ON HOLD by the CTO (the CEO froze the standard;
  the CTO confirms whether F lands). After any merge: tell the Architect to close gap 3 in `docs/standard-vs-readme.md`.
- C waits for A1; D waits for A1, A2 and B.
- A second brief (public adoption readiness) is coming from the CTO.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- A1 options after round 3 to the CTO.

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.
- `ceo-trio-20261211-1/3`: answered by the Architect (`docs/consults/ceo-trio-20261211-1-3.md`).
- `ceo-trio-20261211-1/4` to `/9` (scopes: A4 to A6, lane E, E's vision line, A7, lane F): acked to the CTO.
- `/6` answered by the Architect (`docs/consults/ceo-trio-20261211-1-6.md`).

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
