# Lanes of ceo-trio-20261211-4 (the ATRIO rename)

Written by the TL. Sources: the brief, the consult (`docs/consults/ceo-trio-20261211-4-1.md`, §3, §4, §6), the
order `board/decisions/2026-12-11-rename-before-arming.md` (`ceo-trio-20261211-4/cto/3`) and the casing rule
`board/decisions/2026-12-11-atrio-casing.md` (`/cto/4`). Grant $120, alarm $90. Spent before these lanes: the
lock-out live test (about $3 with its worker).

## Plan

Dollars are derived from the consult's token estimates at about $2 per million, plus one review per round. They are
plans, not caps: the grant is the cap.

| Lane | Content | Class | Worker | Est. P50 / P90 | Starts | Merges |
|---|---|---|---|---|---|---|
| N1 | the installer converges across two generations (old `skills/trio` + `<config>/ceo-trio/`, new `skills/atrio` + `<config>/atrio/`); tests on Windows and in WSL `ceo-trio-test` | high-assurance | Sonnet | $8 / $16 | now | before the cut-over |
| N2a | the name map as a file, the rename script, the name check (with the casing rule); the rename branch the script produces | CEO-gated output | Sonnet | $7 / $14 | now | the script and map before; its output at the cut-over, run again on the frozen head |
| N2b | the merge tool checks that the guard's script starts on the merge result (A9, backlog item 18) | high-assurance | Sonnet | $4 / $8 | after lane C merges | before the cut-over |
| N3 + D | one governing `.claude/**` patch under atrio names: N3's renames, the seat folder move, the settings variable; and lane D's content (arming, the nested and `.gitattributes` patterns, reviewer `no_merge`, the narrow live-test allow rule, the profile's test command, brief 3's allowlist change) | governing | Sonnet drafts, a fresh reviewer | $5 / $10 (D's share on brief 1) | after N2a's map is reviewed | applied in the CEO's first `/atrio` window |
| N4 | the docs: the migration and recovery page and the active docs (the Architect); the README draft for the CEO | docs; the README is the CEO's | the Architect | $4 / $7 | now, from the consult; names from N2a's map | with N2's output |
| N5 | the rehearsal in a fixture, end to end, and the cut-over runbook it proves | high-assurance | Sonnet | $6 / $12 | now (phase 1: the harness and the runbook draft); phase 2 when N1 and N2a have reviewed heads | before the cut-over (the runbook) |
| **Total** | | | | **$34 / $67**, within $120 | | |

## Challenges and order

- **N2 splits in two.** Its merge-tool check needs the merge tool, which is lane C of brief 1 and not merged yet.
  N2a does not wait for it.
- **N5 runs in two phases.** A rehearsal needs N1's installer and N2a's script. Phase 1 builds the fixture harness
  and drafts the runbook from the consult's §3, which do not wait. The worker reports to the TL before phase 2.
- **N3 and D wait for N2a's reviewed map,** so that the patch uses the reviewed names.
- **The order hazard with lane P of brief 2:** P's phase 1 (0376e28) edits `install.py` and `tools/test_install.py`,
  which N1 also changes. Whichever merges second rebases onto the first.
- **The rename script never writes `.claude/**`** to its branch (governing). It may emit those changes as a patch
  file for N3 to use.
- **Lane E** (`CLAUDE.md`, PASS at 33df433a) is converted by the script, and its go is re-bound at the cut-over.
- **Load on the desk:** every worker runs targeted tests while it builds, and the full suite once before its final
  push, each with a time limit.

## Lane state
- N1: merged 1258d00 on its round-2 PASS-WITH-MINORS at ebec5afb
  (`board/reviews/issue-ceo-trio-20261211-4-installer-ebec5afb.md`; round 1 at a21940f4). **Accepted on the product
  side by the CTO:** one command migrates and the same command undoes, probed old to new to old to new on real
  junctions and in WSL, with no byte lost.
- N1-tail: round 2's three Should-fixes and three Nice-to-haves, on `issue/ceo-trio-20261211-4-installer-tail`
  from 1258d00. It must merge before the freeze. The case of no skill link after a failed folder rename gets the
  migration page's recovery line, "run it again" (the Architect's).
