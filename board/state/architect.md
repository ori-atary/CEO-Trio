# Architect state

Written only by the Architect, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- 2026-12-11: findings A1 to A7 were ruled by the CTO and folded into the backlog and `docs/adopting.md`.
- 2026-12-11: consults `ceo-trio-20261211-1/3` and `/6` are answered in `docs/consults/`; lanes 0 and B merged
  and their docs were read true; backlog item 10 is `docs/standard-vs-readme.md` (gaps for the CEO).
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
- `ceo-trio-20261211-1`: merged: lanes 0, B, F, A1, A2, A3 and C (the merge tool, `009c578`). `docs/merge-tool.md`
  was read against the merged code and is true, with three small corrections; consults `/3` and `/20` have their
  forward lines. The tool is not in use: it refuses to run until the config lists seven patterns, which arrive
  with the governing patch at the rename's cut-over (lane D's content). Lane E after that.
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
  1. the migration and recovery page, `docs/migrating-to-atrio.md`: marked planned; true against the merged
     installer, and put in the order of lane N5's runbook as it stands on its branch (`195f581`). Still to do
     when the runbook merges: read it once more, link the runbook, lift "planned";
  2. the active docs: converted by lane N2a's script (merged, `b3ae5bc`; its follow-up lane is in review). The
     fresh trial (`8d615af`) read right under `docs/**`, with one finding sent to the TL as `/architect/5` and
     acked: the article, "a `/trio` window" must become "an `/atrio` window" (ten places, two in the
     standard); it is in the follow-up lane's fold. Record in the plan file. After the cut-over, by hand: `docs/adopting.md`'s status row for the standard gains "v2.3 is
     the rename, no rule changed". `docs/merge-tool.md` was not in that trial; read it in the next run;
  3. the README: a draft in `docs/readme-atrio-draft.md` for the CTO to take to the CEO. Never `README.md`
     itself. In the CEO's voice, no em dashes, the positioning line, "Created by Ori Atary", "formerly
     CEO-Trio". Drafted, and approved by the CEO as written (`/cto/7`). Its wording is fixed now: I do
     not edit it; a change goes through the CTO to the CEO. The CTO checks its six cut-over points.
  At the cut-over this seat hands over to a new window and boots as `/atrio-architect`.
- Findings in `docs/architect-findings.md`: A8 (idle compaction) is ranked into backlog item 16 as recommended.
  A9 (an armed guard can lock the whole project) is backlog item 18, P0: the live test confirmed both roads back,
  and `docs/trio-guard.md` has its "Locked out" section (written 2026-12-11). Its second half, the merge
  tool's start-up check, is lane N2b of brief 4, not built. The CTO accepted the section. The lock-out drill
  passed (D1 to D4: armed, broken, refused, repaired from one folder up, working again) and the section and
  `docs/harness-facts.md` record it. The drill's own record is in N5's runbook,
  `docs/atrio-cutover-runbook.md`, on its branch under review: when it merges, cite it from the section, keep it
  true and link it from the migration page. A10 (the standard ties role names to a folder name) is item 19, P2.
