# Adopting ATRIO: install, status and layout

The README says why ATRIO exists and how to start ("Getting started"). This page holds the detail an adopter
needs around that: how to install it, what is built today and what is not, and where things live. It is kept by the
Architect and changes with every merge.

**As of 2026-12-12.**

## Install

**What you need:**
- Claude Code. The reference runs were on versions 2.1.340 to 2.1.346.
- Git, and on Windows Git Bash: the hooks are registered to run in `bash`.
- Python 3.13 or later, for the context gauge, the tools and the installer. They use the standard library only
  and are tested on Python 3.14.
- Windows 11 is the only platform with full tests and use; Linux in WSL has had the installer's tests only (below, and
  "Status").

**Steps:**
1. **Clone this repository** and leave that checkout on `main`.
2. **Run the installer** from the checkout, with the Python you want the tools to use:
   `<python> install.py` (on Windows also `.\install.ps1 -Python <python>`, which calls it). It checks first, prints
   its plan, then acts; a failed check changes nothing. Add `--dry-run` to see the plan only.
3. **Edit the installation profile,** `atrio/LOCAL.md` in your Claude Code config folder (`~/.claude`, or the
   folder `CLAUDE_CONFIG_DIR` names). The installer creates it from `skills/atrio/LOCAL.example.md` when you have
   none, with your interpreter filled in, and never edits one that exists. It is private and stays out of every
   repository. The skills read it from `~/.claude/atrio/LOCAL.md` (their text names that path, not yet the
   config-folder variable), so with another config folder they still read the home one. Replace the `<...>`
   placeholders. It holds:
   - who the owner is and how they want to be told things;
   - the machine's rules, for example which Python interpreter to use;
   - one `json` block under the heading "Values the tools read": the interpreter, and for each seat its model id,
     context window and `--autocompact` value (the example leaves those two as placeholders until a live run has
     confirmed them; the model must have a 1,000,000-token window and Claude Code must be 2.1.340 or later). The
     launch line is `claude --model <id> --autocompact <tokens>`, then the role's command;
   - measured prices, and the harness behaviours verified on that machine.
4. **In the project you want to run,** open Claude Code at its root and type `/atrio` yourself. The README's "Getting started"
   takes it from there.

**What the installer does, exactly.** It links `skills/atrio` and `skills/compaction-roleopt` into `skills/` of the
config folder: a directory junction on Windows (no privilege needed), a symbolic link elsewhere. It creates the
profile if none exists. It changes nothing else: no settings, no hooks, no other skill. It prints what it changed.

**Two generations of names.** The installer knows the old names (`skills/trio`, profile folder `ceo-trio/`) and
the new ones (`skills/atrio`, profile folder `atrio/`), and makes the machine match the checkout it is run from.
Run in a checkout of the other generation, it works in this order:
1. it renames the other generation's profile folder to this one's name, in one rename. If both folders exist it
   changes nothing and says so;
2. it removes the other generation's skill link, when that is a link to this checkout's own folder. The rename
   comes first, so a rename that fails leaves the old install whole, and running the installer again finishes;
3. it makes its links.

So "pull, run it" migrates, and "put the checkout back, run it" undoes. `--old-checkout <path>` names a checkout
folder that has since been renamed: links that point into it count as ours and are remade.

**One case stops the whole run,** `--replace` or not: something that is not ours sits at the other generation's
skill path, and the other generation's profile folder is still there. Moving that folder would break the other
install, so nothing is changed. If the thing is another checkout's link, the way past is `--uninstall` from that
checkout, or `--old-checkout` if that checkout was only renamed. If it is a real folder, move it away by hand.
See `docs/migrating-to-atrio.md`.

**Checks, before any change:** Python 3.13 or later (the tests run on 3.14 only), `git`, `claude` (a version older
than 2.1.340, the lowest verified, is a warning), and on Windows Git for Windows' own `bash`.

**What is in the way.** At `skills/<name>` of the config folder:

| Found | Install | `--uninstall` |
|---|---|---|
| nothing | links it | nothing to do |
| a link to this checkout | no change | removes it |
| a real folder, or a link elsewhere | refuses, changes nothing, exits non-zero | leaves it, says so |

