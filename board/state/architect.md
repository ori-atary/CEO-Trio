# Architect state

Written only by the Architect, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- 2026-12-11: findings A1 to A3 from the first boot, ruled by the CTO and folded into backlog items 9, 3 and 4
  (`board/BACKLOG.md`).
- 2026-12-11: the answer to the TL's consult `ceo-trio-20261211-1/3`, all seven questions:
  `docs/consults/ceo-trio-20261211-1-3.md`. It is advice; the TL decides inside its brief.
- 2026-12-11: findings A4 to A6 from that answer, accepted by the CTO as advised: scope message
  `ceo-trio-20261211-1/4` in the brief. The `CLAUDE.md` line of A6 waits for the CEO's go.
- 2026-12-11: lane 0 merged (the CEO's two additions to the standard). No doc under `docs/` restates that text, so
  none needed a fix. Its go record names the branch and the last commit that touched the standard, as §7 of the
  consult answer asks.

- 2026-12-11: the answer to consult `ceo-trio-20261211-1/6` (where the path module strips a worktree prefix):
  `docs/consults/ceo-trio-20261211-1-6.md`. The TL adopted it with both riders.
- 2026-12-11: lane B merged. `docs/seat-files.md` (written in the lane) was read against the merged gauge and is
  true; one consequence was added to it (only a typed prompt claims). Lane B's live-test facts are in
  `docs/harness-facts.md`.
- 2026-12-11: backlog item 10 done: `docs/standard-vs-readme.md` lists eight gaps between the README (the CEO's
  vision) and the standard, five of them for the CEO to decide. The CTO carries them to the CEO.
- 2026-12-11: finding A7 accepted by the CTO: item 9 became a page under `docs/`, written as `docs/adopting.md`.
  The CTO takes gaps 1 to 3 of item 10 to the CEO now; gap 4 waits for item 7's brief; the rest stand as advised.
- 2026-12-11: brief `ceo-trio-20261211-2` (public adoption readiness) read, with the CEO's own brief beside it. The
  standard is frozen: a contradiction or defect found in it goes to the CTO as one page with a recommendation.
  Supported platforms: Windows 11, and Linux in WSL. The guard review bar is recorded in
  `board/decisions/2026-12-11-guard-review-bar.md`: a bypass that needs a crafted input is a named limit, not a
  Must-fix.
- 2026-12-11: the README was compared again after the CEO's rewrite; `docs/standard-vs-readme.md`, "Rulings".
- 2026-12-11: view on the draft board contract for the CTO, consult `ceo-trio-20261211-3/2`:
  `docs/consults/ceo-trio-20261211-3-2.md`. The CEO decides the standard's text.
- 2026-12-11: view on whether the path design is complete, consult `ceo-trio-20261211-1/20`:
  `docs/consults/ceo-trio-20261211-1-20.md`. Four ways a name's effect differs from its text; three still open.
- 2026-12-11: the standard is v2.2. Its new §13, the board contract, binds this seat from now, ahead of the role
  skill's older text (see "Local procedures").

- 2026-12-11: lane A3 merged (`b6ead8d`, the guards' follow-up). `docs/trio-guard.md` read against the code and
  true; one limit added (a reviewer is not refused the merge tool: no `no_merge` in its config entry, for lane D).
- 2026-12-11: the CEO's instruction-file ruling (`board/decisions/2026-12-11-instruction-files.md`) recorded as a
  forward line in consult `/20`. It is not on `main` yet: it lands with lane C and lane D's patch.
- 2026-12-11: the CEO's ruling that `.gitattributes` is governing
  (`board/decisions/2026-12-11-gitattributes-governing.md`) recorded as a forward line in consult `/20`, with two
  scratch tests of what the merge tool's attribute check sees. Not on `main` yet either.

## Work in flight (agent task ids, brief ids)
- `ceo-trio-20261211-1`: merged so far: lanes 0, B, F, A1, A2, A3. Lane C (merge tool) failed its fourth review
  (a checkout attribute changes an instruction file) and is folding on the CEO's ruling, then one fresh review; a
  fifth FAIL holds it for the CEO. Then lane D (arming, in the CEO's `/trio` window); lane E after D. When C
  merges: read `docs/merge-tool.md` against the code, and add forward lines to consults `/3` and `/20`.
- `ceo-trio-20261211-2`: lane I (installer) and its tail are merged; `docs/adopting.md` is up to date at `7b991e2`
  and records 830 passed at `e5ba066`. Lane G is merged (`5fb3000`): `docs/seat-files.md` and
  `docs/gauge-failures.md` were read against the merged gauge and are true. Consult `/tl/24` (lane P,
  persistence) is answered in
  `docs/consults/ceo-trio-20261211-2-24.md`; lane P's live results come to me for `docs/harness-facts.md`.
  Still expected: a consult on `/trio`'s setup report (lane T).
- `ceo-trio-20261211-4` (the ATRIO rename): consult `/cto/1` answered in
  `docs/consults/ceo-trio-20261211-4-1.md`, adopted whole by the CTO (`/cto/2`). Since then: the GitHub
  repository is renamed `atrio` (done early); the CEO ruled rename before arming, so the cut-over has no disarm
  and the guards are armed once under the new names; the casing rule is "ATRIO" for the brand and "atrio" for
  technical names. All three are forward lines in the consult.
  **Lane N4 is mine,** plan in `docs/consults/ceo-trio-20261211-4-n4.md`:
  1. the migration and recovery page, `docs/migrating-to-atrio.md`: drafted, marked planned; to be read against
     lane N1's installer and lane N5's runbook when they land;
  2. the active docs: converted by lane N2a's script; I read its output over `docs/**` when its branch has a
     head and send fixes back as changes to the map (the TL sends me the map's path);
  3. the README: a draft in `docs/readme-atrio-draft.md` for the CTO to take to the CEO. Never `README.md`
     itself. In the CEO's voice, no em dashes, the positioning line, "Created by Ori Atary", "formerly
     CEO-Trio". Drafted; its change list is in the plan file; sent to the CTO for the CEO.
  At the cut-over this seat hands over to a new window and boots as `/atrio-architect`.
- Findings in `docs/architect-findings.md`: A8 (idle compaction) is ranked into backlog item 16 as recommended.
  A9 (an armed guard can lock the whole project) is backlog item 18, P0, and gates lane D: I write the "Locked
  out" section of `docs/trio-guard.md` once the TL's live test reports (a window opened one folder up is free of
  the project's hooks). If the test shows the opposite, tell the CTO before writing anything. The first test gave
  no answer for the outside window (stuck on a permission prompt); the run has resumed and the CEO approves its
  prompt. What the docs say meanwhile is in `docs/harness-facts.md` and in A9's dated line. A10 (the standard
  ties role names to a folder name) is item 19, P2.
- No sub-agents running.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- `ceo-trio-20261211-1/3` (the TL's consult): answered by file and acked.
- `ceo-trio-20261211-1/6` (the worktree strip): answered by file and acked.
- `ceo-trio-20261211-2/2` (profile, capacity, failures, installer): answered by file and acked.
- `ceo-trio-20261211-3/2` (the board contract, from the CTO): answered by file and acked.
- `ceo-trio-20261211-1/20` (is the path design complete, from the TL for the CTO): answered by file and acked.
- `ceo-trio-20261211-4/cto/1` (the rename's discovery and migration design): answered by file and acked.
- `ceo-trio-20261211-4/cto/2` (the CTO adopts the answer; A9 and A10 ranked): acked.
- `ceo-trio-20261211-2/tl/24` (how to verify persistence, lane P): answered by file and acked.
- The CTO's check-in and its rulings on A1 to A3 (no ids; not consequential messages).

## Messages drafted, not sent

## Files outside the repo

## Honest misses
- 2026-12-11: consult `ceo-trio-20261211-1/3` §7 gave an algorithm that a merge commit bypasses; lane C's reviewer
  found it. Corrected forward in that file.
- 2026-12-11: consult `ceo-trio-20261211-1/6` rested on "a tree holds no worktrees". That is false in the main
  checkout, and it cost lane A1 a failed round. I had offered `.worktrees/**` as governing only as an option.

## Lessons
- An algorithm over commits must say what shape of history it accepts. "The last commit that touches X" means
  nothing once a merge commit is in the range; say "one line of commits, or refuse".
- Before calling a path rule safe, ask what a merge writes on disk, not what the name says: the file system's
  reading of the name, the entry's mode, what untracked content is already there, and what git itself interprets.
- A premise about git goes into a scratch repository before it goes into advice. It takes a minute.
- A docs agent reads pages through an extracting fetch, so its quotes are not byte-exact. Cite the page and the
  section and paraphrase; never present such a quote as the page's own words.

## Local procedures
- STANDARD §13, since v2.2:
  - A finding of mine goes into my own file, `docs/architect-findings.md` (created at the first one), and I point
    the CTO to it. I no longer write `board/BACKLOG.md`, though the role skill still says to.
  - A consult answer is a record: after it is sent it gains dated forward lines and is not rewritten.
  - A consequential message of my own carries `<brief-id>/architect/<n>`.
- No seat file exists in this checkout until lane D arms the gauge's hook here, so fencing is a check of the session
  list, and it is weaker than the standard intends. Say so in each check-in until then.
- A window compacted while idle runs nothing until a prompt arrives; a peer's message counts. So after my own
  re-boot, the one-line check-in to the CTO and the TL also wakes them if they sit compacted.
- An idle compaction comes with no hand-over (finding A8). So this file is brought up to date whenever a piece of
  work ends and a wait begins, not only at the gauge's 60 % line.
- A small check of a language or OS behaviour (a lock, a replace, a path match) is run inline with the interpreter
  from the installation profile, with no file written. Its result goes into the advice, labelled "tested".

## Checklist
- [x] The TL's seat-file consult answered.
- [x] The TL's record-format consult answered.
- [ ] After each merge of the brief: move that lane's part of the consult answer into the tool's own doc under
      `docs/`, fix what the merge made untrue, and move each settled open question in `docs/harness-facts.md` into
      the facts table with its test and the Claude Code version.
- [x] Backlog item 9: `docs/adopting.md` (install, status, layout). A7 was accepted by the CTO.
- [ ] Keep `docs/adopting.md`'s status table true after each merge: the guards, the merge tool, the test count.
      Done for lane A1 (the path-class module, `1b0d3e0`): `docs/path-classes.md` read against the code and true.
      Done for lane A2 (the guards, `5f95295`): `docs/trio-guard.md` read against the code; two limits from its
      review added; its live-test facts moved into `docs/harness-facts.md`. Suite on `main`: 499 passed.
      Done for lane A3 (`b6ead8d`) and lane I (`7e15adb`, `26a229c`): `docs/adopting.md` records 783 passed at
      `7b991e2`, and the installer has its status row.
- [x] The CEO's rulings on gaps 1 to 3 recorded in `docs/standard-vs-readme.md` ("Rulings").
- [x] Gap 3 closed (lane F merged at `bd057c9`); gaps 4 and 7 closed by the CEO's README rewrite (`bf8661f`).
- [ ] Close gaps 1 and 2 once the README's text changes; they belong in lane R's draft of brief
      `ceo-trio-20261211-2`, which the CEO approves.
- [ ] The live-test rows of `docs/harness-facts.md` re-run on the installed Claude Code version (raise with the CTO
      when the lanes' live tests run, since they can carry it).