- **FREEZE (the TL's `-4/tl/43`, confirmed by the CTO): `main` is frozen for code and docs at `57f7def` (re-frozen after one code fix) until the
  cut-over (the morning of 2026-12-12, with the CEO). No `docs/**` commit until then; `board/**` is fine. A docs
  fix that cannot wait goes to the TL to fold into the rename branch; the rest is the list below.**
- Merged before the freeze: lanes N6, N6-tail, N6-fix (`3bcb50a`: the rename forms, and the guard's rule on who
  may start Claude), N2a-anchors (`82b82b2`), N2b-tail (`56e9018`: the merge tool's allowed-text scan, guard
  probe and main-only `board/**`), and the governing patch's tests (`1f270e7`). The README is live; its draft
  under `docs/` is gone.
- **To do in `docs/**` after the cut-over** (found by a read at `56e9018`, nothing serious enough to fold):
  1. the guard doc, push through another program: it says a push is not recognised through `env -i` or `eval`;
     tested, both are recognised (`iex`, `Invoke-Expression`, `Start-Process` and a variable are not, as it says);
  2. the guard doc, the rename forms and "Starting Claude": tested true (4 rename forms, 23 start forms). Once
     armed, this seat may not run any command holding the lowercase program name, so the Claude Code version is
     read from a transcript's `version` field, not from the program;
  3. `docs/merge-tool.md`: the constants were checked; the full read of the allowed-text scan and the guard
     probe against the code is still owed, and so are forward lines in consults `-1-3` and `-1-20` (the
     invisible-text way is built now);
  4. `docs/adopting.md`: re-run the suite and record the count (1507 at `d73fab2`, before four more merges);
     the standard's status row gains "v2.3 is the rename, no rule changed";
  5. `docs/migrating-to-atrio.md`: read against the runbook once it is on `main` (it is not under `docs/` at
     the frozen head), link it, say that the governance window is reopened after it writes the interpreter
     variable, lift "planned"; cite the runbook's drill from the guard doc's "Locked out";
  6. `docs/harness-facts.md`: which of `/atrio`, `/reload-skills` or a fresh window worked at the cut-over; lane
     P's live results; and the TL's fixture run, **received 2026-12-12, to be written as rows** (live test on
     Claude Code 2.1.346, Sonnet, headless, scratch fixtures; the fixtures are in the TL's scratch, not public):
     a. a skill's frontmatter hook with the matcher
        `Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell|Agent|Task|SendMessage` fires on Bash and Write and
        not on Read, for a skill invoked through the Skill tool (settles open question 1 for those two names;
        the undocumented names themselves and case were not tried);
     b. a frontmatter hook whose command cannot start, with `onFailure: block`, blocks the call; the error says
        "failed; blocking because onFailure is block" (settles `onFailure` in frontmatter; not `shell`, `timeout`);
     c. a mid-session `env` edit in the local settings file reaches the Bash tool on its next call, but hooks
        (settings and skill hooks alike) one call later: the next hook still saw the old value. This is why the
        runbook reopens the governance window after it writes the interpreter variable;
     d. the guard at `1af90b95`, armed through the settings file with matcher `*`, refused a worker's Write and
        its Bash redirect into `.claude/`, and allowed a commit carrying the "Co-Authored-By: Claude" trailer.
- The rename branch's 12 review lines (`issue/ceo-trio-20261211-4-rename`, read as `git diff -M 57f7def 4aa0fbb`;
  the TL's read-only ask): all 12 are right, none names the old generation on purpose. Two in docs (an example
  destination called `old`; a seat file's `generation` counter), one in the standard (the same counter), one
  CEO-gated ("a project's CEO trio" becomes "a project's trio"; the next line still names the ATRIO
  standard), eight in tests (the counter, a session called `old`, `...-old` destinations). Answered as
  `/architect/10` to the TL and the CTO. After the cut-over, add this as a "What followed" entry to the N4
  plan file.
- Findings: A11 (the suite's run time) is ranked by the CTO (`aebdc29`). A8 has two dated blocks: every
  compaction of 2026-12-11 but one was idle, and the full in-place cycle ran once in the TL's window and held
  (`8de80de`; pointers `/architect/8` and `/9`). The CTO then handed over in place too: a second run, not read.
- `docs/harness-facts.md` has cited rows for the hook matcher, frontmatter hooks, `onFailure` and `env`
  (`888c3c7`) and four open questions.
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
- The CTO's notes on brief 4 (the early GitHub rename, rename before arming, the casing rule): applied; they
  asked for no reply.
- `ceo-trio-20261211-4/cto/7` (the CEO approved the README draft): recorded; it asked for no reply.
- The TL's hand-off of lane N4: answered as `ceo-trio-20261211-4/architect/1`, which the TL acked.
- The TL's results of the lock-out test (runs 1 to 4) and of the lock-out drill: recorded in the guard doc.
- My own `ceo-trio-20261211-4/architect/5` (the article), `/6` (the seat folder in the runbook's step 7) and
  `/7` (the hook rows and a test before arming): all acked by the TL.
- The TL's note that lane N6-fix closes the rename limit: answered (the branch must be rebased over `cdbc365`).
- The freeze notices from the TL (`-4/tl/43`) and the CTO: applied; neither asked for a reply.
- The TL's ask on the 12 review lines: answered as `/architect/10`. The TL's fixture-run facts: held above.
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
- [ ] After each merge of the brief: move that lane's part of the consult answer into the tool's own doc under
      `docs/`, fix what the merge made untrue, and move each settled open question in `docs/harness-facts.md` into
      the facts table with its test and the Claude Code version.
- [ ] Keep `docs/adopting.md`'s status table true after each merge: the guards, the merge tool, the test count.
      Done for lane A1 (the path-class module, `1b0d3e0`): `docs/path-classes.md` read against the code and true.
      Done for lane A2 (the guards, `5f95295`): `docs/trio-guard.md` read against the code; two limits from its
      review added; its live-test facts moved into `docs/harness-facts.md`. Suite on `main`: 499 passed.
      Done up to `d73fab2`: `docs/adopting.md` records 1507 passed and 4 skipped; every merged tool has its row.
- [ ] Close gaps 1 and 2 once the README's text changes; they belong in lane R's draft of brief
      `ceo-trio-20261211-2`, which the CEO approves.
- [ ] The live-test rows of `docs/harness-facts.md` re-run on the installed Claude Code version (raise with the CTO
      when the lanes' live tests run, since they can carry it).
