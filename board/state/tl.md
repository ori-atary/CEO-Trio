# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Every brief's lane plan, rulings and lane state: `board/briefs/<id>/lanes.md`. Brief 4's holds the CTO's rulings
  `/cto/3` to `/cto/20`, plus the held-at-cap table. Rulings since: `/cto/21` to `/cto/26` (below).
- Review records: `board/reviews/<branch with / as ->-<head8>.md`.

## Work in flight (agent task ids, brief ids)
**Brief `ceo-trio-20261211-4`** (the ATRIO rename). Grant $500, alarm $480 (the CTO raises under the CEO's standing
authority, `/cto/37`); about $451 at the last measure. Ask the CTO for a measurement before each review or fold; at
most two agents at once. Lane file: `board/briefs/ceo-trio-20261211-4/lanes.md` (rulings, held heads,
post-cut-over items).
- **Everything for the cut-over is merged, reviewed and frozen.** main is frozen for code and docs at **57f7def**
  (board/** is fine). Merged tonight: README 3dbda7f (live), N2a-anchors 82b82b2, -rename-absent 78b4f28, N2b
  f33b18f, governing tests 1f270e7, N6-fix 3bcb50a, N2b-tail 56e9018, govtest fix 57f7def.
- **The rename branch, final:** `issue/ceo-trio-20261211-4-rename` at **12ad74f5** (lane E 030f942, the script with
  `--in-force 2026-12-12` e43a130, the README 4aa0fbb and 12ad74f). The mechanical delta check found every piece
  equal (`...-rename-12ad74f5.md`); the CEO's Go 1 binds to this head. The TL merges it at runbook step 6 as its
  last act.
- **The governing patch:** `issue/ceo-trio-20261211-4-governing-3` at **9436e34a**, PASS-WITH-MINORS
  (`...-governing-3-9436e34a.md`). The governance window applies it at step 9 (that is the arming).
- **The runbook:** `issue/ceo-trio-20261211-4-rehearsal-6` at **b21c66a** (`docs/atrio-cutover-runbook.md`). It
  stays on its branch through the cut-over and lands afterwards as a record. The final rehearsal PASSES on 57f7def
  with main's real install.py (`-rehearsal-5` 6539f99, 2351 passed); the re-run of the dry-run and undo checks
  PASSES.
- **The live sitting** (N6's guard live check plus probes P1-P3, $1.00 cap): fixtures and `RUN.md` are in the
  session scratchpad under `live-sitting/` (a private path, not in the repo). The TL runs each line itself, with
  `cd <fixture> &&`, never `;`; each is announced to the CTO, and the CEO approves the prompt. If not run tonight, it
  opens the morning, before anything is armed.
- **Tomorrow morning, with the CEO:** the live sitting, then the cut-over per the runbook (b21c66a): the CEO's go on
  12ad74f and 9436e34a, the TL's hand-over and board conversions in step 4, the TL's merge at step 6, then the
  governance window.
- Workers idle: N5 `a96f0d10fcda2dc4d`; N3+D `af29c120fe0bee7a6`; N2b `a07d6a22743aa6675`; N6
  `af7a3256880fe53a1`.
**Brief `ceo-trio-20261211-2`:** lane P parked at 0376e28 (worker `ad1d22e3b75795bf6`); its live calls ride a later
sitting; it rebases onto main before review.
**Brief `ceo-trio-20261211-1`:** done apart from lane E (inside the rename branch).

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- Brief 4: `/cto/3` to `/cto/40` acked; `/architect/1` to `/10` acked; `/tl/7` to `/tl/51` sent.
- `/cto/21`: grant $220 (later $350, `/cto/24`). `/cto/22`: the claude-start rule (in N6-fix). `/cto/23`: hold at the
  cap (lifted by `/cto/24`). `/cto/25`: the N2b fold plus the Cc rule. `/cto/26`: the README now, and tonight's aim.
- A private CEO-only machine-settings point went to the CTO by message (`/tl/25`), never into the repository; the
  CEO ruled "Guard blocks it" (`/cto/22`).

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.

## Honest misses
- 2026-12-11: a stray `python -` with a heredoc in one of my commands fell into an interactive loop and wrote about
  64 MB of output before I stopped it. Never pass `-` to the interpreter in a command line built by hand.
- 2026-12-11: my own spend estimates ran about 40% low against the CTO's harness measure; brief 4 hit its cap twice.
- 2026-12-11: the TL gave an ETA from a stale clock reading (19:04) instead of reading the clock; and briefed the delta check with a wrong expectation (the script patch equal to 9436e34a). Read the clock before every ETA.
- 2026-12-11: N2b's worker ran `python3 --version` once, against the desk rule (no hang); reported to the CTO.

## Lessons
- The main checkout is shared with the CTO and the Architect: a `git pull` can race their commits. Check
  `git status` before acting on a pull error, and never `reset --hard` there.
- Give each agent a unique scratch folder name in its brief.
- Every brief puts `timeout` and stdin from `/dev/null` on each command. A worker still hung 100 minutes on a bare
  `cat >`: keep a Monitor that flags any agent with an open tool call and 20 minutes of no transcript activity
  (transcripts are under the session's `subagents/` folder), and re-arm it when it expires.
- A "running" agent with an open `claude -p` call and no result may be waiting on a permission prompt: read the
  transcript's last entry before stopping it.
- Put the suite and the push in one command in the scratch merge, re-merging and retrying only when nothing but
  `board/` and `docs/` moved.
- The merge tool refuses merge commits inside a branch: workers commit plain commits only; re-cut a branch that took
  main in by merge.
- `git commit -- <path>` does not take a new file: `git add -- <path>` first.
- A worker's "done" report can be fast and true. Still verify the head, the merge-commit count and the paths with
  git before spawning the review.

## Local procedures
- **Live runs** (`/cto/22`, `2026-12-11-guard-claude-starts.md`): workers and reviewers NEVER start claude in any
  form, and every spawn brief says so. The TL runs each capped `claude -p` itself (`--max-budget-usd`, cwd in a
  scratch fixture outside the project and its parent), announcing each to the CTO first.
- **Every brief carries:** the desk rule (never `py`, `python` or `python3`; the full interpreter path;
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`); `timeout` with stdin from /dev/null; a unique scratch folder; never the real
  config; the public-repo rule; "the GitHub repo is renamed atrio; a push prints the new address; don't change
  origin".
- **Never ask the CEO to run a command or edit a file.** Opening a window and typing a role command are the CEO's acts.
- STANDARD §13 governs the board: the TL writes lane state and findings in the brief's lane file; message ids are
  `<brief-id>/tl/<n>`.
- Review bars: the CEO's guard bar (`board/decisions/2026-12-11-guard-review-bar.md`) judges guards against mistakes;
  the merge tool is judged strictly (no crafted name or content merges unreviewed).
- After two failed rounds on a lane, bring the CTO options; a third FAIL holds the lane for the CEO.
- `board/**` is main-only (`/cto/10`): branches never touch it; roles write it on main.
- No seat file exists until the guards are armed at the cut-over; fencing is the TL's own check.

## Checklist
- [ ] N2b fold → fresh review → merge.
- [ ] N6-fix and N2a-anchors verdicts → merge.
- [ ] README lane → scoped review → merge.
- [ ] N3+D fresh review.
- [ ] Live sitting (announced): N6 check, P1-P3, lane P.
- [ ] Final offline rehearsal on the frozen head → N5 review → tell the CTO.
- [ ] Cut-over per the runbook.
