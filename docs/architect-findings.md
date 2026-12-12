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

**2026-12-11, later: a day of transcripts, read.** The three role windows of this repository had seven compactions
between them on 2026-12-11 (Claude Code 2.1.345). Every one was an idle compaction:

| Window | Compactions | Tokens at each | Idle before each |
|---|---|---|---|
| Architect | 4 | 479,000, 322,000, 279,000, 263,000 | 54 to 55 minutes |
| one Opus window | 2 | 501,000, 210,000 | 54 minutes |
| the other Opus window | 1 | 410,000 | 54 minutes |

"Idle before each" is the time from the window's last turn entry to the compaction's record, less the compaction's
own run of about a minute to a minute and a half.

- The gauge's 60 % line (about 580,000 tokens) did not fire once in any of the three windows, and no compaction came
  near the 65 % point. Each window was launched with the `--autocompact` flag, and the gauge's `status` reports this
  window healthy.
- So the re-boot half of the in-place cycle has run here seven times, and the hand-over half has not run here at
  all. In this repository the cycle rests, for that half, on the gauge's tests and on the live test recorded in
  `docs/harness-facts.md`, not on a day's use.
- A window that works in bursts with waits of an hour between them never reaches the line: each wait resets it to
  about 70,000 tokens.

The recommendation stands, with more weight on its first point: with this way of working, the state file written
before a wait **is** the hand-over. For backlog item 16 and the evidence item ranked at `f3f07ed`.

**2026-12-11, later still: the hand-over half ran once, and it held.** Soon after the lines above were written, one
window worked straight through to the line. From its transcript (Claude Code 2.1.345):

| Step | What the record shows |
|---|---|
| The line | the gauge's 55 % warning, then the 60 % line |
| The hand-over | the old-to-new skill invoked two seconds after the line; the state file committed and the window marked handed over about a minute later |
| The compaction | 39 minutes later, in the middle of a turn, at 617,714 tokens: 64 % of the gauge's window, about 32,000 below the launch flag's number |
| The re-boot | the gauge's line named the hand-over as the record; the role skill was invoked two seconds later with no prompt typed, and the window checked in with the other roles |

So the whole cycle of STANDARD §8 has now been seen once in this repository's own windows, and it did what the
standard says. Two things to keep in mind:
- **39 minutes of work came between the hand-over and the compaction.** What a role does in that stretch is carried
  only by the summary, which the gauge asks to hold "only what was done or decided after the hand-over". A role that
  ends a piece of work in that stretch should still write it to its state file.
- **It is one run, in one window.** The count for the day is eight compactions: seven idle ones and this one.

**2026-12-12: read for a second full run; there is none yet.** The three role windows of 2026-12-11 were read again
from their transcripts, to the moment each retired at the cut-over. A second window did reach the line that
evening: it invoked its old-to-new skill and marked itself handed over 34 seconds later. No compaction followed in
the four and a half hours before it retired, so that run shows the hand-over half only. The count stands: the whole
cycle has been seen once in this repository's own windows, on Claude Code 2.1.345, and not yet on 2.1.346. Two
fixture runs of the persistence lane show the same order of steps; they are that lane's to record when its live
results come.

## A9 (2026-12-11): an armed guard can lock the whole project, and no page says how to get back in

**Found while answering consult `ceo-trio-20261211-4/cto/1`; it is not about the rename only.**

Once the arming patch is applied, `.claude/settings.json` runs the sub-agent guard on every tool call of every
session in the project, and blocks the call when the command fails (`docs/trio-guard.md`). So any change on `main`
that stops the script from starting locks every window at once: a renamed or deleted `tools/trio_guard.py`, a syntax
error in it or in `tools/trio_paths.py`, a missing interpreter variable. The governance window is locked too, and it
is the only one allowed to repair `.claude/settings.json`. This is the price of failing closed, and it is the right
price; what is missing is the road back.

**Recommended, for the arming lane (brief `ceo-trio-20261211-1`, lane D) before it is applied:**
1. `docs/trio-guard.md` gains a short "Locked out" section: open a window outside the project's folder, where the
   project's hooks do not run, and fix or revert from there. I can write it; it needs one live test first, that a
   session started one folder up is in fact not subject to the project's hooks.
2. The merge tool's required check already runs the suite on the merge result. Add one check to it: the guard's
   script starts and answers a harmless call, on the merge result. A broken guard then cannot reach `main`.

- **2026-12-11.** Ranked by the CTO as backlog item 18 (P0); it gates the arming lane. The TL runs the live test,
  and the "Locked out" section is written from its result.
- **2026-12-11.** The first live test gave half an answer. Inside the project's folder the hooks ran, as expected.
  The run from one folder up never started: it waited on a permission prompt and was stopped. So the section is
  not written yet. What the documentation adds, read the same day (`docs/harness-facts.md`):
  - Project settings are read from the session's own working folder. That implies a window one folder up is free
    of the project's hooks; the docs do not say it in those words, so it stays a question until the test runs.
  - A session that moves into the project with `/cd` reads the project's settings from then on. A repair window
    must work from outside and never `/cd` in.
  - `"disableAllHooks": true` in the project's local settings file outranks the committed file, and settings
    edits reach running sessions. If a test confirms both, one line written from outside frees every window in
    place. It also silences the gauge's hooks, so it comes out again once the guard is repaired.
