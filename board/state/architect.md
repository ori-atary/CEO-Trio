# Architect state

Written only by the Architect, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

**Hand-over of 2026-12-12 to a new window, at the ATRIO cut-over** (asked by the CTO, `ceo-trio-20261211-4/cto/45`).
The old window retired before the rename merged, so it never saw the renamed tree. This file uses the new names for
all that the cut-over renames; brief ids, branch names, commit ids and dated lines keep the names they had. You
boot as `/atrio-architect` at the runbook's step 13. Check first that each new name below exists on `main`:
reality wins over this file.

## Decisions and where each is recorded
- The standard is frozen (the CEO): a defect found in it goes to the CTO as a finding with a recommendation. It
  was v2.2 at this hand-over (§13, the board contract, binds this seat); v2.3 is the rename, no rule changed.
- Findings, all in `docs/architect-findings.md`: A1 to A7 ruled by the CTO and folded into the backlog and
  `docs/adopting.md`; A8 (idle compaction) is backlog item 16; A9 (an armed guard can lock the project) is item
  18, answered by "Locked out" in `docs/atrio-guard.md` and by the merge tool's guard probe; A10 (role names tied
  to a folder name) is item 19; A11 (the suite takes a quarter of an hour, and every merge runs it) is ranked
  (`aebdc29`).
