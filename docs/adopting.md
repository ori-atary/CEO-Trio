# Adopting CEO Trio: install, status and layout

The README says why CEO Trio exists and how to start ("Getting started"). This page holds the detail an adopter
needs around that: how to install it, what is built today and what is not, and where things live. It is kept by the
Architect and changes with every merge.

**As of 2026-12-11.**

## Install

**What you need:**
- Claude Code. The reference runs were on versions 2.1.340 to 2.1.345.
- Git, and on Windows Git Bash: the hooks are registered to run in `bash`.
- Python 3.13 or later, for the context gauge and the tools. They use the standard library only and are tested on
  Python 3.14.
- Windows 11 is the only platform tested so far. See "Status" for macOS and Linux.

**Steps:**
1. **Clone this repository** and leave that checkout on `main`.
2. **Run `install.ps1`** from the checkout, in PowerShell. It links `skills/trio` and `skills/compaction-roleopt` into
   `~/.claude/skills`. A folder already there under either name is moved to a dated backup under
   `~/.claude/ceo-trio/`.
3. **Write the installation profile,** `~/.claude/ceo-trio/LOCAL.md`. It is private and stays out of every
   repository. Both skills read it before they act. It holds:
   - who the owner is and how they want to be told things;
   - the machine's rules, for example which Python interpreter to use;
   - the model id and the launch line for each seat: `claude --model <id> --autocompact <tokens>`, then the role's
     command;
   - measured prices, and the harness behaviours verified on that machine.

   There is no template for this file yet.
4. **In the project you want to run,** open Claude Code at its root and run `/trio`. The README's "Getting started"
   takes it from there.

**What the link means.** The skills on the machine are this checkout's files, not a copy.
- `git pull` in the checkout updates every project on the machine at once.
- A branch checked out there changes every project at once, so work on a branch happens in a git worktree.

**No installer exists for macOS or Linux.** A symbolic link from `~/.claude/skills/<name>` to each of the two skill
folders does what `install.ps1` does. That road is untested.

**One rule for the windows.** Launch the three role windows in the same permission mode. A window in another mode
holds messages from the others for its user's approval (`docs/harness-facts.md`).

## Status

Nothing here is called built before it is merged and its tests pass.

| Part | State |
|---|---|
| The standard, v2.2 (`skills/trio/STANDARD.md`) | Published. v2.2 added the board contract, §13, on 2026-12-11. |
| The board contract in practice (STANDARD §13) | Not adopted yet, here or by `/trio`. This repository's board still has three roles writing the backlog, no page for the CEO and no cap check. |
| `/trio`: set up or audit a project's trio | Published. Its audit of an older trio has not been run in an adopting project yet. |
| `/compaction-roleopt` and the context gauge | Built and tested. The hand-over cycle ran end to end on 2026-12-10. |
| Seat files, written by the gauge | Built and tested; merged on 2026-12-11. See `docs/seat-files.md`. |
| The path-class module (`tools/trio_paths.py`) | Built and tested; merged on 2026-12-11. It decides whether a path is governing, CEO-gated, code or docs, for the guards and the merge tool. See `docs/path-classes.md`. |
| The role guard and the sub-agent guard (`tools/trio_guard.py`) | Built and tested; merged on 2026-12-11, with a live-test record from a fixture project. **Not armed** in this repository or anywhere else: arming changes governing files, which waits for the CEO's `/trio` window. Until then the roles' limits are policy the roles keep themselves. See `docs/trio-guard.md`. |
| The merge tool | Not built. Merges follow the standard's conditions by hand, as the project profile describes. |
| Measurement and the spend gate | Not built. |
| A guide for a project with an older trio | Not written. |

**Tests:** 499 pass on `main` (`skills` and `tools`), run on the reference machine on 2026-12-11. There is no CI.

**Platforms:** Windows 11 only today. The seat lock's macOS and Linux branch has never run (`docs/seat-files.md`,
"Limits"). The CEO has decided to support Linux as well, run in WSL with a small shell installer; it is not built,
and no platform is claimed here before a run on it. macOS will stay documented as untested.

**Enforcement, said plainly.** The standard's invariants I1 to I8 are meant to be held by the guards. The guards
exist and are armed nowhere yet, so none of them is enforced today. And once the guards are live, they stop drift
and accidents; they are not a security boundary (STANDARD §2).

**The harness behaviours all of this rests on** are in `docs/harness-facts.md`, each with its source, and with a list
of the questions still open.

## Layout

```
README.md                    the vision, written by the CEO
skills/                      what install.ps1 links into ~/.claude/skills
  trio/
    STANDARD.md              the standard: the organisation, its authority and its process
    SKILL.md                 /trio: sets a project up to the standard, or audits it
  compaction-roleopt/
    SKILL.md                 /compaction-roleopt: installs the in-place hand-over cycle
    roleopt_gauge.py         the context gauge and the seat claim: one hook script for every project
    test_roleopt_*.py        its tests
tools/                       the repository's own tools
  trio_paths.py              path classes, for the guards and the merge tool
  trio_guard.py              the role guard and the sub-agent guard, called from hooks
  test_trio_*.py             their tests
install.ps1                  links skills/ into ~/.claude/skills
docs/                        the architecture docs, kept by the Architect
  adopting.md                this page
  harness-facts.md           the Claude Code behaviours the standard rests on, with sources
  seat-files.md              the seat file: format, claim, lock, limits
  path-classes.md            how a path gets its class, and the named limits
  trio-guard.md              the guards: each rule, its strength, the limits, the live-test record
  standard-vs-readme.md      where the standard and the README disagree, for the CEO to decide
  consults/                  the Architect's recorded advice, one file per consult
board/                       the working record of this repository's own trio
  BACKLOG.md                 the one backlog, ranked by the CTO
  briefs/                    one file per brief, from the CTO to the Team lead
  decisions/                 the CEO's recorded decisions
  reviews/                   the reviewers' verdicts, one per branch head
  state/                     each role's state file, rewritten at every hand-over
.claude/                     this repository's own trio, in the shape of STANDARD §12
  skills/                    the three role skills and their hand-over skills
  agents/                    the worker and reviewer definitions
  trio.json                  path classes and write allowlists, for the guards
  roleopt.json               the roles the gauge watches
  trio/PROFILE.md            the project profile: stack, commands, merge road, hard rules
CLAUDE.md                    what every session in this repository reads first
NOTICE, LICENSE              Apache-2.0, and the notice for the ideas adapted from Ponytail
```

A project that adopts the standard gets its own `.claude/` and board from `/trio`, shaped like the ones above
(STANDARD §12). It does not copy `skills/`: those stay here and reach it through the link.
