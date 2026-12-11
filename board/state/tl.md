# TL state

Written only by the TL, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- Every brief's lane plan, rulings and lane state: `board/briefs/<id>/lanes.md`. Brief 4's holds the CTO's rulings
  `/cto/3` to `/cto/20`, plus the held-at-cap table. Rulings since: `/cto/21` to `/cto/26` (below).
- Review records: `board/reviews/<branch with / as ->-<head8>.md`.

## Work in flight (agent task ids, brief ids)
**Brief `ceo-trio-20261211-4`** (the ATRIO rename). Grant $350, alarm $320
(`board/decisions/2026-12-11-grant-raise-2-ceo-trio-20261211-4.md`). The CTO measured $255 at `/cto/26`. **Ask the
CTO for a measurement before each new review or fold. Run at most two agents at once** (`/cto/24`).
- Merged: N1 1258d00, N1-tail 5a0c1c3, N2a b3ae5bc, N2a-tail a604e10, N6 a11ea75, N6-tail 0b3d6bd. Lane C (brief 1)
  009c578.
- **Running (as of the second in-place re-boot):**
  - N2b round-2 review at 9544824c (the fold of `...-merge-checks-4edfe428.md` FAIL, plus the Cc rule): reviewer
    `aa1844fd296a968a0`. On PASS, merge.
  - N6-fix fold: worker `af7a3256880fe53a1` on `-guard-fix` (47a974eb FAIL, `...-guard-fix-47a974eb.md`). Per
    `/cto/27` it CLOSES THE CLASS: any word `claude` (or ending /claude, \claude, claude.exe) after splitting on
    separators is a start; the TL only in the whole allowed form; git push read the same way; budget-before-redirect
    fix; Nice 1-5. The docs name the accepted price (`echo claude` etc. refused). Then a fresh review.
  - N2a-anchors merge (PASS-WITH-MINORS at 19599c41): my background shell, scratch worktree `.worktrees/merge-n2aa`
    (merge commit 725e3e5), suite, then push with retry. Its Should fix 1 (a keep entry whose files are all absent is
    skipped) still needs a small follow-up commit, to be reviewed with N6-fix's next round.
- **Next, in order (at two agents; ask the CTO to measure first):**
  1. **README review:** branch `issue/ceo-trio-20261211-4-readme` at 775a81c (worker `a0a9ee4e789ad93f5`, done: links
     check, the three approved lines byte for byte, suite 1473/7). One scoped review; the CEO's go is
     `board/decisions/2026-12-11-readme-atrio.md` (forward line, d380d64). BEFORE its review (the CTO): the badge and "Project status" show v2.2 until the cut-over (README worker), and the runbook freeze step sets v2.3 in the README with the standard, harness-checked (N5 worker). Both at the next free slot.
  2. N3+D fresh review: `issue/ceo-trio-20261211-4-governing-3` 19d0678 (`.claude/**` only) plus
     `-governing-tests-2` be6086c. Composed tree: 1865 passed, check live. Earlier FAIL `...-governing-2-80fc4a74.md`.
     Worker `af29c120fe0bee7a6` (idle). Never merged by the TL: the governance window applies it.
  3. The live sitting: the TL's own capped `claude -p` runs, each announced to the CTO first (`/cto/22`). N6's check
     (D1 plus a Bash redirect into `.claude`), N5's probes P1-P3 (plan in N5's report; ≤ $0.80), then lane P's
     calls. NO worker or reviewer starts claude.
  4. The final offline rehearsal on the frozen head (N5 worker `a96f0d10fcda2dc4d`, branch
     `issue/ceo-trio-20261211-4-rehearsal-2` at 1d2f24b; runbook `docs/atrio-cutover-runbook.md`), then N5's lane
     review, then the cut-over.
- **Tonight** (`/cto/26`): the CEO is back around 19:00-20:00 for the live sitting and the cut-over. Tell the CTO the
  moment the rehearsal passes, or the moment a FAIL moves it to tomorrow. Never cut a review for time.
- **The cut-over** (runbook): the TL freezes main and builds the rename branch from four pieces (the script output
  with `--in-force`, lane E 33df433a, CLAUDE.md's `skills tools` line, and the README's temporary line removed). Then
  one delta review and the CEO's go on that head. The TL hands over (state plus board conversions) and keeps its
  window open, merges the rename branch as its last act (`/cto/14`; on a failure, stop and report to the governance
  window), then closes. The `/trio` governance window writes `ATRIO_PY`, the CEO reopens it, it checks the variable,
  then applies `-governing-3` and runs the installer.
- N4 (the Architect): the migration page, docs, README draft. It owes the guard doc after N6-fix, the probe results,
  and a last read of the migration page.
**Brief `ceo-trio-20261211-2`:** lane P PARKED at 0376e28 (worker `ad1d22e3b75795bf6`; two uncommitted edits in its
worktree). It resumes with its live calls in the live sitting and rebases onto N1 before review. T, R and V wait for
the cut-over.
**Brief `ceo-trio-20261211-1`** (grant $250): only D's content (inside N3+D) and lane E (its go re-bound at the
cut-over) remain. Interim road until N3+D puts the seven patterns on main.
**Brief `ceo-trio-20261211-3`:** S and V2 merged; K folds into lane T.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- Brief 4: `/cto/3` to `/cto/26` acked; `/architect/1` to `/7` acked; `/tl/7` to `/tl/27` sent.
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
