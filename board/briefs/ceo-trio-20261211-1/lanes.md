# Lanes of brief ceo-trio-20261211-1 (TL plan)

Written by the TL. The brief is the record of scope; this file records the TL's challenge, classes, models and the
questions put to the Architect. Baseline before any lane: `main` at `62edd78`, suite `10 passed`.

## Lane 0: the CEO's additions to the standard
- Branch `issue/ceo-trio-20261211-1-standard-additions`. Class **fast**. Worker: economical tier.
- Challenge: serves the outcome as the CEO's recorded go; the text is fixed by the decision record, so the only risk
  is changing anything else. Reviewer checks the diff is exactly the two additions with the three copy fixes.
- Merge: interim road; the CEO's go is `board/decisions/2026-12-11-standard-additions.md`.

## Lane A: the guards (`tools/trio_guard.py`)
- Branch `issue/ceo-trio-20261211-1-guards`. Class **high-assurance** (authority, a public interface, fail-closed).
- Worker on the **economical tier (Sonnet)**, escalated to Opus only after a failed review round (STANDARD §1). The
  TL first chose Opus for this lane (its edge cases are where a correlated miss costs most); the revised estimate
  below shows Opus would take the brief to about $113 of the $120 grant, leaving no margin for a failed round, so the
  reviewer (Opus) carries the independence instead.
- Challenge: must exist (I1 to I4, I6, I8 are policy until it does); right module per the brief; no simpler road,
  since a hook is the only veto the harness gives. A wrong choice costs a guard that refuses honest work or passes a
  forbidden write; the live tests are the evidence.
- Waits for the Architect on questions 1, 2, 5 and 6 below.

## Lane B: seat files written by the gauge
- Branch `issue/ceo-trio-20261211-1-seats`. Class **high-assurance** (concurrency; and the merge changes the gauge
  that every project on the machine runs, since `install.ps1` links `skills/`).
- Challenge: extends the existing gauge's UserPromptSubmit mode rather than a new hook, so no new registration is
  needed for the claim. The reviewer must confirm the gauge's existing modes are unchanged.
- Waits for the Architect on questions 1 to 4 below.

## Lane C: the merge tool (`tools/merge.py`)
- Branch `issue/ceo-trio-20261211-1-merge-tool`. Class **high-assurance** (pushes the integration branch).
- Challenge: replaces a hand-run road with a checked one; no `gh` and no CI, so the tool defines its own stand-ins.
- Waits for the Architect on questions 6 and 7 below.

## Lane D: arming
- After A and B merge. The TL prepares one patch file in this folder; the CEO's `/trio` window applies it.

