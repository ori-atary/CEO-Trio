# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
Brief `ceo-trio-20261211-1` (grant $250; ~$206): only D's content (inside brief 4's N3+D) and lane E (re-bound at the
cut-over) remain. C merged 009c578, accepted. Interim road until N3+D puts the seven patterns on main.
Brief `ceo-trio-20261211-2`: lane P PARKED at 0376e28 (worker ad1d22e3b75795bf6; two uncommitted edits in its
worktree); it resumes with its live calls batched with N6's live check, and rebases onto N1 before review.
Brief `ceo-trio-20261211-4` (ATRIO rename; grant $220, alarm $200, `2026-12-11-grant-raise-ceo-trio-20261211-4.md`; the CTO measured $138 at the raise, so ask the CTO to measure before each review or fold. NO `claude -p` by anyone until the CEO rules on a private settings point (`/cto/21`)
the CTO/CEO). Lane file `board/briefs/ceo-trio-20261211-4/lanes.md` holds every ruling (`/cto/3` to `/cto/20`).
- Merged: N1 1258d00, N1-tail 5a0c1c3, N2a b3ae5bc, N2a-tail a604e10, N6 a11ea75, N6-tail 0b3d6bd.
- N2a-anchors: 19599c4 (worker a6318d8a28b677712), awaiting ONE review shared with N6-fix.
- N6-fix: worker af7a3256880fe53a1 on `issue/...-guard-fix` (Rename-Item, a delimiter regression, doc nits).
- N2b: in review at 4edfe428 (reviewer a79d4eef6abd32207). The freeze waits for N2b.
- N3+D: FAIL at 80fc4a74; rebuilding as `-governing-3` plus the tests branch on 0b3d6bd (worker af29c120fe0bee7a6).
  A private CEO-only machine-settings point went to the CTO by message, not into the repo.
- N5: runbook at ba23785 on `issue/...-rehearsal-2` (worker a96f0d10fcda2dc4d); ATRIO_PY is written by the governance
  window, then /trio is ALWAYS reopened, then the patch. Three harness probes (P1-P3, ≤$0.80) are planned, not run.
- Next: after N6-fix merges, ONE batched live sitting for the CEO: N6's check (D1 plus a Bash redirect into .claude),
  P1-P3, and lane P's calls. Then the final offline rehearsal on the frozen head, N5's lane review, and the cut-over.
- N4: the Architect (migration page, docs, README draft).
Brief `ceo-trio-20261211-3`: S and V2 merged; K folds into lane T.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.
- `ceo-trio-20261211-1/3`: answered by the Architect (`docs/consults/ceo-trio-20261211-1-3.md`).
- `ceo-trio-20261211-1/4` to `/9` (scopes: A4 to A6, lane E, E's vision line, A7, lane F): acked to the CTO.
- `/6` answered by the Architect (`docs/consults/ceo-trio-20261211-1-6.md`).
- `ceo-trio-20261211-1/10` (the CEO's rulings, hold lifted, respawn G and I reviewers): acked 07:35.
- Brief 1: `/cto/10` to `/cto/13` acked. Brief 4: `/cto/3` to `/cto/20` and `/architect/1` to `/7` acked; `/tl/7` to `/tl/25` sent.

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
- A worker hung 100 min on `cat >` with no stdin despite the brief: watch every agent's transcript for 20 min of no activity (Monitor), not only live calls.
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
- Live runs (`/cto/22`, `2026-12-11-guard-claude-starts.md`): workers and reviewers NEVER start claude in any form, and every spawn brief says so. The TL runs each capped `claude -p` itself (`--max-budget-usd`, cwd in a scratch fixture outside the project and its parent), announcing each to the CTO first. The guard enforces it once armed (lane N6-fix).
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