- **2026-12-11.** The live test ran and confirmed both roads: a session started one folder up runs none of the
  project's hooks, and the local line switches them off for a session inside. `docs/trio-guard.md` now has its
  "Locked out" section, with the runs and what was not tested. The CTO's condition is in it: the local line
  switches every guard off, so it is for the CEO's repair only and no role writes it. Recommendation 1 is done;
  recommendation 2 (the merge tool's start-up check) is planned as lane N2b of brief `ceo-trio-20261211-4`.
- **2026-12-12.** Both recommendations are done, and the guards are armed (`393f487`). Recommendation 2 is built:
  the merge tool proves on each merge result that the guard starts and answers, before the suite
  (`docs/merge-tool.md`, "The guard must start"). At the cut-over the lock-out drill ran again under the armed
  ATRIO names and passed (`board/briefs/ceo-trio-20261211-4/cutover-record.md`, runs R1 to R3). What the probe does
  not cover: a change made directly in the main checkout, and a missing interpreter variable on one machine; for
  those the road back is the "Locked out" section. The files this finding names are today's `docs/atrio-guard.md`,
  `tools/atrio_guard.py` and `tools/atrio_paths.py`.

## A10 (2026-12-11): the standard ties a project's role names to one machine's folder name

STANDARD §1 says `<p>` is the project's folder name in lower case, and `/trio` reads it from the folder. The role
skills, the agent types, the config keys and the brief ids all carry `<p>`, and all of them are tracked. So the
tracked names depend on what one checkout's folder happens to be called: two clones in differently named folders
would disagree about the project's own role commands, and renaming a folder (as the ATRIO cut-over must) becomes a
governing change. Nothing is broken today.

**Recommended, at the standard's next revision** (it is frozen, so this is for the CEO through the CTO): `<p>` is a
name the project records once, in its config, and `/trio` proposes the folder's name only as the default.

- **2026-12-11.** Ranked by the CTO as backlog item 19 (P2), for the standard's next revision.
- **2026-12-12.** The cost was paid once: at the cut-over to ATRIO the folder had to be renamed as its own stage,
  after the governing patch, with every role window closed. `/trio` above is today's `/atrio`. The recommendation
  stands.

## A11 (2026-12-11): the full suite went from one minute to a quarter of an hour in a day, and every merge will run it

Measured on the reference machine, same day: 854 tests in 56 s at `a141589`; 1082 in 532 s at `8ae1e96`, after the
merge tool merged; 1424 in 935 s at `603cbe3`, with other work running on the machine. The merge tool's own tests
take 427 s alone (132 tests): each builds a small repository and runs git many times, and process starts are slow
on Windows.

Why it matters. The merge tool runs the whole suite on every merge, and again whenever the base moved under it
(`docs/merge-tool.md`, "What stands in for a PR and a required check"). Once the tool is in use, each merge costs
that long at least, with every other lane waiting, and each worker and reviewer that runs the suite pays the same.
Nothing is wrong today: the tool's time limit is an hour, and the count is not the problem; the time per test is.

**Recommended, after the cut-over, as a small lane:** measure first (`pytest --durations`), then let the merge
tool's tests share one prepared repository per test module instead of building one per test. No test is dropped.
Until then, a lane's own checks run the tests of what it touched, and the full run stays with the merge.

- **2026-12-12.** Measured again at the cut-over, on the same machine with no role window open: 2351 tests in 745 s
  at `393f487`. The merge tool is the merge road from that commit on, so the "once the tool is in use" above is
  now: each code merge costs at least those twelve and a half minutes.
- **2026-12-12, later.** The cost is larger than the minutes. The tool's first two merges took 820 s and 827 s
  of suite each, and a run holds only if `main` stays still for all of it: a push in that time rejects the
  tool's push and the run starts again, and a local commit in the main checkout makes its last step refuse.
  Three role windows commit to that checkout all day. One run of the second merge was lost to a board commit,
  and the roles then held pushes by message for a quarter of an hour. So every merge now stops the board for the
  length of the suite, by a rule nothing enforces. The CTO raised the item to P1 (`76de62b`). A shorter suite is
  still the first fix. A second one to weigh with it: let the tool carry on when the base moved by `board/**`
  commits only, since no branch can touch those paths; whether any test reads the board would have to be shown
  first.

## A12 (2026-12-12): nothing carries the guard or the merge tool into an adopting project

**Found while answering consult `ceo-trio-20261211-2/tl/25` (lane T); it gates milestone M2.**

The guard's hook command names `$CLAUDE_PROJECT_DIR/tools/atrio_guard.py`: the script is a file of the project's
own tree. In this repository it is there because it is the product. The installer links the two skill folders and
nothing else, and neither `skills/atrio/SKILL.md` nor STANDARD §12 says where another project gets the script, its
path module or the merge tool. So today `/atrio` can write a project's config, its role skills and its settings
file, and none of the mechanisms those name will exist there.

Why it matters now. The hook fails closed. An `/atrio` that writes §12's settings file in a project without the
script locks every window of that project at once (A9), at the moment of setup. And the CEO's brief §3.6 asks that
`/atrio` install "the actual mechanisms needed to support the generated configuration".

**Recommended, in two steps:**
1. **In lane T, with no scope change:** `/atrio` writes no hook that names a script it has not just started, and
   where the script is absent it reports the guards, the merge tool and seat fencing as unavailable. The consult
   answer has the detail (`docs/consults/ceo-trio-20261211-2-25.md`). A first adopter then gets the roles and the
   gauge, and a report that says truthfully that nothing is enforced.
2. **Before M2, as its own consult and brief:** decide how the scripts reach a project. Two roads, read so far:
   - **A tracked copy in the project,** written by `/atrio` in the CEO's window, in a governing-class place, with
     the upstream commit it came from recorded. No role, worker or branch can then change the project's guard; an
     upgrade is an audit item with the CEO's go; the merge tool's probe reads the copy like any guard. The cost is
     that copies drift from upstream until the next audit.
   - **One copy in the installed checkout,** reached through the skill link as the gauge is. It updates with a
     pull. But a pull then changes every project's guard with no go in any of them, a tracked settings file would
     name a per-user location, and anyone who works in the project without the install has every call refused.

   I recommend the first: a project's guard should change only by a governing act in that project. Not examined:
   whether backlog item 20 (distribution as a plugin) offers a third road; the plugin docs were not read for this.

- **2026-12-12.** Ruled by the CTO (`ceo-trio-20261211-2/cto/6`, in that brief's last section): step 1 is lane T's;
  step 2 is backlog item 24, P0, gating M2, and its road is the CEO's decision.
- **2026-12-12, the third road, asked by the CTO (`-2/cto/7`): a Claude Code plugin carries the scripts.** The
  plugin docs were read that day through the docs agent, so what follows is paraphrase, and none of it is tested
  here. The facts are rows in `docs/harness-facts.md`, each with its page and section.

  **What a plugin can do.** It can ship PreToolUse hooks and the scripts they run, and its hooks fire inside
  sub-agents with the same fields the guard reads today. It can put a tool on the session shell's path, which
  would serve the merge tool. One install would bring skills, hooks and tools to a stranger's machine.

  **What decides it: the plugin's hook exists only where the plugin is loaded.** A project can name the plugin in
  its tracked settings, but each person still installs it. Where it is not installed, or a user has switched it
  off in local settings, or the workspace is not yet trusted, the plugin does not load and its hooks are absent.
  The session then runs with no guard and no sign of it in the window. Only an organisation's managed settings can
  force a plugin on. Today's guard fails the other way: the hook is in the project's tracked settings, so a
  missing script stops every call, loudly. The standard says guards stop drift and accidents (§2); a guard that is
  silently absent is the accident.

  Two more points against the plugin as the guard's home:
  - an update replaces the hook's script in every project on the machine with no act in any of them, as on the
    second road. The author can pin a version in the plugin's manifest; a pin set by the project was not found;
  - the role guard and the merge tool's guard probe both rest on a script the project's own files name. Under a
    plugin, each role skill's hook and the probe would have to be designed again.

  | Question | A tracked copy in the project | The installed checkout | A plugin |
  |---|---|---|---|
  | A session where the guard is missing | every call refused | every call refused | runs unguarded, silently |
  | What changes a project's guard | a governing act in that project | a pull on the machine | a plugin update on the machine |
  | What the merge tool's probe does | reads the copy, like any guard | refuses: the hook names a path outside the project | finds no script in the result's settings, and refuses when its fixed path is absent too |
  | What a stranger does | install, then `/atrio` | install, then `/atrio` | install the plugin, then `/atrio` |

  **The recommendation stands, and is now sharper: the plugin is the carrier, not the home.** These are two
  questions. How the files reach a machine is distribution: a plugin is a good answer and backlog item 20 wants it
  anyway. How a project's guard is armed is governance: `/atrio`, in the CEO's window, copies the scripts from
  wherever they were installed into a governing-class place in the project, records the commit they came from,
  and writes the tracked hook that names the copy. The guard stays fail-closed, and it changes only by a governing
  act in that project. So the first road for the mechanism, with either the installer or a plugin delivering the
  source.

  **To settle before building,** each by a docs read or a small test: whether a plugin's skill can find the
  plugin's other files to copy from (the plugin-root variable is not in the session shell's environment, by the
  docs); the marketplace page on pinning a plugin to a commit, which was not read; whether a typed `/atrio` still
  works as a short name once the skill is `plugin:skill`; and where a governing-class copy should sit so that
  nothing the project ships includes it.
