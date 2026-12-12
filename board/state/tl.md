# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

Last event covered: 2026-12-12, about 05:45 local. The TL window booted as `/atrio-tl` at cut-over step 13 (seat
generation 1; guard refusal named the governing path), landed brief 4's record, and started brief 2's lane T.

## Decisions and where each is recorded
- Every brief's lane plan, rulings and lane state: `board/briefs/<id>/lanes.md`.
- Review records: `board/reviews/<branch with / as ->-<head8>.md`.
- Brief 4 (`ceo-trio-20261211-4`): the cut-over is done (`cutover-record.md`); N5's runbook and harness landed as the
  record, 4fd5198, through `tools/merge.py` (its first real run). `-4/cto/49`: one review only; grant $520; tell the
  CTO at $510. The CTO closes briefs 1 and 4 on `-4/tl/57`'s pointers.
- Brief 2 (`ceo-trio-20261211-2`): `-2/cto/5` starts lane T (new names, no live run until the CEO's sitting, the
  merge waits for the CEO's go on `skills/atrio/SKILL.md`, estimate $20, alarm $30). `-2/cto/6`: lane T adds the
  consult's "no hook naming a script the check has not just started" rule; carrying the guard into projects is
  backlog item 24, not lane T's. Design: the Architect's consult `docs/consults/ceo-trio-20261211-2-25.md`.

## Work in flight (agent task ids, brief ids)
- **Lane T** (brief 2, high-assurance): one Sonnet worker in `.worktrees/ceo-trio-20261211-2-atrio-skill`, branch
  `issue/ceo-trio-20261211-2-atrio-skill` from 8ef0d39. Then a fresh Opus reviewer producing independent evidence;
  then the CTO asks the CEO for the go bound to the reviewed head. Its live checks are queued for the CEO's sitting
  with lanes P and V.
- **Lane P** (brief 2): parked at its pushed head; may be rebased and readied offline, no live call.

## Messages received, not yet handled

## Messages sent, not yet acknowledged
- `-2/tl/26` answered by `-2/cto/6`. `-4/tl/57` (brief 4 report) sent, no reply yet.

## Message ids handled since the last hand-over
- Brief 4: `-4/cto/46`, `/49` acked; `-4/tl/55` to `/57` sent.
- Brief 2: `-2/cto/5`, `/6` acked; `-2/architect/1` acked; `-2/tl/25`, `/26` sent.
- Seats: `seat/tl/1` sent; `seat/architect/1` acked.

## Messages drafted, not sent

## Files outside the repo
- The installation profile (private): machine rules carried into every sub-agent brief.
- The CTO's measuring script, in the profile's private area (the CTO runs it).

## Honest misses
- 2026-12-12: I told the CTO the runbook branch's tests passed on a trial merge, having run only its own test file;
  the full suite's name check was red. A trial merge runs the full suite, or the claim names what ran.
- 2026-12-12: my spend figure ($469) counted only this window's calls by hand; the CTO's measure was $484. Quote the
  CTO's measure, or say mine is partial.

- 2026-12-12: lane T option C's worker brief said "the hook-arming steps go" without "keep every hook a project
  already has"; the skill then stripped armed role hooks (FAIL at 62f60b86). A removal in a brief names what must
  stay.

## Lessons
- The main checkout is shared: a `git pull` can race another role's commit. Check `git status` before acting on a
  pull error, and never `reset --hard` there.
- `git pull --rebase origin main` can fail with "Cannot rebase onto multiple branches" while another role fetches.
  Sync with `git fetch -q origin && git rebase -q --autostash origin/main`, then push.
- Every brief: `timeout`, stdin from `/dev/null`, `&&` after every `cd` (a reviewer's failed `cd` ran a staging
  step in the main checkout, 2026-12-12), and a unique scratch folder made and checked first.
- Verify a worker's head, merge-commit count and paths with git before the review; compare cherry-picks by patch id.
- `git commit -- <path>` does not take a new file: `git add -- <path>` first.
- The merge tool refuses merge commits inside a branch: workers commit plain commits only.
- A "running" agent with an open call and no result may be waiting on a prompt: read its transcript's last entry
  before stopping it.

## Local procedures
- **Merge road:** `tools/merge.py <branch> <full head> --brief <id> --repo <main checkout>`, run in the background
  (the suite takes about 14 minutes); push the verdict record first, since the tool reads `origin/main`.
- **Live runs:** workers and reviewers never start claude. The TL runs each capped `claude -p` itself, in a scratch
  fixture outside the project and its parent, after the CEO approves it; none while the CEO is away.
- **Every brief carries:** the desk rule (never `py`, `python` or `python3`; the full interpreter path;
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`); the public-repo rule; "the GitHub repo is renamed atrio; don't change origin".
- **Never ask the CEO to run a command or edit a file.**
- Review bars: the CEO's guard bar (`board/decisions/2026-12-11-guard-review-bar.md`); the merge tool is judged
  strictly.
- After two failed rounds on a lane, bring the CTO options; a third FAIL holds the lane for the CEO.
- `board/**` is main-only: branches never touch it; roles write it on main, committing only their own paths.

## Checklist
- [x] Boot at step 13; check in.
- [x] Brief 4's record landed (4fd5198); evidence pointers to the CTO (`-4/tl/57`).
- [ ] Lane T, option C: FAIL at 62f60b86; asked the CTO for one text-only fold plus the M3 scope ruling (`-2/tl/32`). Was: a fresh worker on `issue/ceo-trio-20261211-2-atrio-skill-c` from 1525074,
  `SKILL.md` only, no hook anywhere → verify → one fresh review → record → tell the CTO the reviewed head → the CEO's
  go → merge. The check and refactor stay parked at c6bf79fa (item 24 carries option B). Estimate $38, alarm $42.
- [x] Lane T: STOPPED after round 2 (FAIL at 7b3b7da1, then c6bf79fa). Options A (round 3 by form), B (allowlist of canonical hook text, my lean), C (SKILL.md with no hook, check parked) out to the Architect (`-2/tl/29`), then to the CTO with its view. No round 3 without a ruling.
- [ ] Queue lane T's live checks for the CEO's sitting (with P and V).
- [ ] Lane P: rebase and ready offline, if the CTO wants it before the sitting.
- [ ] **At this window's first in-place re-boot** (`-1/cto/11`): record in brief 1's lanes.md, last section, the
  guard's refusal (its reason) and the seat file's generation, unchanged at 1. That meets brief 1's test 5.
- [ ] The next live sitting's list: brief 1's test 5 (if not met above) and test 7 with a real typed second claim
  (~$0.60, capped); lane T's live checks (brief 2 lanes.md, "Lane T: built"); lane P's calls; the Architect's
  matcher test (`-2/architect/4`: a role's NotebookEdit off its allowlist, a replaced holder's SendMessage).
