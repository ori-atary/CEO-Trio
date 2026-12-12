# CTO state

Written only by the CTO, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path, and never another project's internals.

Last event covered: 2026-12-12, 04:13 local. The new CTO window booted as `/atrio-cto` at cut-over step 13: seat
generation 1 names it, and the guard refused a `.claude/` write naming the governing path. Reconciled against
`board/briefs/ceo-trio-20261211-4/cutover-record.md`: steps 5b to 11 passed, guards armed at 393f487, the checkout
now lives in the new folder. The Architect and TL windows were not listed at 04:13, so no check-in went out. The old
folder still holds one file recreated at 04:09 (a Git app's config), harmless; stage 2's to clear.

## Decisions and where each is recorded (`board/decisions/`)
- Earlier ones stand: v2.1 publish, roadmap and vision, vision gaps, public adoption, the guard review bar, the board
  contract and kit, v2.2, nested governing files, instruction files, the import check, `.gitattributes` governing.
- Hidden text (`2026-12-11-invisible-text.md`): an allowlist of characters (printable ASCII, TAB, LF, CR before LF,
  § … ≠ →) in gated, governing and instruction files, read from the base config's `allowed_text`.
- Live tests: the CEO approves each one (`...-live-test-approvals.md`). The guard decides who may start Claude
  (`...-guard-claude-starts.md`): workers and reviewers never; the TL only in the capped fixture form (lowercase raw
  match). The TL's live session is contained by announce-and-approve, a named limit.
- ATRIO: the rebrand, rename before arming, casing (ATRIO for the brand, atrio for identifiers, `ATRIO_` environment
  variables), the README live before the cut-over, the GitHub repo `ori-atary/atrio`, the folder moved at stage 2.
- **The CEO's gos for the cut-over (2026-12-12):** Go 1 `2026-12-12-go-atrio-rename.md` (rename branch at 12ad74f5,
  lane E re-bound); Go 2 `2026-12-12-go-atrio-governing.md` (`-governing-3` at 9436e34a).
- Grants: brief 1 is $250. Brief 4 is $500, and the CTO may raise it until the cut-over ends
  (`2026-12-11-cto-raises-brief-4.md`): tell the CEO past $550 or at a third non-converging FAIL.

## Work in flight (brief ids)
- **`ceo-trio-20261211-4` (ATRIO rename, about $455 at 02:15).** Gate: G1 to G5, G7 and G8 met; G6's WSL half
  waived for this cut-over (brief 4's last section). The live sitting is done (all four as expected, $1.00; hooks see
  a mid-session env edit one call late). After the cut-over: accept on the runbook's step 11 and 13 evidence, close
  the brief with §13's close fields, and write a retro (backlog item 23) with the measured numbers.
- **`ceo-trio-20261211-1` ($250, about $206):** D's content is inside the governing patch. Close it with brief 4.
- **`ceo-trio-20261211-2` ($200):** G, I and I-tail merged. P is parked at its WIP head, and its live calls go to a
  later sitting (it sets the gauge's real capacity, 650k on this machine, not the assumed 967k). T, R and V come next,
  under ATRIO. V now carries the full rehearsal in WSL.
- **After the cut-over:** tell the Taffine and Mayassist CTOs about the rename. Start the private item's discovery. Run
  the post-cut-over list in brief 4's lane file (guard minors, `cd ... &&` live-run fix, Nice items). Lift the freeze
  for docs: the Architect holds harness facts to add.
- **CEO pages:** the status page https://claude.ai/artifact/Dk3FGkdxECWzAWR3qLGw4S and the review pack
  https://claude.ai/artifact/V9HditXqmfneL7sr2g1KuQ. Refresh the status page at big moments.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- Brief 4: `-4/cto/1` to `/48` sent (`/46`, the docs freeze lifted, acked; `/47` never delivered, void: the stage 2
  window had closed; `/48`, the stage 2 record at a8b4983, no reply asked); the TL's `-4/tl/1` to `/53` and the
  Architect's `/architect/11` and the TL's `/tl/56` (runbook review FAIL at b21c66a7, re-cut as `-rehearsal-7`)
  handled. `/49` sent 04:41 (raise to $520 and the one-review stop rule), awaiting ack. Next CTO id: `-4/cto/50`.
- **Brief 4 accepted** 05:12 (ee8e41c: "Accepted" section with close fields, `retro.md`); `-4/tl/57` handled. Its
  findings are backlog items 25 to 27. One governing lesson goes to the CEO: a CEO-opened window writes its own
  record before it closes.