`--replace` moves what is in the way to `atrio/backup-<date-time>/` in the config folder, then links. It is also
the way to upgrade a copied install made by the old script. Running the installer again is safe.

**What the link means.** The skills on the machine are this checkout's files, not a copy.
- **Update:** `git pull` in the checkout updates every project on the machine at once. Nothing to re-run.
- A branch checked out there changes every project at once, so work on a branch happens in a git worktree.
- **Remove:** `<python> install.py --uninstall`. It removes only links that point into this checkout (never a
  folder's contents) and lists what stays: the profile and backups, the gauge's state folder, and in each project
  the hook entries in `.claude/settings.local.json`, `.claude/roleopt.json`, the role skills and the board. Until a
  project's hook entries are removed, its prompts show a failed-hook notice. The installer keeps no list of
  projects, so it cannot remove them for you.
- **Another config folder:** set `CLAUDE_CONFIG_DIR`, or pass `--config-dir`. Whether Claude Code then loads skills
  from that folder is not yet shown (`docs/harness-facts.md`).

**Supported today.**
- **Windows 11 with Git for Windows:** built and tested.
- **Linux in WSL:** the installer and its tests ran there once, on 2026-12-11 (below). What was *not* shown: that Claude
  Code loads a skill through a symbolic link, and any use of a hook or role on Linux. Both need a signed-in `claude`.
  Treat Linux as "installs and tests pass", not "supported end to end".
- **macOS:** untested. It would use the same symbolic-link branch as Linux.

**What ran in WSL.** A fresh Ubuntu 26.04.1 LTS distribution (WSL 2), created for the purpose; Python 3.14.4 and git
2.53.0 from the distribution's packages (`python3-pytest` for the tests); the `claude` CLI from Anthropic's native
installer, version 2.1.345, never signed in. As an ordinary user, in a clone of the branch, with a temporary config
folder and a clean `PATH` (WSL otherwise appends the Windows `PATH`, where a Windows `git` could be found):

```
python3 install.py --config-dir <tmp>              # prerequisites ok; two symlinks and a profile created; exit 0
python3 install.py --config-dir <tmp>              # "Nothing changed: everything was already in place."
python3 install.py --uninstall --config-dir <tmp>  # both links removed; profile and folders stay
python3 -m pytest skills tools -q -p no:cacheprovider
51 passed in 21.20s
```

The head of that first run was not recorded. The commit that recorded it (`1e3ed8c`) changed only this page, and the
commit before it (`e27e1aa`) is the installer's first. Lane I's reviewer re-ran the tests at `e3cbe05f` in the same
distribution: 55 passed.

Each link pointed at its skill folder in the checkout (`ls -l`), and the profile held `/usr/bin/python3`. Nothing
in the installer needed a change for Linux.

**One rule for the windows.** Launch the three role windows in the same permission mode. A window in another mode
holds messages from the others for its user's approval (`docs/harness-facts.md`).

## Status

Nothing here is called built before it is merged and its tests pass.

| Part | State |
|---|---|
| The standard, v2.3 (`skills/atrio/STANDARD.md`) | Published. v2.2 added the board contract, §13, on 2026-12-11. v2.3, in force since 2026-12-12, is the rename to ATRIO; no rule changed. |
| The board contract in practice (STANDARD §13) | Partly adopted here, not yet by `/atrio`. Since the guards are armed, only the CTO's window can write the backlog (`write_allowlist` in `.claude/atrio.json`). This repository's board has no page for the CEO and no cap check yet. |
| `/atrio`: set up or audit a project's trio | Published. Since 2026-12-12 (`e9bb4ee`) it is the CEO's own command: it is set so that the model does not start it (the flag is not yet tested live on the installed Claude Code), its sub-agents read and draft while the window writes, it writes no guard hook and touches no existing one, and it ends with a report in four parts: installed and verified, installed but unverified, unavailable, policy only. Its audit of an older trio has not been run in an adopting project yet. |
| `/compaction-roleopt` and the context gauge | Built and tested. The hand-over cycle ran end to end on 2026-12-10. Since 2026-12-11 the gauge reads each seat's capacity from the installation profile, says once in the window when it fails, and has a `status` command. See `docs/gauge-failures.md`. The cycle's end-to-end check on the current Claude Code version is in progress. |
| Seat files, written by the gauge | Built and tested; merged on 2026-12-11. In use in this repository since 2026-12-12: each role window's command wrote its seat file at generation 1, and the armed role guard checks each write, shell command, spawn and message against it. See `docs/seat-files.md`. |
| The path-class module (`tools/atrio_paths.py`) | Built and tested; merged on 2026-12-11. It decides whether a path is governing, CEO-gated, code or docs, for the guards and the merge tool. See `docs/path-classes.md`. |
| The role guard and the sub-agent guard (`tools/atrio_guard.py`) | Built and tested; merged on 2026-12-11, with a live-test record from a fixture project. **Armed in this repository since 2026-12-12** (`393f487`), by the governing patch applied in the CEO's `/atrio` window at the cut-over to ATRIO. The evidence is `board/briefs/ceo-trio-20261211-4/cutover-record.md`: a worker's governing write refused, a broken guard blocking every call and repaired from one folder up, and a headless boot of each role refused its test write. Each of the three role windows then tested its own refusal at its boot. What has been seen live and what rests on tests alone is under "Enforcement, said plainly" below. See `docs/atrio-guard.md`. |
| The guards and the merge tool in another project | **Not available.** Nothing carries the scripts into a project other than this one: the hook names a script in the project's own tree, and the installer links only the two skills. Until that is decided and built (finding A12 in `docs/architect-findings.md`; backlog item 24), a project set up by `/atrio` gets the roles and the gauge, and every limit on its roles is policy. `/atrio` writes no guard hook, there or anywhere, and its report lists the guards, the merge tool and seat fencing as "unavailable": a hook whose script is missing would refuse every call. |
| The installer (`install.py`, with `install.ps1` as a Windows wrapper) | Built and tested; merged on 2026-12-11. See "Install" above. |
| The merge tool (`tools/merge.py`) | Built and tested; merged on 2026-12-11. It refuses to run until the project's config lists seven path patterns. This repository's config has them since 2026-12-12 (`393f487`, the governing change that armed the guards), so the tool is the merge road. **In use since 2026-12-12:** its first merge (`4fd5198`) carried the cut-over runbook and the rehearsal tool, under a review verdict, with the suite green on the merge result; its second (`e9bb4ee`) carried a CEO-gated file under the CEO's recorded go. The rename before them was the last merge made by hand. A run needs `main` kept still for the suite's fourteen minutes, and one was lost to a board commit. Waivers have run only in its tests. See `docs/merge-tool.md`. |
| Measurement and the spend gate | Not built. |
| A guide for a project with an older trio | Not written. |

**Tests:** run `<python> -m pytest skills tools`; `tools/` holds the tools' and the installer's tests. There is no
CI. The count on `main` changes with every merge; the Architect records it after each: 2387 passed and 3 skipped at
`e9bb4ee`, on the reference machine, on 2026-12-12 (the merge tool's own required check, in that commit's message;
the 3 are file names Windows refuses). The run took thirteen minutes and forty-seven seconds there. The merge tool's tests alone take about seven minutes: each builds its own
small repository.

**Platforms:** Windows 11 only today. The seat lock's macOS and Linux branch has run only in its tests, in WSL; no
window has claimed a seat there, and it has never run on macOS (`docs/seat-files.md`, "Limits"). The installer (`install.py`) is built and tested on Windows, and its tests pass in WSL (Ubuntu 26.04); no
Claude Code run has been made on Linux, and macOS stays documented as untested.

**Enforcement, said plainly.** The standard's invariants I1 to I8 are meant to be held by the guards. In this
repository the guards are armed since 2026-12-12. "Armed" means the hooks are in place and the script answers; how
far each invariant has been seen to hold differs:
- **Seen live in this repository's own windows:** a role's Write to a governing path refused, in each of the three
  role windows at boot.
- **Seen live in a clone or a fixture, headless:** a worker's Write and shell redirect into `.claude/` refused, and
  its `git merge` and its push to `main`; a reviewer's write inside the repository and its commit refused; a role's write to code and to another role's state
  file refused; a replaced holder's write and Agent spawn refused (`docs/atrio-guard.md`, "Live test record" and
  "At the cut-over"). The fixture runs were on the names of before the rename.
