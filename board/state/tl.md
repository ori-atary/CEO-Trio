# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
Brief `ceo-trio-20261211-1` (grant $250; ~$206 spent; alarm $230). Lane file: `board/briefs/ceo-trio-20261211-1/lanes.md`.
- Merged: A1 `1b0d3e0`, A2 `5f95295`, A3 `b6ead8d`, B `a16b644`, F `bd057c9`, **C `009c578`** (accepted by the CTO).
  The guards are accepted on the product side only once armed.
- **Interim road:** the merge tool refuses to run until the config on main carries the seven required patterns
  (the N3+D patch). Until then, merges follow the interim road, with every path checked by hand.
- D's content goes into brief 4's N3+D governing patch (D's share stays on brief 1's grant). E (`CLAUDE.md`, PASS at
  33df433a): converted by the rename script; its go is re-bound at the cut-over.
Brief `ceo-trio-20261211-2` (grant $200, ~$80 spent). Lane file: `board/briefs/ceo-trio-20261211-2/lanes.md`.
- I `7e15adb`, I-tail `26a229c`, G `5fb3000` merged. P: phase 1 at 0376e28. Its live runs go on, each approved by
  the CEO in this window (`2026-12-11-live-test-approvals.md`). It rebases onto N1 before it merges. T, R, V wait
  for the cut-over.
Brief `ceo-trio-20261211-4` (the ATRIO rename, $120, alarm $90; ~$30 spent). Lane file:
  `board/briefs/ceo-trio-20261211-4/lanes.md`, which holds every ruling `/cto/3` to `/cto/14`.
- Merged: N1 `1258d00` and N1-tail `5a0c1c3` (both accepted). The lock-out test (runs 1 to 4, $0.48) is accepted.
  "Locked out" is written (fcef4aa).
- N2a: round 1 FAIL at 878e4b4f; folded; round-2 review at ded847fe (`issue/...-rename-script-2`, a linear branch)
  running. Trial-3 at 8d615af.
- N2b: worker started on `issue/ceo-trio-20261211-4-merge-checks` from 009c578. Scope: the guard-starts check,
  invisible text, `board/**` main-only, and lane C's Nice-to-haves.
- N5: phase 1 at 191ba3f, with the runbook at `docs/atrio-cutover-runbook.md`. Phase 2 (the rehearsal and the
  lock-out drill) waits for N2a's reviewed head, on my word.
- N3+D: drafted after N2a's map is reviewed. Its named checks are in the lane file.
- N4: the Architect (the migration page, active docs, the README draft).
Brief `ceo-trio-20261211-3` (the board contract, $80): S 9115af6, V2 6763a3f merged. K folds into lane T.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.
- `ceo-trio-20261211-1/3`: answered by the Architect (`docs/consults/ceo-trio-20261211-1-3.md`).
- `ceo-trio-20261211-1/4` to `/9` (scopes: A4 to A6, lane E, E's vision line, A7, lane F): acked to the CTO.
- `/6` answered by the Architect (`docs/consults/ceo-trio-20261211-1-6.md`).
- `ceo-trio-20261211-1/10` (the CEO's rulings, hold lifted, respawn G and I reviewers): acked 07:35.
- Brief 1: `/cto/10` to `/cto/13` acked. Brief 4: `/cto/3` to `/cto/14` acked; answers to `/tl/7` to `/tl/12` received.

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.

## Honest misses
- 2026-12-11: a stray `python -` with a heredoc in one of my commands fell into an interactive loop and wrote about
  64 MB of output before I stopped it. It touched no repository file. Never pass `-` to the interpreter in a command
  line built by hand.

## Lessons
- The main checkout is shared with the CTO and the Architect: a `git pull` can race their commits. Check
  `git status` before acting on a pull error, and never `reset --hard` there.
- Reviewers share the scratchpad: give each a unique folder name in its brief (a lane C reviewer's folder was
  deleted by a parallel agent).
- A sub-agent can hang mid-command with no sign: every brief puts `timeout` on each test or script command and
  stdin from `/dev/null`; after a re-boot, check each running agent's output file age before trusting "running".
- `git commit -- <path>` does not take a new file: `git add -- <path>` first, and chain the merge only after the
  record's push succeeds.
- A sub-agent "running" with no transcript entry for long may be waiting on a permission prompt, not hung: read
  the transcript's last entry (a tool call with no result) before stopping it.
- Running a script under `MSYS_NO_PATHCONV=1` needs a drive-form script path.
- A long scratch-merge suite can lose the race to other roles' pushes: put the test and the push in one command,
  re-merging and retrying only when nothing but `board/` and `docs/` moved meanwhile.
- The merge tool refuses merge commits inside a branch: workers commit plain commits only, and a branch that took
  main in by merge is re-cut as a linear branch before its review.

## Local procedures
- CEO present again (2026-12-11, approving live-run prompts in this window): keep building within the three grants; anything only the CEO gives (the
  `/trio` window, SKILL.md and README gos, a brief-1 grant past $250, the WSL sign-in) queues: hold that lane at its
  last pushed head and start other work. Never exceed a grant; at a cap, stop and report.
- STANDARD §13 (merged 9115af6, v2.2 at 6763a3f) governs the board from now: the TL writes each lane's state in the
  brief's lane file (`board/briefs/<id>/lanes.md`); the TL's findings go in that file with a pointer to the CTO, not
  into `board/BACKLOG.md`; new message ids are `<brief-id>/tl/<n>` (the earlier `/20`-up split stands for ids
  already sent).
- Brief 1's grant is $250 (the CEO's raise). $230 is an alarm: report to the CTO and keep going. $250 is the cap:
  at a projected pass of $250, hold every brief 1 lane at its pushed head and report (only the CEO can raise).
- Review bars: the CEO's guard bar (`board/decisions/2026-12-11-guard-review-bar.md`) relaxes A2 only. Lane C's
  reviewer judges strictly that no crafted name merges unreviewed.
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
