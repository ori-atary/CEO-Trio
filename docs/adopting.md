# Adopting CEO Trio: install, status and layout

The README says why CEO Trio exists and how to start ("Getting started"). This page holds the detail an adopter
needs around that: how to install it, what is built today and what is not, and where things live. It is kept by the
Architect and changes with every merge.

**As of 2026-12-11.**

## Install

**What you need:**
- Claude Code. The reference runs were on versions 2.1.340 to 2.1.345.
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
3. **Edit the installation profile,** `ceo-trio/LOCAL.md` in your Claude Code config folder (`~/.claude`, or the
   folder `CLAUDE_CONFIG_DIR` names). The installer creates it from `skills/trio/LOCAL.example.md` when you have
   none, with your interpreter filled in, and never edits one that exists. It is private and stays out of every
   repository. The skills read it from `~/.claude/ceo-trio/LOCAL.md` (their text names that path, not yet the
   config-folder variable), so with another config folder they still read the home one. Replace the `<...>`
   placeholders. It holds:
   - who the owner is and how they want to be told things;
   - the machine's rules, for example which Python interpreter to use;
   - one `json` block under the heading "Values the tools read": the interpreter, and for each seat its model id,
     context window and `--autocompact` value (the example leaves those two as placeholders until a live run has
     confirmed them; the model must have a 1,000,000-token window and Claude Code must be 2.1.340 or later). The
     launch line is `claude --model <id> --autocompact <tokens>`, then the role's command;
   - measured prices, and the harness behaviours verified on that machine.
4. **In the project you want to run,** open Claude Code at its root and run `/trio`. The README's "Getting started"
   takes it from there.

**What the installer does, exactly.** It links `skills/trio` and `skills/compaction-roleopt` into `skills/` of the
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

`--replace` moves what is in the way to `ceo-trio/backup-<date-time>/` in the config folder, then links. It is also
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
| The standard, v2.2 (`skills/trio/STANDARD.md`) | Published. v2.2 added the board contract, §13, on 2026-12-11. |
| The board contract in practice (STANDARD §13) | Not adopted yet, here or by `/trio`. This repository's board still has three roles writing the backlog, no page for the CEO and no cap check. |
| `/trio`: set up or audit a project's trio | Published. Its audit of an older trio has not been run in an adopting project yet. |
| `/compaction-roleopt` and the context gauge | Built and tested. The hand-over cycle ran end to end on 2026-12-10. Since 2026-12-11 the gauge reads each seat's capacity from the installation profile, says once in the window when it fails, and has a `status` command. See `docs/gauge-failures.md`. The cycle's end-to-end check on the current Claude Code version is in progress. |
| Seat files, written by the gauge | Built and tested; merged on 2026-12-11. See `docs/seat-files.md`. |
| The path-class module (`tools/trio_paths.py`) | Built and tested; merged on 2026-12-11. It decides whether a path is governing, CEO-gated, code or docs, for the guards and the merge tool. See `docs/path-classes.md`. |
| The role guard and the sub-agent guard (`tools/trio_guard.py`) | Built and tested; merged on 2026-12-11, with a live-test record from a fixture project. **Not armed** in this repository or anywhere else: arming changes governing files, which waits for the CEO's `/trio` window. Until then the roles' limits are policy the roles keep themselves. See `docs/trio-guard.md`. |
| The installer (`install.py`, with `install.ps1` as a Windows wrapper) | Built and tested; merged on 2026-12-11. See "Install" above. |
| The merge tool (`tools/merge.py`) | Built and tested; merged on 2026-12-11. **Not in use:** it refuses to run until the project's config lists seven path patterns, which arrive with the same governing change that arms the guards. Until then merges follow the standard's conditions by hand, as the project profile describes. See `docs/merge-tool.md`. |
| Measurement and the spend gate | Not built. |
| A guide for a project with an older trio | Not written. |

**Tests:** run `<python> -m pytest skills tools`; `tools/` holds the tools' and the installer's tests. There is no
CI. The count on `main` changes with every merge; the Architect records it after each: 1424 passed and 4 skipped at
`603cbe3`, on the reference machine, on 2026-12-11. The run took fifteen and a half minutes there, with other work
running on the machine. The merge tool's tests alone take seven minutes: each builds its own small repository.

**Platforms:** Windows 11 only today. The seat lock's macOS and Linux branch has never run (`docs/seat-files.md`,
"Limits"). The installer (`install.py`) is built and tested on Windows, and its tests pass in WSL (Ubuntu 26.04); no
Claude Code run has been made on Linux, and macOS stays documented as untested.

**Enforcement, said plainly.** The standard's invariants I1 to I8 are meant to be held by the guards. The guards
exist and are armed nowhere yet, so none of them is enforced today. And once the guards are live, they stop drift
and accidents; they are not a security boundary (STANDARD §2).

**The harness behaviours all of this rests on** are in `docs/harness-facts.md`, each with its source, and with a list
of the questions still open.

## Layout

```
README.md                    the vision, written by the CEO
skills/                      what install.py links into ~/.claude/skills
  trio/
    STANDARD.md              the standard: the organisation, its authority and its process
    LOCAL.example.md         the public example of the installation profile
    SKILL.md                 /trio: sets a project up to the standard, or audits it
  compaction-roleopt/
    SKILL.md                 /compaction-roleopt: installs the in-place hand-over cycle
    roleopt_gauge.py         the context gauge and the seat claim: one hook script for every project
    test_roleopt_*.py        its tests
tools/                       the repository's own tools
  trio_paths.py              path classes, for the guards and the merge tool
  trio_guard.py              the role guard and the sub-agent guard, called from hooks
  merge.py                   the merge tool: accepts a branch into main on the standard's conditions
  test_trio_*.py             their tests
  test_merge.py              the merge tool's tests
  rename/                    the one-time rename to ATRIO: the name map, the script, the name check, their tests
  test_install.py            the installer's tests
install.py                   the installer: links the two skills, creates the profile, --uninstall
install.ps1                  Windows wrapper: takes the interpreter, calls install.py
docs/                        the architecture docs, kept by the Architect
  adopting.md                this page
  harness-facts.md           the Claude Code behaviours the standard rests on, with sources
  seat-files.md              the seat file: format, claim, lock, limits
  gauge-failures.md          the gauge: where its capacity comes from, and how a failure shows
  path-classes.md            how a path gets its class, and the named limits
  trio-guard.md              the guards: each rule, its strength, the limits, the live-test record
  merge-tool.md              the merge tool: its conditions, every refusal, the record formats
  standard-vs-readme.md      where the standard and the README disagree, for the CEO to decide
  architect-findings.md      the Architect's findings, for the CTO to rank
  migrating-to-atrio.md      the rename to ATRIO: what changes, how to move over and how to go back (planned)
  readme-atrio-draft.md      the README as it will read after the rename; it replaces README.md at the cut-over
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
