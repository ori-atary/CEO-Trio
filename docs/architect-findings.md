# The Architect's findings

Written only by the Architect (STANDARD §13, rule 4). Each finding is recorded here and pointed to; the CTO lists it
for ranking. A finding is a record: after it is sent it gains dated lines and is not rewritten. Findings A1 to A7
predate this file and are in `board/BACKLOG.md`.

## A8 (2026-12-11): an idle compaction comes with no hand-over, and the standard does not know it exists

**For backlog item 16.** The facts are in `docs/harness-facts.md` (the idle-compaction rows), each with its source.

**What happens.** Claude Code compacts a session that has sat idle for about an hour once its context is past a
threshold, 200,000 tokens by default. A role window runs up to about 650,000, so most waits of an hour or more end in
one. The window then runs nothing until a turn starts.

**What that breaks.**
1. **No hand-over is written first.** STANDARD §8 assumes one road to a compaction: the gauge's 60 % line, the
   old-to-new, then the compaction near 65 %. An idle compaction can come at any fill above the threshold, so the
   state file is as old as the last hand-over. The boot's reconcile step did cover it in the case seen: this window
   rebuilt its picture from git and the board. But every lesson, unacknowledged message and handled message id since
   the last hand-over lives only in the summary.
2. **The window does not boot by itself.** It boots with its next turn. A peer's message starts that turn (seen
   twice). Whether a finished sub-agent's notice does is not tested.

**A doubt about item 16's reading, labelled as a guess.** An idle window is one that waits for an event. If the event
comes (a message, a sub-agent's result, a prompt), the turn starts and the re-boot line comes with it. So the two
quiet hours may have had a second cause: no event came, because the reviewers the TL waited for had hung (item 17)
and no role was awake to message another. I did not read the transcripts, so this is a guess to check, not a finding.

**Options.**
1. **Keep idle compaction and treat it as an ordinary compaction** *(recommended)*:
   - a role rewrites its state file before a wait it expects to be long, not only at the 60 % line;
   - the boot's check-in to the other roles (§8, boot step 3) stays as it is: it is what wakes them;
   - one live test settles whether a sub-agent's notice wakes a compacted window.

   Cost: a local procedure in each role's state file and one test. Nothing governing changes.
2. **Turn it off for role windows** (`"idleCompaction": false` in machine-local settings, Claude Code 2.1.290 or
   later). No compaction arrives unannounced. The price: after any pause longer than the cache lifetime, the next
   message sends the whole history uncached, up to about 650,000 tokens. That price is the reason the feature exists.
   It should be measured before this is chosen (backlog item 7 reads cost).
3. **Have the window wake itself** with an `asyncRewake` hook. The docs describe the hook but not which events accept
   it, and a window that wakes with nothing to do pays for a boot that helps nobody. Not recommended without a need.

**For the standard's next revision** (it is frozen, so this is for the CEO through the CTO): §8 says "Compaction fires
near 65 %". Recommended text: name the second road, an idle compaction at any fill, and say that the boot is the same
and that the state file may then be older than the window's last work.