- **Brief 1 held open** (`ceo-trio-20261211-1/cto/11`, d477a27, acked): DoD 3 lacks test 5 (re-arm after in-place
  compaction) and test 7 with a real second claim. Both go on the next live sitting (~$0.60). **If this window
  re-boots in place first:** at boot, note the guard's refusal and that `cto.json` still shows generation 1, and send
  both to the TL for brief 1's `lanes.md`; that meets test 5. Next brief 1 id: `/cto/12`.
- With item 24's decision, the CEO also gets a README wording: "Establish your first Trio" and the "Available" tick
  for tool-call guards overstate what `/atrio` installs elsewhere (`-2/architect/5`, acked; `docs/adopting.md` is
  already plain at bbdec94).
- CEO page refreshed 06:00 (version 1797046910-0034): retitled "ATRIO status", the three decisions with
  recommendations, money, risks.
- Brief 2: CTO ids `/1` to `/4` (old scheme), then `ceo-trio-20261211-2/cto/5` sent 04:57 (lane T starts, scope in the
  brief's last section at ffa9641), acked. `/6` (A12 ruling, 6c2bc59) acked by the TL; `/7` (the Architect: plugin
  road in A12 by about 14:00) awaiting ack. The TL's `/tl/26` and the Architect's `/architect/2` handled. Next:
  `-2/cto/8`. Brief 2 measured at most about $62 of $200.
- Lane T: review FAIL at 7b3b7da1 (`/tl/28`); `-2/cto/8` (06:10, acaac41) approved one fold plus one fresh review,
  estimate $30, alarm $35, stop after this round if not PASS. Lane T measured ~$17-20 at 06:07; brief 2 ~$85. Next:
  `-2/cto/9`.
- **Lane T stopped** (`/tl/30`): round 2 FAIL at c6bf79fa, two lock-out Must-fixes left. The TL is challenging options
  A (round 3), B (allowlist of canonical hook text, its lean), C (SKILL.md with no hook, check parked) with the
  Architect (`/tl/29`). **Ruled C** (`-2/cto/9`, 06:44, d2ae2b0; both recommended it, consult `-2-29`): SKILL.md
  lands without hooks, the check parked at c6bf79fa, B goes into item 24's brief. Estimate $38, alarm $42. When the
  TL names the reviewed head: ask the CEO for the go on `skills/atrio/SKILL.md` bound to it, and record it in
  `board/decisions/` before clearing the merge. C's first review FAILed at 62f60b86 (`/tl/32`: mode A would strip
  existing guard hooks). `-2/cto/10` (07:05, bda64da): never strip or overwrite existing hooks or settings; no new
  guard hook until item 24; gauge hooks stay. One text-only fold plus review, estimate $44, alarm $48; another FAIL
  parks lane T until item 24. FAIL again at 6a0f5854 on one false phrase (`/tl/33`). `-2/cto/11` (07:13, aad6ff7):
  waiver refused; the park rule overruled once (converging); one-phrase fold plus Should 1, delta-only review, ~$3,
  estimate $47. Final: not PASS → park, no exception. Next: `-2/cto/12`.