- Consult answers, each a record in `docs/consults/` that gains dated forward lines and is never rewritten:
  `ceo-trio-20261211-1-3`, `-1-6`, `-1-20` (the path design), `-2-24` (persistence, lane P), `-3-2` (the board
  contract), `-4-1` (the rename's design, adopted whole by the CTO) and `-4-n4` (my plan for lane N4).
- `docs/standard-vs-readme.md` holds the gaps between the standard and the README, with the CEO's rulings.
- Supported platforms: Windows 11, and Linux in WSL. The guard review bar
  (`board/decisions/2026-12-11-guard-review-bar.md`): a bypass that needs a crafted input is a named limit.
- The CEO's rulings behind the tools, in `board/decisions/`: instruction files, `.gitattributes` is governing,
  invisible text (extended to control characters, built as the merge tool's allowed-text scan), who may start a
  Claude session (built into the guard). The first two are forward lines in consult `-1-20`; the last two are
  not in a consult yet.
- The casing rule (the CEO): "ATRIO" for the brand, the standard and all titles; "atrio" for every technical
  name; environment variables keep upper case with the `ATRIO_` prefix.
- `README.md` is the CEO's text: this seat never edits it. The approved ATRIO README went live before the
  cut-over; a wording change goes through the CTO to the CEO.

## Work in flight (agent task ids, brief ids)
- **Where things stood when this was written.** `main` was frozen for code and docs at `57f7def`; my last docs
  commit was `608d686`. The rename's output was on `issue/ceo-trio-20261211-4-rename`. The guards were armed
  nowhere; the runbook arms them once, under the new names, in the CEO's governance window. No sub-agent was
  running. The docs freeze ends with the cut-over: confirm with the TL before the first docs commit.
- **Read before the cut-over, and right:** the rename branch's 12 review lines (`git diff -M 57f7def 4aa0fbb`),
  answered to the TL and the CTO as `/architect/10`. None named the old generation on purpose. The branch gained
  one more commit after that read. Add this as a "What followed" entry to the N4 plan file.
- **To do in `docs/**` after the cut-over,** in this order:
  1. read every page under `docs/` once on the renamed tree: names, links, the layout in `docs/adopting.md`,
     and the article ("an `/atrio` window");
  2. `docs/adopting.md`: the standard's status row gains "v2.3 is the rename, no rule changed"; the guards' and
     the merge tool's rows change from "not armed" and "not in use" once the governance window has armed them
     and the live tests have passed, and not before; run the suite and record the count (it was 1507 passed
     and 4 skipped at `d73fab2`, before four more merges and the rename);
  3. `docs/atrio-guard.md`: its opening says "not armed"; change it on the same condition. Push through
     another program: it says a push is not recognised through `env -i` or `eval`; tested at `56e9018`, both
     are recognised (`iex`, `Invoke-Expression`, `Start-Process` and a variable are not, as it says). The
     rename forms and "Starting Claude" were tested true (4 rename forms, 23 start forms). "Locked out": cite
     the runbook's drill once the runbook is on `main`;
  4. `docs/merge-tool.md`: its status line, on the same condition; the full read of the allowed-text scan and
     the guard probe against the code is owed (only the constants were checked); then forward lines in
     consults `-1-3` and `-1-20` (the invisible-text way and the guard probe are built);
  5. `docs/migrating-to-atrio.md`: read it against the runbook as run, link the runbook, say that the governance
     window is reopened after it writes the interpreter variable, record what happened, lift "planned". The
     runbook (`docs/atrio-cutover-runbook.md`) was not on `main` at the freeze: it was on the newest
     `issue/ceo-trio-20261211-4-rehearsal-<n>` branch. Ask the TL where it lands;
  6. `docs/harness-facts.md`: the four fixture facts below; which of `/atrio`, `/reload-skills` or a fresh
     window made the new skill available at the cut-over, with the Claude Code version; lane P's live results
     when they come; a second sighting of the full in-place cycle (the CTO's window, 2026-12-11, not read);
  7. `docs/architect-findings.md`, A8: add that second run if the CTO's transcript shows it whole.
- **The TL's fixture run, received 2026-12-12, to be written as rows** (live test on Claude Code 2.1.346, Sonnet,
  headless, scratch fixtures; the fixtures are in the TL's scratch, not public):
  a. a skill's frontmatter hook with the matcher
     `Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell|Agent|Task|SendMessage` fires on Bash and Write and not
     on Read, for a skill invoked through the Skill tool. Not tried: the undocumented names themselves, and case;
  b. a frontmatter hook whose command cannot start, with `onFailure: block`, blocks the call; the error says
     "failed; blocking because onFailure is block". Not tried: `shell` and `timeout` in a frontmatter hook;
  c. a mid-session `env` edit in the local settings file reaches the Bash tool on its next call, but hooks
     (settings and skill hooks alike) one call later: the next hook still saw the old value. This is why the
     runbook reopens the governance window after it writes the interpreter variable;
  d. the guard at `1af90b95`, armed through the settings file with matcher `*`, refused a worker's Write and its
     Bash redirect into `.claude/`, and allowed a commit carrying the "Co-Authored-By: Claude" trailer.
- **Still expected from other lanes:** lane P's live results (persistence); a consult on `/atrio`'s setup report
  (lane T); lanes E, R and V of the earlier briefs. After each merge: read the lane's doc against the merged
  code, keep `docs/adopting.md` true, add forward lines to the consults it touches.
- Gaps 1 and 2 of `docs/standard-vs-readme.md` close once the README's text changes: compare again with the
  live ATRIO README.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- Every consult id of briefs `ceo-trio-20261211-1` to `-4` named under "Decisions": answered by file and acked.
- `ceo-trio-20261211-4/cto/2`, `/cto/7` and the CTO's notes on brief 4: applied; none asked for a reply.
- The TL's freeze notices (`-4/tl/43` and the re-freeze at `57f7def`) and the CTO's: applied.
- The TL's ask on the 12 review lines and the TL's fixture-run facts: answered and held, as above.
- `ceo-trio-20261211-4/cto/45` (prepare and run this hand-over): acked; done with this file.
- My own ids used so far: `ceo-trio-20261211-4/architect/1` to `/10`, all acked or needing no reply. The next
  is `/11`.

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

## Lessons
- An algorithm over commits must say what shape of history it accepts. "The last commit that touches X" means
  nothing once a merge commit is in the range; say "one line of commits, or refuse".
- Before calling a path rule safe, ask what a merge writes on disk, not what the name says: the file system's
  reading of the name, the entry's mode, what untracked content is already there, and what git itself interprets.
- A premise about git goes into a scratch repository before it goes into advice. It takes a minute.
- A docs agent reads pages through an extracting fetch, so its quotes are not byte-exact. Cite the page and the
  section and paraphrase; never present such a quote as the page's own words.
- A lane's doc can say less than its code does as well as more: test the limits it names, not only its rules.
- The shared checkout moves under you: fetch before a push, and rebase a docs commit over a merge.

## Local procedures
- STANDARD §13:
  - a finding of mine goes into `docs/architect-findings.md`, with a pointer to the CTO. I do not write
    `board/BACKLOG.md`; if the role skill still says to, §13 wins;
  - a consequential message of my own carries `<brief-id>/architect/<n>`; a message is five lines or fewer, and
    the file is the record.
- Once the guards are armed, this seat's limits are enforced, not only policy. Two things change in practice:
  - a shell command that holds the lowercase program name of Claude Code is refused, even a version check or a
    search for the word. Read the version from a transcript's `version` field;
  - a write outside `docs/**` and my state file is refused. Check the allowlist in `.claude/atrio.json`.
- The seat file: none existed before the cut-over, so fencing was a check of the session list. At boot, see
  whether `.claude/atrio/seats/architect.json` names your session, and say in the check-in what you found.
- A window compacted while idle runs nothing until a prompt arrives; a peer's message counts. So the one-line
  check-in after a re-boot also wakes the CTO and the TL if they sit compacted.
- An idle compaction comes with no hand-over, and on 2026-12-11 seven compactions of eight were idle ones. So
  this file is brought up to date whenever a piece of work ends and a wait begins, not only at the 60 % line.
- A small check of a language, OS or guard behaviour is run inline with the interpreter from the installation
  profile, with no file written. Its result goes into the advice, labelled "tested".
- Docs commits: only the paths I wrote (`git commit -- <paths>`), then a plain push of `main`. The full suite
  takes about sixteen minutes: run it in the background.

## Checklist
- [ ] The post-cut-over list above, items 1 to 7.
- [ ] After each merge: the lane's doc read against the merged code; `docs/adopting.md`'s status table, count
      and layout; forward lines in the consults; settled questions moved into `docs/harness-facts.md`'s facts
      table with the test and the Claude Code version.
- [ ] The live-test rows of `docs/harness-facts.md` re-run on the installed Claude Code version (it moved from
      2.1.345 to 2.1.346 during brief 4): raise with the CTO when a lane's live tests can carry it.
- [ ] Close gaps 1 and 2 of `docs/standard-vs-readme.md` against the live README.
