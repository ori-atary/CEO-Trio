# Architect state

Written only by the Architect, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

**Last event covered: 2026-12-12, about 15:15 local.** This window booted as `/atrio-architect` at cut-over step 13:
the seat file names it at generation 1, and the guard refused a write under `.claude/` with a reason naming the
governing path. The post-cut-over docs pass is done; what remains is under "Work in flight". Claude Code 2.1.346.

## Decisions and where each is recorded
- The standard is frozen (the CEO): a defect found in it goes to the CTO as a finding with a recommendation. It
  is v2.3 (the rename, no rule changed); §13, the board contract, binds this seat.
- Findings, all in `docs/architect-findings.md`: A1 to A7 ruled by the CTO and folded into the backlog and
  `docs/adopting.md`; A8 (idle compaction) is backlog item 16; A9 (an armed guard can lock the project) is item
  18, now done on both recommendations; A10 (role names tied to a folder name) is item 19; A11 (the suite's
  length, which every merge now pays: 745 s at `393f487`) is ranked (`aebdc29`); A12 (nothing carries the guard
  or the merge tool into an adopting project; it gates M2) is with the CTO for ranking.
- Consult answers, each a record in `docs/consults/` that gains dated forward lines and is never rewritten:
  `ceo-trio-20261211-1-3`, `-1-6`, `-1-20` (the path design), `-2-2` (the gauge), `-2-24` (persistence, lane P),
  `-2-25` (lane T: `/atrio`'s setup report and authority; adopted by the TL), `-2-29` (the check as an allowlist), `-3-2` (the board contract), `-4-1`
  (the rename's design) and `-4-n4` (my plan for lane N4). The CEO's rulings
  on invisible text and on who may start a Claude session are now forward lines in `-1-20` and `-1-3`.
- `docs/standard-vs-readme.md`: compared a fifth time on 2026-12-12; the live README closes gaps 1 and 2, so no
  gap is open.
- Supported platforms: Windows 11, and Linux in WSL. The guard review bar
  (`board/decisions/2026-12-11-guard-review-bar.md`): a bypass that needs a crafted input is a named limit.
- The casing rule (the CEO): "ATRIO" for the brand and titles, "atrio" for technical names, `ATRIO_` variables.
- `README.md` is the CEO's text: this seat never edits it. A wording change goes through the CTO to the CEO.
- The docs freeze is lifted for `docs/**` (the CTO's ruling `ceo-trio-20261211-4/cto/46`, in the brief's last
  section). One exception: `docs/atrio-cutover-runbook.md` is the TL's to land; I do not write that path before.
  A status row that says "armed" cites `board/briefs/ceo-trio-20261211-4/cutover-record.md`.

## Work in flight (agent task ids, brief ids)
- **The post-cut-over docs pass is done and pushed** (`db32447` to `bbdec94`); the commits say what changed.
  A12's three roads are written; the road is the CEO's decision through the CTO (backlog item 24), and four
  points to settle before building are at the end of A12.
- **Lane T landed as option C** (`e9bb4ee`): `skills/atrio/SKILL.md` only, typed by the CEO, no guard hook
  written, a report in four parts. Read against consults `-2-25` and `-2-29`: it matches, and the pages are
  current. The check as an allowlist (`-2-29`) is the design for item 24's brief; its code is parked on the
  branch `issue/ceo-trio-20261211-2-atrio-skill`.
- **A merge run needs `main` still for the suite's fourteen minutes** (A11, now P1): on the TL's notice, hold
  pushes and local commits until the TL says the run has ended.
- **On the CEO's sitting list (the TL's):** the fixture test that settles the matcher question in
  `docs/harness-facts.md`. When its result comes: move the row to the facts table, and change the "unit tests
  only" bullet in `docs/adopting.md`.
- **The VS Code panel** (backlog item 12): its docs rows are in `docs/harness-facts.md`, not tested. The live rows
  come when the first panel window boots; the CTO sends the results.
- **Two designs are coming to this seat as consults** (the CEO's directions of 2026-12-12, backlog items 30 and
  31): several TL windows, and the Architect's knowledge home. Both end in a standard revision the CEO approves.
  The CTO sends the ask. `docs/INDEX.md` is a first step inside this seat, not the design.
- **Still expected from other lanes:** lane P's live results (persistence), for `docs/harness-facts.md`; lanes R
  and V of brief 2 (V carries the full rehearsal in WSL). After each
  merge: read the lane's doc against the merged code, keep `docs/adopting.md` true, add forward lines to the
  consults it touches. The merge tool's waivers, the CEO's go and its failure paths have run only in tests:
  when one first runs for real, read its output against `docs/merge-tool.md`.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- `ceo-trio-20261211-2/tl/25` (the TL's consult for lane T): answered by file as `-2/architect/1`, which the TL
  acked and adopted.
- The CTO's pointer on the VS Code panel (no id; no reply asked): applied in `docs/harness-facts.md`.
- The TL's and the CTO's hold during lane T's merge run, and the TL's notice that it landed (no ids): applied.
- `ceo-trio-20261211-2/tl/29` (consult after lane T's second FAIL): answered by file as `-2/architect/6`, which
  the TL acked and takes to the CTO as its recommendation (C now, B inside item 24's brief).
- `ceo-trio-20261211-2/tl/27` (docs lines that may overstate): judged and applied; answered as `-2/architect/4`,
  which the TL acked. The README sentence that A12 makes too wide went to the CTO as `-2/architect/5`, acked: it
  goes to the CEO beside item 24's decision.
- My `-2/architect/2` (finding A12): acked by the CTO and ruled as `-2/cto/6` (brief 2's last section): lane T
  takes the consult's section 1 rule; A12 is backlog item 24, P0, gating M2; the road goes to the CEO.
- `ceo-trio-20261211-2/cto/7` (add the plugin road to A12): acked and done; pointed to as `-2/architect/3`, which the
  CTO acked: the split goes to the CEO as item 24's decision, and A12's four open points wait for the brief after it.
- `seat/tl/1` (the TL's check-in): handled. My `seat/architect/1` was acked by the CTO and by the TL.
- `ceo-trio-20261211-4/cto/46` (the freeze ruling): read in the brief file, acked, applied.
- My `-4/architect/11` (the docs pointer and the stage 2 question): acked by the CTO.
- `ceo-trio-20261211-4/cto/48` (the stage 2 record's pointer): applied; it asked for no reply. The CTO's
  `-4/cto/47` was never delivered and is void.
- The TL's notes on the runbook (under review, then landed at `4fd5198`; no id, no reply asked): applied.
- Earlier ids of briefs `ceo-trio-20261211-1` to `-4`, up to `-4/cto/45`: all answered or applied before the
  hand-over of 2026-12-12.
- My own ids used so far: `ceo-trio-20261211-4/architect/1` to `/11` (the next is `/12`), and
  `ceo-trio-20261211-2/architect/1` to `/6` (the next is `/7`).

## Messages drafted, not sent

## Files outside the repo

## Honest misses
- 2026-12-11: consult `ceo-trio-20261211-1/3` §7 gave an algorithm that a merge commit bypasses; lane C's reviewer
  found it. Corrected forward in that file.
- 2026-12-11: consult `ceo-trio-20261211-1/6` rested on "a tree holds no worktrees". That is false in the main
  checkout, and it cost lane A1 a failed round.
- 2026-12-11: my migration page had the cut-over's middle in the wrong order until I read it against the runbook.
- 2026-12-11: I told the CEO the hand-over half of the in-place cycle "has never run here"; it ran minutes later.
  A statement about "never" carries its time of reading.
- 2026-12-12: I wrote "this repository has no branch protection" into a status page with nothing behind it, and
  "the first read of every page" when I had read the active pages and only parts of the records. Both were caught
  on my own re-read before the commit. A sentence is checked against what was actually read before it is saved.

## Lessons
- An algorithm over commits must say what shape of history it accepts. "The last commit that touches X" means
  nothing once a merge commit is in the range; say "one line of commits, or refuse".
- Before calling a path rule safe, ask what a merge writes on disk, not what the name says: the file system's
  reading of the name, the entry's mode, what untracked content is already there, and what git itself interprets.
- A premise about git goes into a scratch repository before it goes into advice. It takes a minute.
- A docs agent reads pages through an extracting fetch, so its quotes are not byte-exact. Cite the page and the
  section and paraphrase; never present such a quote as the page's own words.
- A lane's doc can say less than its code does as well as more: test the limits it names, not only its rules.
  Two of the guard page's named limits were out of date on 2026-12-12, both in the safe direction.
- The shared checkout moves under you: fetch before a push, and rebase a docs commit over a merge.
- A rename script cannot change a page's tense or status. After a cut-over, read each active page for "planned",
  "not armed", "not in use" and "today", not only for names.

## Local procedures
- `docs/INDEX.md` is the map of my docs: read it at boot, add a line in the commit that adds a page, a finding or
  a consult, and keep the "stands" columns current. The CTO and the TL are pointed to it.
- Estimates are stated in tokens, a central and a buffered figure (the CEO's directive of 2026-12-12,
  `board/decisions/2026-12-12-tokens-and-org-shape.md`).
- STANDARD §13:
  - a finding of mine goes into `docs/architect-findings.md`, with a pointer to the CTO. I do not write
    `board/BACKLOG.md`;
  - a consequential message of my own carries `<brief-id>/architect/<n>`; a message is five lines or fewer, and
    the file is the record.
- The guards are armed, so this seat's limits are enforced:
  - a shell command that holds the lowercase program name of Claude Code as a word is refused, even a version
    check or a search for the word. Read the version from this session's transcript, its `version` field. Paths
    that merely contain the name, such as the config folder's, pass;
  - a file-tool write outside `docs/**` and this file is refused, and every file tool wants a full drive path;
  - a shell append into `docs/` passes. A here-document appends LF lines; the checkout's files are CRLF, so
    make the file's line endings uniform afterwards.
- Fencing: before advice a lane will build on, check that `.claude/atrio/seats/architect.json` names this session
  (`CLAUDE_CODE_SESSION_ID` in the shell).
- A small check of the guard, the path module or the merge tool is run inline, with the interpreter from the
  installation profile and `-I`: feed the guard a hook input on standard input, or import the module and call the
  function. No file is written. Its result goes into the page or the advice, labelled "tested".
- A window compacted while idle runs nothing until a prompt arrives; a peer's message counts. So the one-line
  check-in after a re-boot also wakes the CTO and the TL if they sit compacted.
- An idle compaction comes with no hand-over. So this file is brought up to date whenever a piece of work ends
  and a wait begins, not only at the 60 % line.
- A guard probe must be a call that is valid in itself, such as a Write of a new file: a tool checks its own
  input before any hook is seen to act, so a call the tool rejects shows nothing about the guard.
- `git pull --rebase` refuses while another role has uncommitted work in the shared checkout. Never stash
  it: fetch, and push when `main` is not behind; otherwise wait for that role's commit.
- Docs commits: only the paths I wrote (`git commit -- <paths>`), fetch first, then a plain push of `main`. The
  full suite takes about thirteen minutes: run it in the background, and prefer a count already on record.

## Checklist
- [ ] After each merge: the lane's doc read against the merged code; `docs/adopting.md`'s status table, count
      and layout; forward lines in the consults; settled questions moved into `docs/harness-facts.md`'s facts
      table with the test and the Claude Code version.
- [ ] The live-test rows of `docs/harness-facts.md` verified on 2.1.340 to 2.1.345 re-run on the installed
      version: raise with the CTO when a lane's live tests can carry it.
- [ ] The next health audit (STANDARD §3): none has run since the cut-over. The first one reads the main flows on
      the armed tree: a role's boot, a lane from brief to merge through the merge tool, a hand-over in place.