- **Resting on unit tests only:** a replaced holder's message refused; the role guard for `NotebookEdit` and
  `MultiEdit`; every rule that reads a shell command's text beyond those above. Whether the role skill's hook
  fires at all for the tool names the docs do not list is an open question (`docs/harness-facts.md`).
- **Not judged by any guard:** a main window in which no role hook is active. That is where governing changes are
  made, and the guards cannot tell the CEO's `/atrio` window from another such window
  (`docs/atrio-guard.md`, "Named limits").

Shell commands get a drift guard that reads the command's text, never more. I5 rests on the merge tool, which has
made one merge so far; the standard calls that a drift guard. I7 is policy only. In any other project none of this
is in place (the row above). And armed guards stop drift and accidents; they are not a security boundary
(STANDARD §2).

**The harness behaviours all of this rests on** are in `docs/harness-facts.md`, each with its source, and with a list
of the questions still open.

## Layout

```
README.md                    the vision, written by the CEO
skills/                      what install.py links into ~/.claude/skills
  atrio/
    STANDARD.md              the standard: the organisation, its authority and its process
    LOCAL.example.md         the public example of the installation profile
    SKILL.md                 /atrio: sets a project up to the standard, or audits it
  compaction-roleopt/
    SKILL.md                 /compaction-roleopt: installs the in-place hand-over cycle
    roleopt_gauge.py         the context gauge and the seat claim: one hook script for every project
    test_roleopt_*.py        its tests
tools/                       the repository's own tools
  atrio_paths.py             path classes, for the guards and the merge tool
  atrio_guard.py             the role guard and the sub-agent guard, called from hooks
  merge.py                   the merge tool: accepts a branch into main on the standard's conditions
  test_atrio_*.py            their tests
  test_merge.py              the merge tool's tests
  rename/                    the one-time rename to ATRIO: the name map, the script, the name check, their tests
  rehearsal.py               rehearses the cut-over's mechanical steps in a fixture, and undoes them
  test_rehearsal.py          its tests
  test_install.py            the installer's tests
install.py                   the installer: links the two skills, creates the profile, --uninstall
install.ps1                  Windows wrapper: takes the interpreter, calls install.py
docs/                        the architecture docs, kept by the Architect
  INDEX.md                   where each kind of knowledge lives: start here
  adopting.md                this page
  harness-facts.md           the Claude Code behaviours the standard rests on, with sources
  seat-files.md              the seat file: format, claim, lock, limits
  gauge-failures.md          the gauge: where its capacity comes from, and how a failure shows
  path-classes.md            how a path gets its class, and the named limits
  atrio-guard.md             the guards: each rule, its strength, the limits, the live-test record
  merge-tool.md              the merge tool: its conditions, every refusal, the record formats
  standard-vs-readme.md      where the standard and the README disagree, for the CEO to decide
  architect-findings.md      the Architect's findings, for the CTO to rank
  migrating-to-atrio.md      the rename to ATRIO: what changed, how to move over and how to go back
  atrio-cutover-runbook.md   the runbook this repository's cut-over followed, kept as a record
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
  atrio.json                 path classes and write allowlists, for the guards and the merge tool
  settings.json              the hook that runs the sub-agent guard on every tool call
  roleopt.json               the roles the gauge watches
  atrio/PROFILE.md           the project profile: stack, commands, merge road, hard rules
CLAUDE.md                    what every session in this repository reads first
NOTICE, LICENSE              Apache-2.0, and the notice for the ideas adapted from Ponytail
```

A project that adopts the standard gets its own `.claude/` and board from `/atrio`, shaped like the ones above
(STANDARD §12). It does not copy `skills/`: those stay here and reach it through the link.