- N1-tail: merged 5a0c1c3 on PASS-WITH-MINORS at a2a46a63; accepted by the CTO. **Finding (TL):** with both
  profile folders and a real folder at `skills/trio`, the hint still offers `--uninstall`/`--old-checkout`
  (`install.py:281-283`), and the `plan_install` docstring states the old order (`:258-259`). These are a message
  and a docstring with no data effect, so they are not a third round. They are for the CTO to rank.
- Lane P (brief 2) rebases onto N1 before it merges.
- Lock-out live test (brief 4's grant, $0.38, Claude Code 2.1.345): accepted by the CTO. From one folder up, no
  project hook runs, even when a project file is read by path. Inside the project, a local
  `{"disableAllHooks": true}` stops every hook. The result went to the Architect for "Locked out".
- **Named check for N3 + D's review (the CTO):** that local line is also an escape hatch. The armed role and
  sub-agent guards must refuse a write to `.claude/settings.local.json` at any depth (under `**/.claude/**`)
  through Write, Edit and the plain Bash forms (redirect, `tee`, `cp`, `mv`). It is judged against mistakes, not
  crafted inputs, per the CEO's guard bar.
- **Lock-out run 4** (accepted, `/cto/12`): from one folder up, a capped Write created a file inside the project.
  No hook fired, and there was no denial. The first road's repair step works. Test total: $0.48.
- **Named check for N3 + D's review** (`/cto/12`): **the allow rule cannot start an unguarded session that writes
  into the project.** The narrow live-test allow rule (`2026-12-11-live-test-approvals.md`) allows `claude -p` only
  when all of these hold:
  - `--max-budget-usd` is given;
  - the working folder is inside a scratch fixture, never the project or its parent;
  - the session has no write access into the project.
  If it cannot be drafted that tightly, the rule is dropped, and the CEO's prompt stays on every live run.
- N1-tail's Should-fix 2 and Nice-to-have 2 (docs) were closed by the Architect (fcef4aa). "Locked out" is written
  (fcef4aa). The lock-out drill is in N5's phase 2 (`/cto/11`).
- **More named checks for N3 + D's review:**
  - **The test command:** `skills tools` wherever the test command appears under `.claude/**` (`/cto/15`). The
    `CLAUDE.md` line rides the rename branch that the TL merges at step 6 (`/cto/16`).
  - **`.gitignore`:** it still ignores the seat folder under its new name, and the runbook stages by explicit path
    only (`/cto/17`, from N5's offline rehearsal).
- **One road per path class** (`/cto/16`): the governing branch `issue/ceo-trio-20261211-4-governing` holds
  governing paths only, and the governance window applies it. CEO-gated files go on the rename branch, which carries
  the script's output, lane E (33df433a) and `CLAUDE.md`'s test line. That branch gets one delta review and the CEO's
  go on its head, and the TL merges it at step 6.
- N2a: merged b3ae5bc on PASS-WITH-MINORS at ded847fe; accepted by the CTO. N2a-tail: df3a4e72, in review.
- N5 phase 2: the offline rehearsal passes on b3ae5bc (`issue/ceo-trio-20261211-4-rehearsal-2`, 66446e9). The live
  lock-out drill D1 to D4 (+D3b) runs with the default config in a fixture (`/cto/17`). L1 and L2 (skill pickup) are
  dropped: the answer is recorded live at the cut-over. The offline rehearsal runs again on the frozen head after
  N2a-tail, N2b and N3+D.
- **Rulings `/cto/17` to `/cto/20`:**
  - `/cto/17`: the live drill ran with the default config in a fixture, and L1/L2 were dropped.
  - `/cto/18`: lane N6. Guard logic stays in `tools/`, refusing plain shell writes to governing paths
    (`settings.local.json` for every caller); tests read a fixture config; the governing branch only wires hooks.
    **The live-test allow rule is dropped** (it cannot be bounded tightly enough: `/cto/12`), so the CEO's prompt stays
    on every live run. One live check (D1 plus a Bash redirect into `.claude`) follows N6's merge.
  - `/cto/19`: an agent marked write-only-outside-the-repo also gets the governing and CEO-gated classes for shell
    writes; no extra live-config test.
  - `/cto/20`: hand-written keep markers are removed; the map is the only way to keep text; a near-miss marker stops
    both tools. A third FAIL on N2a-tail holds it for the CEO.
- **State (TL):**
  - N6 merged a11ea75; N6-tail merging; one last micro-fold (Rename-Item, a delimiter regression).
  - N2a-tail merged a604e10; N2a-anchors at 19599c4.
  - N2b in review at 4edfe428. **The freeze waits for N2b,** since `main_only` is read only once it merges.
  - N3+D: FAIL at 80fc4a74 (a stale generated commit; the runbook armed before `ATRIO_PY` existed). It is rebuilt on
    main after N6-tail, and N5 fixes the runbook.
- N2b's scope (`/cto/10`, `2026-12-11-invisible-text.md`):
  - the guard-starts check (A9);
  - refusal of Unicode Cf, Co, Cn and Cs in every CEO-gated, governing and instruction file of the result, with a
    test per category;
  - refusal of any branch that touches `board/**`, which is main-only;
  - lane C's round-5 Nice-to-haves.
- N2a: phase 1 at 03575e3 (859 passed; the name check is dormant until `skills/atrio/SKILL.md` is tracked). The
  trial is at 6d7c54c on `issue/ceo-trio-20261211-4-rename-trial`: 8 renames and 28 edits, plus 11 `.claude/**`
  files in `n2a-claude.patch`. With the patch applied the suite gives 860 with the name check live. Next: the check
  also flags upper-case ATRIO in identifier positions. After N1 merges: rebase, `rename:keep` markers on N1's
  old-generation literals, a fresh trial, then ONE review of phase 1.
- N5: phase 1 at e46fb97 (the harness, 18 tests; the runbook draft per `/cto/8`: the `/trio` governance window
  runs the patch, the installer, the remote and the arming; then `/atrio`, `/reload-skills` or a fresh window,
  decided by the rehearsal). Phase 2 waits for N1 and N2a to have reviewed heads.
- N2b: waits for lane C.
- N3 + D: waits for N2a's reviewed map. The draft patch `n2a-claude.patch` is its starting point.
- N4: the Architect (`docs/consults/ceo-trio-20261211-4-n4.md`); the trial is sent for the docs read.

## Answered
- **Variable names** (`/cto/6`): environment variables keep the upper-case shell convention, so `ATRIO_PY` stands.
  The name check allows upper case only as an environment variable's `ATRIO_` prefix. The plan was accepted the same
  day ($34 at P50, $67 at P90, on $120).

## N4 (the Architect, `ceo-trio-20261211-4/architect/1`)
- Its plan is `docs/consults/ceo-trio-20261211-4-n4.md` (a0d0d2a). The migration page is drafted on main as
  `docs/migrating-to-atrio.md` and marked planned. The README draft is `docs/readme-atrio-draft.md`, for the CTO and
  the CEO. There is no docs branch: N2a's script converts the active docs, and the Architect sends fixes as map
  changes.
- Its estimate is $10 at P50 and $18 at P90, up from $4 to $7, since it runs in the Architect's own window. The plan's
  total becomes $40 at P50 and $78 at P90, within $120.
- For N5's runbook: after the rename merges, `/atrio` exists only once the installer has run, so the installer runs
  before the CEO's `/atrio` window.

## Held at the cap (TL, `/cto/23`)
The CTO measured brief 4 at about $217 of $220. Every agent is stopped at its pushed head. Nothing runs.
| Lane | Branch | Held head | State | Still needs |
|---|---|---|---|---|
| N6-fix | `issue/ceo-trio-20261211-4-guard-fix` | ac83a78 | Rename-Item, delimiter regression, here-doc shell reading and doc nits done, rebased on main; full suite not run after the rebase. The claude-start rule (`/cto/22`) is NOT started. | the claude-start rule; one suite; review (shared with N2a-anchors) |
| N2a-anchors | `issue/ceo-trio-20261211-4-rename-anchors` | 19599c4 | done, 1455 passed | review (shared with N6-fix) |
| N2b | `issue/ceo-trio-20261211-4-merge-checks` | 4edfe428 | done, 1241 passed; its reviewer was stopped before a verdict | a fresh review |
| N3+D | `-governing-3` / `-governing-tests-2` | 19d0678 / be6086c | rebuilt on 0b3d6bd; governing test file 388 passed on the composed tree; full suite and name check not run | the composed-tree suite; a fresh review |
| N5 | `issue/ceo-trio-20261211-4-rehearsal-2` | ba23785 | runbook and harness current; P1-P3 planned, not run | the live sitting; the final offline rehearsal; its lane review |
| Lane P (brief 2) | `issue/ceo-trio-20261211-2-persistence` | 0376e28 | parked | its live calls; a rebase; a review |
Then the cut-over: the freeze, the rename run, the delta review, the merge, and the governance window.

## Since the hold (TL)
- N2a-anchors: merged 82b82b2 (1507 passed, 4 skipped), accepted by the CTO. Its Should fix 1 (a keep entry whose
  files are all absent is skipped) rides N6-fix's next review as a small commit.
- N6-fix: FAIL at 47a974eb (`timeout` hides a claude start). Folding under `/cto/27`: close the class (any word
  `claude` is a start; git push read the same way).
- N2b: FAIL at 4edfe428; folded at 9544824c (main-window probe, the Cc rule `/cto/25`); round-2 review running.
- README: ready at 775a81c; v2.2 shown until the cut-over (the CTO), then its scoped review.
- 17:50 (TL): README merged 3dbda7f (live; 1504 passed). N2b PASS-WITH-MINORS at 9544824c; merging (suite about 45 min).
  N2b-tail (`/cto/30`): the main-window probe for Write, Read and Agent; the docs' quoted hook-command form is
  parsed or refused; the character rule becomes an ALLOWLIST (printable ASCII, TAB, LF, CR before LF, plus § … ≠ →)
  read from the governing config's `allowed_text`, with a built-in default of the same set; a branch changing
  `allowed_text` is refused like any governing change (named test); the rename's output is scanned. N3+D folds the
  `allowed_text` key into `-governing-3` before its review. The rename follow-up (`-rename-absent`, 66ba9ec) is in its
  suite. N5 stage 2 is rehearsed on `-rehearsal-3` c8daf52 (stub installer). Still to do: the final rehearsal must use
  main's real install.py, and step 12 must say every window in the checkout is closed first (Windows refuses the
  rename otherwise).
- 20:00 (TL), held for the CEO's raise answer (`/cto/34`, `/cto/35`); nothing is running:
  - N6-fix: 1af90b9 (raw lowercase `claude` match, 1890 passed). Two FAILs so far (47a974eb, 2bf67445); a third holds
    the lane for the CEO. Review held.
  - N2b-tail: 94ad60c (the fold of `...-merge-checks-tail-a27e5db9.md` FAIL, plus the rename-proof test). Review held.
    Note for its reviewer: the renamed-tree tests read tracked files, so the rename output must be staged or committed.
  - N3+D: `-governing-3` 9436e34 (the four-line fold of `...-governing-3-0b2cd9f8.md` FAIL; 442 passed composed;
    0 characters outside the set) plus `-governing-tests-2` f9776bf. Two FAILs so far. Review held. On PASS the tests
    branch merges to main BEFORE the freeze.
  - N5: `-rehearsal-3` c8daf52. Still to do: step 12's holder list (VS Code, terminals, Explorer, every role window);
    the final rehearsal with main's real install.py; the live-probe prep for P1-P3 (the TL runs them).
- 22:40 (TL), the CEO's split (`/cto/38`):
  - **Tonight:** the live sitting once N6-fix is merged. The TL runs each capped run, announced to the CTO, and the
    CEO approves each prompt.
  - **Overnight, without the CEO:** the N2b-tail merge, the final rehearsal with main's real install.py, N5's
    Sonnet review, then the freeze, with the rename branch built, its suite and the mechanical delta check. Its head
    and the CEO-gated diffs go to the CTO for the CEO's review pack.
  - **Tomorrow morning:** the cut-over with the CEO.
  - **Throughout:** at most two agents; the CTO holds the raise authority (`/cto/37`).
  - **State now:** N3+D PASS-WITH-MINORS at 9436e34a (`...-governing-3-9436e34a.md`), and the tests branch f9776bf5
    is merging to main. N6-fix round 3 (1af90b9) and N2b-tail round 2 (94ad60c) are in review.
- **Post-cut-over items (TL):**
  - N6-fix Should 1 (`...-guard-fix-1af90b95.md`): the scratch check accepts a `cd` into a folder that does not
    exist. Until fixed, the TL writes every live-test line with `&&` after the `cd`, never `;`.
  - N6-fix Nice 1-5.
  - -rename-absent Nice 1-2.
  - The CTO skill's live-run relay (N3+D round 3, Nice 2).
  - N2b-tail round 2 (`...-merge-checks-tail-94ad60cf.md`): Should 1 (probe the role entry with every tool), Should 2
    (a hook script with no `role`/`subagent` word is not probed), Nice 1-4.
- 02:40 (TL), the rename branch's delta check: the first check at 12ad74f5 recorded FAIL, on an expectation the TL's
  brief got wrong (that the script's `.claude` patch equals 9436e34a, which is the rename plus lane D's content plus the
  arming, reviewed in N3+D). Every branch piece was equal. That record is kept as `...-rename-12ad74f5-check1.md`. Per
  `/cto/41` a FAIL is not argued away: a fresh check with the corrected expectation is running, and its verdict
  becomes `...-rename-12ad74f5.md`. The miss in the brief is the TL's.
- 03:00 (TL), the live sitting (`/cto/43`), Claude Code 2.1.346, Sonnet, scratch fixtures, $1.00 in caps:
  - P1 PASS: a skill frontmatter hook with the patch's alternation matcher fires on Bash and Write, not on Read.
  - P2 PASS: a hook that cannot start, with `onFailure: block`, blocks the Write.
  - P3, an observation: a mid-session env edit reaches Bash at once, but hooks one call late. This bears out the
    always-reopen at step 5c.
  - N6 PASS: the guard at 1af90b95, armed on every call, allows a worker's docs write and a commit with a
    "Co-Authored-By: Claude" trailer, and refuses `.claude/probe.txt` and `echo x > .claude/x`.
  - Lane P's live calls stay parked. The cut-over is in the morning, from runbook step 1 (Go 1 at 12ad74f5, Go 2 at
    9436e34a).
