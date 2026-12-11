# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
Brief `ceo-trio-20261211-1` (grant $210, `board/decisions/2026-12-11-grant-raise-ceo-trio-20261211-1.md`; ~$168
spent; alarm $195, hold again at a projected pass of $210). Hold lifted by `ceo-trio-20261211-1/10` (acked). The CEO's
instruction-file ruling: `board/decisions/2026-12-11-instruction-files.md` (the fold at 839457b5 carries it). Plan:
C (full suite, then a fresh strict review, merge), then D (worker drafts, fresh reviewer), then report to the CTO.
- Merged: A1 `1b0d3e0`, A2 `5f95295`, A3 `b6ead8d`, B `a16b644`, F `bd057c9`. The guards are accepted on the product
  side only after lane D arms them. A3 finding (a) is backlog item 15; (b) reviewer `no_merge` goes in D's patch.
- C (merge tool): FAIL twice; prepared fold `839457b5`: `322 passed, 3 skipped`; fresh strict review (round 3)
  running since 08:05. Its worker keeps context.
- D: next after C; a WORKER drafts the one patch (patterns per the ruling) and a fresh reviewer checks it (the CTO:
  the patch is code, I2; author is not reviewer); the `/trio` window's audit comes on top. Brief 3's parts on brief
  3's grant.
- E (CLAUDE.md): PASS at 33df433a, go bound; merges after D.
Brief `ceo-trio-20261211-2` (grant $200, ~$50 spent; acked `/1`, `/2`, `/cto/10`). Lane state and the order hazard:
  `board/briefs/ceo-trio-20261211-2/lanes.md`.
- I: merged `7e15adb` (PASS-WITH-MINORS at e3cbe05f). I-tail (yes by `/cto/10`): worker in
  `.worktrees/ceo-trio-20261211-2-install-tail`, branch `issue/ceo-trio-20261211-2-install-tail`; then a fresh review;
  merges BEFORE G (takes the example's unconfirmed context window out).
- G: PASS-WITH-MINORS at e57eb927; G-fold worker on its branch (`/cto/10`); then a fresh review; then send the CTO the
  folded head for the CEO's SKILL.md go (3b23635 plus the quoting line).
- P: after G merges (the CTO: may go ahead). T, R, V: wait for brief 4's cut-over (the ATRIO rename), built once under
  the new name. T's brief takes scopes `ceo-trio-20261211-2/3`, `2/4` and `ceo-trio-20261211-3/5`.
Brief `ceo-trio-20261211-4` (ATRIO rename, $120): awareness only; plan its lanes only after brief 1's lane D is
  applied; all land in one cut-over in the CEO's `/trio` window. The Architect does discovery and design now.
Brief `ceo-trio-20261211-3` (the board contract, $80; acked `/1`, `/3`, `/4`): S merged 9115af6, V2 merged 6763a3f,
  both accepted or reported. K folds into lane T (a scope line on its task fields is coming from the CTO; ask the CTO
  before K fixes its fields). README v2.1 lines 12 and 777 go to lane R.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- A1 options after round 3 to the CTO.

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/1` (brief), `ceo-trio-20261211-1/2` (scope): acked to the CTO.
- `ceo-trio-20261211-1/3`: answered by the Architect (`docs/consults/ceo-trio-20261211-1-3.md`).
- `ceo-trio-20261211-1/4` to `/9` (scopes: A4 to A6, lane E, E's vision line, A7, lane F): acked to the CTO.
- `/6` answered by the Architect (`docs/consults/ceo-trio-20261211-1-6.md`).
- `ceo-trio-20261211-1/10` (the CEO's rulings, hold lifted, respawn G and I reviewers): acked 07:35.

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
- Running a script under `MSYS_NO_PATHCONV=1` needs a drive-form script path.

## Local procedures
- CEO away (from 2026-12-11, 5+ hours): keep building within the three grants; anything only the CEO gives (the
  `/trio` window, SKILL.md and README gos, a brief-1 grant past $210, the WSL sign-in) queues: hold that lane at its
  last pushed head and start other work. Never exceed a grant; at a cap, stop and report.
- STANDARD §13 (merged 9115af6, v2.2 at 6763a3f) governs the board from now: the TL writes each lane's state in the
  brief's lane file (`board/briefs/<id>/lanes.md`); the TL's findings go in that file with a pointer to the CTO, not
  into `board/BACKLOG.md`; new message ids are `<brief-id>/tl/<n>` (the earlier `/20`-up split stands for ids
  already sent).
- Brief 1's grant is $210 (the CEO's raise). $195 is an alarm: report to the CTO and keep going. $210 is the cap:
  at a projected pass of $210, hold every brief 1 lane at its pushed head and report (only the CEO can raise).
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