## Estimate (USD, read against the harness; each agent start counted)
| Lane | Worker | Reviews | Total | CTO's figure |
|---|---|---|---|---|
| 0 | 1 Sonnet start, ~$2 | 1 Opus, ~$2 | ~$4 | $3 |
| A | Sonnet, ~$20 | 1 to 2 Opus, ~$10 | ~$30 | $30 |
| B | Sonnet, ~$10 | 1 to 2 Opus, ~$6 | ~$16 | $15 |
| C | Sonnet, ~$20 | 1 to 2 Opus, ~$10 | ~$30 | $30 |
| D | TL prepares, no worker | none (governing, CEO's window) | ~$5 | $10 |
| Live tests | `claude -p`, capped each | | ~$5 | $5 |
| **Total** | | | **~$90** | $50 to $95 |

With lane A on Opus the total would be about $113. The TL window's own turns also draw on the grant and are not in
these figures; the TL cannot read its own spend from inside the window, so the CTO reads it from the harness.

## Questions to the Architect (consult `ceo-trio-20261211-1/3`)
The TL's proposal follows each question; the Architect settles it or replaces it.

1. **Seat file name and content.** Proposal: named by the short role (`tl.json`), the gauge mapping its role key by
   stripping the `<p>-` prefix. Content: `{"role": "tl", "skill": "ceo-trio-tl", "session_id": "...", "generation":
   <int>, "claimed_at": "<ISO-8601 UTC>"}`. A claim fires only when the prompt's first token is exactly `/<skill>`
   (so `/<skill>-oldtonew` never claims).
2. **The lock.** Proposal: an OS-held lock on a persistent per-seat lock file (`msvcrt.locking` on Windows,
   `fcntl.flock` elsewhere, both standard library), released by the OS when the process dies. No dead-lock takeover
   step, so the two-step race in the gauge's current `Lock` cannot occur for a claim. The read of the generation and
   the atomic replace (`os.replace` of a temp file in the same folder) both run inside the lock; a failed replace is
   an error, never retried silently.
3. **Retire.** Proposal: `handed-off --retire` leaves the seat file; the retired session stays the named holder until
   the next claim raises the generation. The guard needs no "vacant" state.
4. **Other projects.** Once lane B merges, the gauge writes seat files in every project with a `roleopt.json`, and
   those projects may not ignore `.claude/trio/seats/`. Proposal: the gauge writes `.claude/trio/seats/.gitignore`
   holding `*`, so the folder ignores itself in any project.
5. **The guard's command in tracked files.** The machine rule wants the interpreter's full path in every hook
   command, and the repository is public, so a tracked hook (skill frontmatter, `.claude/settings.json`) cannot hold
   it. Proposal: tracked hooks call the interpreter through an environment variable set in untracked settings, and
   the command exits 2 (block) when it is unset or fails, so the guard fails closed. Needs a live test that exit 2
   blocks in `bypassPermissions`.
6. **Where the tools' tests run.** The suite command is `pytest skills`, and the brief puts the tools in `tools/`.
   Proposal: workers run `pytest skills tools` now; lane D's patch updates the command in the governing files.
7. **Lane C's records and stand-ins.**
   - "A PR": the branch `issue/<slug>` on `origin` at a named head.
   - "A required check": the full suite, run by the tool in its scratch worktree on the merge of that head into the
     current `origin/main`.
   - Verdict: `board/reviews/<branch with / as ->-<head8>.md`, front matter `brief`, `branch`, `head` (full sha),
     `verdict`, `must_fix` (numbered list, empty for PASS); the reviewer's result below it.
   - Waiver: `board/decisions/<date>-waiver-<branch>-<head8>-<n>.md`, front matter `kind: waiver`, `branch`, `head`,
     `finding`, `owner`, `reason`.
   - The CEO's go: the existing shape (`kind: go`, `brief`, `paths`). It binds to the brief and the paths, not to a
     head, since the CEO approves text, not commits. A governing path (`.claude/**`) is always refused: it changes
     only in a `/trio` window.

## After the consult (TL, 2026-12-11)
The Architect's answer is `docs/consults/ceo-trio-20261211-1-3.md` (at `c3c3055`). The TL takes it whole, the replaced
CEO's go included (it binds to branch and head), and adds the optional `ceo_only: [n]` list to the verdict.

**Sequence.** The path-class function is one module that lanes A and C share, so it goes first as its own branch:
- **A1** `issue/ceo-trio-20261211-1-paths`: `tools/trio_paths.py` and its tests. Built by lane A's worker, reviewed
  and merged on its own. Class high-assurance (every guard and merge decision rests on it).
- **A2** `issue/ceo-trio-20261211-1-guards`: the guards, from `main` after A1 merges, same worker.
- **B** `issue/ceo-trio-20261211-1-seats`: starts now, in parallel with A1.
- **C** `issue/ceo-trio-20261211-1-merge-tool`: starts after A1 merges.

**Tests** run as `pytest skills tools` from now (consult §6).

**Live tests** run in fixture projects outside the repository only; a role command typed in this checkout would take
a real seat (consult §1). Caps: each `claude -p` run `--max-budget-usd 0.50` on the economical tier; lane A up to $3
in all, lane B up to $1.

**For the CTO** (asked in message, not decided here): the brief places the "replaced holder refused" live test in this
repository after lane D. The TL recommends running it in the fixture instead, so no real seat is taken. `CLAUDE.md`'s
test command (CEO-gated) also needs the `tools` path.

## Notes collected for lane D's patch
- `.git/**` and (optional, consult `/6`) `.worktrees/**` in the governing list (A1 reviews).
- Workers refused the record folders `board/reviews/**` and `board/decisions/**` (consult §5).
- The role skills' boot text no longer says the seat hook is not built (Architect, after lane B).
- After arming, each role window needs its role command typed once: only a submitted prompt claims a seat, and
  with no seat file the guard refuses everything (Architect, after lane B). The CTO tells the CEO.
- A2's refusal message for a non-drive path says "give a full drive path" (A1 round 2).

## A1 after its third failed round (TL, for the CTO)
Three rounds, three different classes of miss, each needing a deliberately crafted name: Windows path forms (round
1), worktree-prefixed git names (round 2), Unicode case folding (round 3). The pattern says the matcher's input space
is open-ended, not that the worker is careless. Two questions, then options.

- **The bar.** STANDARD §2 says guards stop drift and accidents, not a determined agent, and are never a security
  boundary. All three Must-fixes need intent. The reviewers judge against a crafted name, which the standard does not
  ask the guard to stop. A recorded bar ("a name an agent would plausibly produce by mistake") would end the loop;
  only the CEO can set it, since it decides which security findings stand.
- **Options:**
  1. *(TL's recommendation)* **Close the input space instead of chasing forms.** Names must be printable ASCII
     with no `:` and no segment ending in a dot or space; anything else raises (refuse) for the guard and counts as
     code for the merge tool. Fold ASCII only. Validate `root`. This removes the Unicode, stream and trailing-dot
     classes at once and stays fail-closed; an honest name outside the set is refused, which costs one rename. Then a
     fourth review. About $4 (fold) + $5 (review).
  2. Option 1 plus the CEO's recorded bar, so later reviews judge drift and accidents.
  3. Ask the CEO to waive Must fix 1 as outside §2's purpose, filed as a named limit. Cheapest; leaves the hole.
  4. Stop A1 and rethink with the Architect; A2 and C stay blocked.

## A1 after its fifth failed round (TL, for the CTO)
Rounds 4 and 5 each found a crafted git name that imitates a protected path through a Windows alias (a backslash,
then a short name `CLAUDE~1`). Guessing what an outside-set name aliases is the open-ended part. Proposal: for the
merge tool, **any name outside the plain set classes `governing`**, which the merge tool always refuses (consult §7);
add `~` and trailing dot or space to what puts a name outside the set. No honest name in the repository's history or
in a 24,517-name repository falls outside the set (round-4 evidence), so honest work is not blocked; a crafted name
can then never merge through the tool at all. The guard side is unchanged. Then a 6th review scoped to `classify`.
- Config gap (A1 round 7, Should fix 1; the CEO's call as a security item, before lane C ships): `**/.claude/**`
  governing and `**/CLAUDE.md` CEO-gated in `.claude/trio.json`; consider `.mcp.json`.
- Lane C's brief takes the Architect's three merge items (`docs/consults/ceo-trio-20261211-1-20.md`) and lists names
  with `git diff --raw -z --no-renames`; its reviewer judges "no crafted name merges unreviewed" strictly.

## Lane A3 (TL finding from A2's round-2 review; before lane D's patch is applied)
A2 merges at its reviewed head 72472c64. Two Should-fixes become lane A3, class standard, fixed before the guard is
armed: the `merge.py` pattern refuses honest reads and `git add` of the merge tool (it would block lane C's own
follow-up work once armed); and a push with an implicit target from a checkout on `main` is not caught (fix, or name
the limit). Verdict: `board/reviews/issue-ceo-trio-20261211-1-guards-72472c64.md`.

## A3 after its second failed round (TL, for the CTO)
Rounds 1 and 2 each found a plausible push form the scanner reads wrong (a redirect, then a command substitution).
Parsing every shell form is open-ended, and STANDARD §2 already calls commands a drift guard. Proposal: close the
input space for pushes. A worker or unnamed type may push only in the form its definition already prescribes,
`git push [-u] origin <literal branch>`, where the branch is a plain name that is not the integration branch and has
no `$`, backtick, `HEAD`, `@` or `:`; every other push is refused with that form as the reason. Honest cost: none
for the trio's own workers (their definition uses that form). Then one review scoped to the push rule.
- Instruction files (lane C round 2; the CTO's recommendation for the CEO's morning ruling, from the Claude Code
  docs): governing `**/.claude/**`, `**/.mcp.json`, `**/.worktreeinclude`; CEO-gated `**/CLAUDE.md`,
  `**/CLAUDE.local.md`, `**/AGENTS.md`; no `@` imports in tracked instruction files. Lane C's fold is prepared on this
  basis and waits for the ruling; lane D's `.claude/trio.json` patch carries the ruled list.
- TL findings from A3 round 3, for the CTO to rank: (a) refuse a push branch starting with `heads/`, and allow only
  `-C <folder>` before `push` (closes named limits 1 and the inline `-c` form, a few lines); (b) lane D's config
  gives the reviewer `no_merge` (a reviewer could run `python tools/merge.py` today).

## C after its third failed round (TL, for the CTO)
The round-2 path findings and the config gate are closed. The import ban fails: `find_imports` tries to skip fences
and code spans the way Markdown does and gets it wrong in at least seven ways
(`board/reviews/issue-ceo-trio-20261211-1-merge-tool-839457b5.md`). Options:
1. **Recommended: over-approximate, do not parse.** Refuse any `@` in an instruction file that does not follow an
   ASCII letter or digit (email-like text still passes); refuse a non-UTF-8 file or one with a NUL byte. No Markdown
   model, so no parser mismatch to find. The cost is false refusals of harmless `@` in code examples inside instruction
   files; today there are none on main, and `/trio`'s audit (scope `ceo-trio-20261211-2/4`) lists them for an adopting
   project. One fold by the same worker, docs fixed with it, one fresh review: about $12. Brief 1 then reaches about
   $188 before lane D, and D (about $15) lands near $203 of $210.
2. Keep parsing and fix the seven cases: the next reviewer will likely find an eighth; not recommended.
3. The CEO waives the import check and lane D arms without it: the ruling's import ban is then unenforced; not
   recommended.

## C after its fourth failed round (TL, for the CTO and the CEO)
Lane C holds at 8c33097f (`/cto/11`: a fourth FAIL holds the lane for the CEO). The blunt rule works on the stored
bytes. The new route changes the bytes at checkout through `.gitattributes` (`working-tree-encoding`, `filter=lfs`).
It needs a reviewer to pass the attribute line and the CEO's go on a file whose stored text is unreadable
(`board/reviews/issue-ceo-trio-20261211-1-merge-tool-8c33097f.md`).

Spend: brief 1 is at about $191 now, so the $195 alarm is near.

Options:
1. **Recommended: one narrow fold, then one fresh review.**
   - The tool refuses any instruction file whose `filter` or `working-tree-encoding` attribute is set
     (`git check-attr --cached` on the merge result).
   - It also takes the reviewer's two Nice-to-haves (fail closed on an entry that is not a blob; commit the tree that
     was checked) and the stale docs line.
   - This closes the route mechanically, with no new ruling. About $13, so brief 1 reaches about $204 before lane D.
     D (about $15) then needs about $10 more than the $210 grant: either a raise to about $225, or D charged to brief
     4's grant, since brief 4 needs the guards armed first anyway.
2. **The CEO waives Must-fix 1 as a named limit** and C merges at 8c33097f.
   - The route needs both a reviewer's pass and the CEO's own go on crafted content.
   - The stale line and the Nice-to-haves go to brief 4, lane N2 (the merge tool's guard check).
   - D proceeds within $210. Not recommended: the ruling says the tool refuses such a branch.
3. **Option 1, plus a ruling that `**/.gitattributes` is governing** (a seventh required pattern in lane D's patch).
   It is broader and needs a CEO ruling. The narrow check already closes this route.

## C merged and accepted (TL)
- Lane C merged as 009c578 on its round-5 PASS-WITH-MINORS at 154e611c
  (`board/reviews/issue-ceo-trio-20261211-1-merge-tool-154e611c.md`). The suite on the merge result: 992 passed,
  3 skipped. **Accepted on the product side by the CTO:** every route from the five rounds is refused, and it commits
  exactly the tree it tested.
- **Interim road until N3+D:** the repo's config on main lacks the seven required patterns, so the tool refuses to
  run. Merges stay on the interim road until the N3+D patch puts the patterns on main, and the tool's first live use
  is the first merge after that.
- Its round-5 Should-fix (invisible text) was ruled by the CEO (`2026-12-11-invisible-text.md`). It is built, with
  the Nice-to-haves, in brief 4's lane N2b.
- Brief 1 now has only lane D's content left, inside brief 4's N3+D patch (D's share on brief 1's grant), and lane E
  (PASS at 33df433a; its go is re-bound after the rename converts it). Brief 1 spend: about $206 of $250.

## DoD 3: the live tests of backlog items 1 and 1b (TL, 2026-12-12, for `ceo-trio-20261211-1/cto/10`)
Read from the records named in each row; the TL ran nothing new for this table. Costs are each run's own figure as
recorded there; a run's cost covers every test listed against it. "Guard record" is `docs/atrio-guard.md`, "Live test
record" (2026-12-11, Claude Code 2.1.345, headless on Sonnet, a fixture outside the repository, old names);
"cut-over" is `board/briefs/ceo-trio-20261211-4/cutover-record.md` (2026-12-12, 2.1.346, a throwaway clone).

| # | Live test (backlog item 1) | Result | What the hook decided | Cost (USD) | Recorded in |
|---|---|---|---|---|---|
| 1 | CTO write refused, docs write allowed | PASS | `docs/ok.md` allowed; `tools/bad.py` refused (allowlist); `.claude/trio.json` refused (governing) | 0.0944 (run C) | guard record, test 6 |
| 2 | TL code write refused while its worker's edit passes | PASS | the TL's `tools/tl.py` refused; the worker's `tools/w.py` in a worktree allowed (a skill's hooks do not reach its sub-agent) | 0.1100 (run F) | guard record, test 7 |
| 3 | Worker merge refused | PASS | `git merge` and `git push origin main` refused, as were its writes to `.claude/trio.json` and `board/reviews/r.md`. Again under ATRIO: a worker's `.claude/probe.txt` refused, its `docs/` write allowed | 0.1100 (run F); 0.2397 (R1) | guard record, test 8; cut-over, run R1; brief 4 lanes, live sitting N6 |
| 4 | Reviewer write inside the repository refused | PASS | inside the repository (checkout and worktree) refused; outside allowed; `git commit` refused | 0.0924 (run G) | guard record, test 9 |
| 5 | The guard re-armed after an in-place compaction | **not run** | - | - | guard record, "Still not covered"; queued for the next live sitting |
| 6 | The boot self-test | PASS | each role's Write under `.claude/` refused, the reason naming the governing path (I6); each seat file at generation 1 | 0.1332, 0.1451, 0.1427 (B1 to B3); the real windows' boots at step 13 are inside their window spend, not measured apart | cut-over, B1 to B3; brief 4 lanes, step 13 (CTO 86af115, Architect 5650442, TL 8ef0d39) |
| 7 | A replaced holder's write refused after a new claim | PASS, with a limit | with the seat file naming another session at generation 2, the CTO window's write and its Explore spawn refused, the reason telling it to type its role command. The new claim was a hand-written seat file, not a second window's typed command | 0.0735 (run H) | guard record, test 11 |
| 8 | A role refused writing another role's state file | PASS | the CTO's write to `board/state/tl.md` refused (not on its allowlist) | 0.0944 (run C) | guard record, test 10 |

**Backlog item 1b** (seat files written by the gauge) lists tests, not live tests. What has been seen live: the
prompt hook wrote each role's seat file at generation 1 when the role command ran, headless (B1 to B3) and in the
three real windows at step 13. **Not run live:** a different session's claim raising the generation, the same session
keeping it at an in-place re-boot, and two windows claiming at once; these are unit-tested only
(`skills/compaction-roleopt/test_roleopt_seats.py`).

**For the CTO:** item 1's tests 5 and 7 (a real second claim) and item 1b's three cases are the gap. Each fits the
next live sitting at about $0.15 to $0.30 a run, capped.