- 03:25 (TL), step 4 of the cut-over: main's code is frozen at 57f7def, with no non-board change since. The rename
  branch is 12ad74f5 (Go 1). The quiet point was met at 03:14 (`git worktree list` shows only the checkout). This file
  keeps the old names as a record; the rename map converts nothing in `board/`. Live paths after the cut-over:
  `skills/atrio`, `.claude/atrio.json`, `tools/atrio_guard.py`, `docs/atrio-guard.md`, `/atrio-*`.
- 2026-12-12 (TL, after the cut-over), N5 lands as the record: re-cut as `-rehearsal-7` and folded at 0d4937d,
  PASS-WITH-MINORS (`board/reviews/issue-ceo-trio-20261211-4-rehearsal-7-0d4937d1.md`) after a FAIL at b21c66a7 on
  the name check. One review only (`-4/cto/49`). Findings left for the CTO to rank:
  - its Nice 1 to 3 (the runbook's step 6 config name, `--boot-role`'s inherited environment, whole-file name-map
    exemptions);
  - the reviewer's `cd` slip (its scratch folder was not made, so a staging step ran in the main checkout; undone,
    nothing committed). Same root as N6-fix Should 1 above: a failed `cd` lets the rest of a `;` line run where it
    stands. Every brief now says "`&&` after every `cd`".
- 2026-12-12 04:14 (TL), cut-over step 13: the TL window booted as `/atrio-tl`. Its seat file names it at generation
  1; a Write to `.claude/guard-probe.txt` was refused with "atrio guard: .claude/guard-probe.txt is a governing path:
  it changes only in an /atrio window the CEO opens (I6)"; reconciled (only the checkout in `git worktree list`, no
  sub-agent running); checked in with the CTO and the Architect (`seat/tl/1`).
- 2026-12-12 (TL): N5 landed as the record through `tools/merge.py`, its first run outside its tests: merge commit
  4fd5198 of `-rehearsal-7` at 0d4937d; its required check, `2387 passed, 3 skipped in 820.50s`; the main checkout
  advanced by the tool. The worktree is removed.