- **For the CEO's morning summary (keep to 3 decisions, merge the rest):** the M1 `/atrio` window, which also writes
  the VS Code panel's machine settings (`2026-12-12-vscode-panel-roles.md`: bypass in the panel, the Architect
  first); lane T's go on `skills/atrio/SKILL.md`; the live sitting for P and V; item 24's road: the Architect's
  three-road table in A12 (c0d683d), recommendation "the plugin is the carrier, not the home" (a tracked copy per
  project, armed by `/atrio` in the CEO's window; the installer or a plugin delivers the files). `/architect/3`
  handled and acked; `/7` acked.
- 04:50: the Taffine and Maya CTOs told of the rename (FYI, no reply asked); both projects' hooks use none of the
  renamed paths (checked read-only).
- **The CEO is away until about 15:00 (2026-12-12).** Overnight plan told to the CEO: land the runbook record; accept
  and close briefs 4 and 1, write the retro; brief 2 lane T built up to review (CEO-gated merge waits for the go); no
  live runs (P and V wait for the CEO's approval); refresh the status page before morning. Morning asks: the M1
  `/atrio` window, lane T's go, the live sitting for P and V.
- Measuring the new TL window: `measure_session.py` in this window's scratchpad (key folder, session id); the old
  script covers the old TL window. Brief 4 at 04:40: about $484.
- `seat/architect/1` and `seat/tl/1` (both booted at step 13, generation 1): handled 04:20.

## Messages drafted, not sent

## Files outside the repo
- The private CEO item's record is in the installation folder's private area, and never enters this repository.
- Measuring script: `measure-spend.py` in the installation folder's private area. Run it with <PY> -I, passing the TL
  session's transcript folder. It counts distinct assistant message ids since 05:45 UTC on 2026-12-11 times the
  per-call price and apportions the TL window by sub-agent share. Approximate.

## Honest misses
- 2026-12-12, 07:19: I wrote ruling times from memory, up to 34 minutes off (and 08:10 on the CEO's page at 07:19).
  Corrected forward in briefs 1, 2 and 4 and the retro; fixed on the page. Read the clock before writing any time.
- 2026-12-12, 06:45: my option C ruling said "every hook unavailable" and not "keep every existing hook"; as written
  it let `/atrio` strip this repository's armed guards. The review caught it. A ruling that removes a mechanism
  states what must be kept.
- 2026-12-12, 04:15: I ran a placeholder command that passed `-` to the interpreter with a heredoc, the TL's recorded
  miss repeated. It fell into an interactive loop and wrote about 353 MB in two minutes; stopped, output deleted, no
  process left. Never pass `-` to the interpreter; never run a placeholder command.
- I set the review bar for the one-time rename script to security level: about $63 of reviews for little value.
  Review depth now matches risk.
- I accepted the TL's self-reported spend; it ran about 40% low. I now measure before every review or fold.

## Lessons
- Close the class, not the form: allowlists and raw matches over growing deny-lists.
- Raise the budget question before the cap, not at it.
- A FAIL on record is re-run with a corrected brief, never argued into a PASS.
- Every scripted edit asserts that its pattern matched once.

## Local procedures
- Spend: run the measuring script before any review or fold; approximate, so say so.
- Shared checkout: commit only own paths, then `git pull --rebase --autostash` and push; verify with `git fetch`.
- A go record carries `branch:` and `head:` in its front matter.
- Time: run `date` before writing any time into a record, a message or the CEO's page; never from memory.
- Message ids: every consequential message carries a numbered id from this file, never a placeholder.
- **14:45, the CEO back: "i accept all decisions".** Recorded: lane T's go (a198f35, paths unquoted at e18bf3d after
  the merge tool refused the quoted form), the guard-delivery road (item 24), and the CEO's four directions
  (`2026-12-12-tokens-and-org-shape.md`; items 29 to 32). `-2/cto/12` sent (merge lane T; the sitting list), acked;
  the list is in brief 2's `lanes.md` (e8d13c6): 12 runs, $12.80 in caps, put to the CEO for one approval.
  Token measuring: `measure_tokens.py` in this window's scratchpad.
- **Lane T landed** 15:18 check: e9bb4ee through the merge tool (2387 passed), after one run lost to a moved base
  (item 22 raised to P1). Its product acceptance waits for live checks T1 and T2 at the sitting. Next for the CEO:
  type `/atrio` in a new window here (M1).
- **15:50, the CEO: "yes i approve all"** (7ac4f34): the 12-run sitting, the role canon and private library, the
  order (M1 audit, then the revision designed by the Architect, then item 24). `-2/cto/13` to the TL (sitting go;
  hold main during the audit). The Architect holds main too; **after the audit:** lift both holds, send the
  Architect the consult ask on items 30 to 32 (tokens, central and buffered). The role windows stay open during the
  audit; if it changes their skills, each role re-types its command after. Next: `-2/cto/14`.
- **Lane T's go (done; kept for the procedure):** the CEO's words, then `board/decisions/2026-12-12-go-atrio-skill-lane-t.md`
  with `branch: issue/ceo-trio-20261211-2-atrio-skill-c`, `head: bcd59de3f56f493e926341bd7bb80637a7c697fa`,
  paths `[skills/atrio/SKILL.md]`; then tell the TL to merge through `tools/merge.py`. Merge it before the M1 `/atrio`
  window, so the audit runs on the new skill.
- The gauge assumes 967k until lane P lands; this window is 650k. Hand over by about 390k tokens.

## Checklist
- [x] Boot as `/atrio-cto` at step 13: seat claimed, guard refusal names the governing path (04:13).
- [ ] Check in with the Architect and the TL once their windows are listed.
- [ ] Accept brief 4 on the runbook's evidence; close briefs 1 and 4; write the retro.
- [ ] Brief 2: T, R and V (with WSL), then its acceptance report and publication recommendation.
- [ ] M1: a clean `/atrio` audit here; then the flagships, one at a time.
- [ ] The private item's discovery and revised recommendation.
