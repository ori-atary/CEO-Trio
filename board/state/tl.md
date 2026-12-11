# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Lane plan, classes and models of `ceo-trio-20261211-1`: `board/briefs/ceo-trio-20261211-1/lanes.md`.

## Work in flight (agent task ids, brief ids)
Brief `ceo-trio-20261211-1` (grant $180; alarm the CTO if the projection passes $160):
- A1 merged at `1b0d3e0` (PASS-WITH-MINORS at d56b5586, round 7). Config gap for the CEO (nested `CLAUDE.md` and
  `.claude/`) carried in `lanes.md` for lane D.
- A2 merged at `5f95295` (PASS-WITH-MINORS at 72472c64, round 2); product acceptance after lane D arms it.
- A3 (guard fixes): FAIL twice (978d6991, 67cac7f1). The CTO approved a push allowlist fold and one scoped review;
  a third FAIL holds the lane for the CEO. Worktree `.worktrees/ceo-trio-20261211-1-guard-fixes`.
- C (merge tool): FAIL twice (2eccc819, 9ea6f31f); HOLDS at 9ea6f31f for the CEO: extend the ruling to
  `**/CLAUDE.local.md`, `**/AGENTS.md` (and decide `.mcp.json`), then fold the tool's list and two Should-fixes. Refuses to run until
  lane D's nested patterns are on main.
- Brief 1 projects to about $157 after A3's round 2 (2026-12-11).
- B merged `a16b644`; F merged `bd057c9`; both accepted.
- E (CLAUDE.md): PASS at 33df433a, go bound; merges after D.
- D waits for A2 (and C for the merge road) (notes in `lanes.md`, plus brief 3's `/trio`-window changes).
Brief `ceo-trio-20261211-2` (grant $200; acked `/1`, `/2`):
- G (gauge, `.worktrees/ceo-trio-20261211-2-gauge`): under review at e57eb927. Its `SKILL.md` commit `3b23635`
  needs the CEO's go: send the CTO the reviewed head (asked together with lane T's).
- I (installer, `.worktrees/ceo-trio-20261211-2-install`): FAIL at 1e3ed8c8; folded; round 2 under review at
  e3cbe05f. WSL distro `ceo-trio-test` (the CEO's decision) is for lanes I and V only.
- T, P, R, V: not started (T after brief 1's guards and merge tool; K and T' of brief 3 fold into T, R' into R;
  T's brief takes scope `ceo-trio-20261211-2/3` (mode A rules) and `ceo-trio-20261211-3/5` (K's task fields)).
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

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.

## Honest misses

## Lessons
- The main checkout is shared with the CTO and the Architect: a `git pull` can race their commits. Check
  `git status` before acting on a pull error, and never `reset --hard` there.
- Reviewers share the scratchpad: give each a unique folder name in its brief (a lane C reviewer's folder was
  deleted by a parallel agent).
- `git commit -- <path>` does not take a new file: `git add -- <path>` first, and chain the merge only after the
  record's push succeeds.
- Running a script under `MSYS_NO_PATHCONV=1` needs a drive-form script path.

## Local procedures
- CEO away (from 2026-12-11, 5+ hours): keep building within the three grants; anything only the CEO gives (the
  `/trio` window, SKILL.md and README gos, a brief-1 grant past $180, the WSL sign-in) queues: hold that lane at its
  last pushed head and start other work. Never exceed a grant; at a cap, stop and report.
- STANDARD §13 (merged 9115af6, v2.2 at 6763a3f) governs the board from now: the TL writes each lane's state in the
  brief's lane file (`board/briefs/<id>/lanes.md`); the TL's findings go in that file with a pointer to the CTO, not
  into `board/BACKLOG.md`; new message ids are `<brief-id>/tl/<n>` (the earlier `/20`-up split stands for ids
  already sent).
- Brief 1's grant is $180 (the CTO's one raise). $160 is an alarm: report to the CTO and keep going. $180 is the cap:
  at a projected pass of $180, hold every brief 1 lane at its pushed head and report (only the CEO can raise).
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
