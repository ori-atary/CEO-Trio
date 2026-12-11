# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
Brief `ceo-trio-20261211-1` (grant $250, `board/decisions/2026-12-11-gitattributes-governing.md`; ~$191 spent; alarm
$230; a fifth FAIL on lane C holds it for the CEO). Plan: C fold, one fresh strict review, merge; then D; then E.
- Merged: A1 `1b0d3e0`, A2 `5f95295`, A3 `b6ead8d`, B `a16b644`, F `bd057c9`. The guards are accepted on the product
  side only after lane D arms them. A3 finding (a) is backlog item 15; (b) reviewer `no_merge` goes in D's patch.
- C (merge tool): FAIL at 2eccc819, 9ea6f31f, 839457b5, 8c33097f (checkout attributes). Round-5 fold by a new worker
  (started 09:47, `/cto/13` acked): `**/.gitattributes` a required governing pattern, `git check-attr --cached`
  refusal of `filter`/`working-tree-encoding` on instruction files, the two fail-closed nice-to-haves, the stale
  docs line. Then ONE fresh strict review.
- D: after C merges; a WORKER drafts the one patch (patterns per the rulings, now with `**/.gitattributes`, plus
  reviewer `no_merge`), a fresh reviewer checks it; on brief 1's grant. NOT applied until the "Locked out" section
  exists (`/cto/12`, A9, backlog item 18). The lock-out live test (brief 4's grant): run 1 (in the project folder)
  fired both hooks ($0.10); run 2 (one folder up) never ran: the worker's call waited on a permission prompt in this
  window from 07:58 to 09:47, unanswered; stopped. Held for the CTO. The merge tool's guard-starts check goes to
  brief 4, lane N2.
- E (CLAUDE.md): PASS at 33df433a, go bound; merges after D.
Brief `ceo-trio-20261211-2` (grant $200, ~$75 spent). Lane state: `board/briefs/ceo-trio-20261211-2/lanes.md`.
- I: merged `7e15adb`; I-tail merged `26a229c`. G: merged `5fb3000` on the CEO's go bound to f22998bb.
- P: phase 1 pushed at 0376e28 (simulated lifecycle tests and the carried minors). Its first live `claude -p` run
  waited on a permission prompt from 08:12 to 09:47, unanswered; stopped. Held at 0376e28 for the CTO. T, R, V: wait
  for brief 4's cut-over (the ATRIO rename). T's brief takes scopes `ceo-trio-20261211-2/3`, `2/4` and
  `ceo-trio-20261211-3/5`.
Brief `ceo-trio-20261211-4` (ATRIO rename, $120): plan its lanes only after brief 1's lane D is applied (the one
  exception: the lock-out live test); all land in one cut-over in the CEO's `/atrio` window.
Brief `ceo-trio-20261211-3` (the board contract, $80): S merged 9115af6, V2 merged 6763a3f. K folds into lane T.
  README v2.1 lines 12 and 777 go to lane R.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- `ceo-trio-20261211-1/tl/23` answered by `/cto/13`.

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.
- `ceo-trio-20261211-1/3`: answered by the Architect (`docs/consults/ceo-trio-20261211-1-3.md`).
- `ceo-trio-20261211-1/4` to `/9` (scopes: A4 to A6, lane E, E's vision line, A7, lane F): acked to the CTO.
- `/6` answered by the Architect (`docs/consults/ceo-trio-20261211-1-6.md`).
- `ceo-trio-20261211-1/10` (the CEO's rulings, hold lifted, respawn G and I reviewers): acked 07:35.
- `/cto/10` to `/cto/13` acked (`/cto/13`: `.gitattributes` governing, grant $250).

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.

## Honest misses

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

## Local procedures
- CEO away (from 2026-12-11, 5+ hours): keep building within the three grants; anything only the CEO gives (the
  `/atrio` window, SKILL.md and README gos, a brief-1 grant past $250, the WSL sign-in) queues: hold that lane at its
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
