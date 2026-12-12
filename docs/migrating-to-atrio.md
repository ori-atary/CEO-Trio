# Moving from CEO Trio to ATRIO: migration and recovery

CEO Trio was renamed ATRIO on 2026-12-12. This page says what changed, how a machine and a project move over, how
to go back, and what to do when a step goes wrong. It is kept by the Architect.

**Status, 2026-12-12: done in this repository.** The repository is renamed on GitHub; the installer's migration is
merged and tested on Windows and in WSL (`1258d00`); the rename is merged (`493cc59`); the guards are armed under the
new names (`393f487`); the folder on the reference machine is renamed; and the three role windows run under the new
commands. The record of the cut-over as run is `board/briefs/ceo-trio-20261211-4/cutover-record.md`. The design and
its evidence are in `docs/consults/ceo-trio-20261211-4-1.md`. Still open: the full rehearsal ran on Windows only. In
WSL only the installer's tests and probes ran, which the CTO waived for this cut-over alone (the brief's "Gate G6"
section); the full rehearsal there comes before any Linux claim.

## What changes and what stays

The rule: a name a program reads is renamed; the word in a sentence stays; a record keeps what it said. "ATRIO" in
capitals is the brand and the standard's name; "atrio" in lower case is every technical name.

| Old | New |
|---|---|
| CEO Trio, the CEO trio standard | ATRIO, the ATRIO standard |
| the repository `CEO-Trio` | `atrio` |
| `/trio`, `skills/trio/` | `/atrio`, `skills/atrio/` |
| the profile folder `<config>/ceo-trio/` | `<config>/atrio/` |
| `.claude/trio.json`, `.claude/trio/` in a project | `.claude/atrio.json`, `.claude/atrio/` |
| the guard and path tools, and the interpreter variable in hook commands | the same names with `atrio` |
| this repository's role commands, `/ceo-trio-cto` and the rest | `/atrio-cto`, `/atrio-architect`, `/atrio-tl` |

**Kept:**
- `/compaction-roleopt`, `.claude/roleopt.json` and the gauge's state folder. They hold no old name, and every
  project's gauge hooks reach the gauge through that skill's link.
- History: old briefs, reviews, decisions, consults, branch names and brief ids keep the old name.
- "trio" as a word for the three roles.

`<config>` is your Claude Code config folder: `~/.claude`, or the folder `CLAUDE_CONFIG_DIR` names.

## The repository's address

The repository is now `atrio` under the same owner. GitHub redirects the old address for the web pages and for
`git clone`, `fetch` and `push` (GitHub's docs, "Renaming a repository"; seen here: a push to the old address went
through and printed the new one). To stop relying on the redirect:

```
git remote set-url origin <the new address>
```

The redirect ends if anyone creates a repository under the old name, so none may be created.

## A machine with the old install

The installer's part is merged and was read against its code; the detail is in `docs/adopting.md`, "Two
generations of names".

1. In your checkout, `git pull`. From this moment until step 2, `/trio` is gone on the machine: its link points at
   a folder the checkout no longer has. The gauge keeps working.
2. Run the installer from the checkout: `<python> install.py`. Add `--dry-run` first to see the plan only.

The installer makes the machine match the checkout it is run from:
- it renames the profile folder from the old name to the new one, in one step, with everything inside;
- it then removes the old skill link, when that link is its own. The rename comes first, so a rename that fails
  leaves the old install whole;
- it links `/atrio`, and keeps the gauge's link;
- it prints what it changed. A second run changes nothing.

One case stops the whole run, with or without `--replace`: something that is not the installer's own sits at the
old skill's place (another checkout's link, or a real folder) while the old profile folder is still there. Moving
the profile would break that other install, so nothing is changed and the message says how to get past it.

It never edits the profile's text, a settings file or a hook entry. A failed check changes nothing.

**Going back** is the same command: put the checkout back on the old commit and run the installer again. It
converges on whatever checkout it is run from, so there is no separate undo.

## A project set up under the old name

`/atrio` has no mode that migrates an old project. This repository is the only project known to carry the old
names. If yours does:
1. Rename `.claude/trio.json` to `.claude/atrio.json`, and the folder `.claude/trio/` to `.claude/atrio/`.
2. Run `/atrio` in the project. Its audit is where any name it still finds wrong gets reported, and it changes
   nothing before your go.

Your role commands are named after your project's folder, not after this product, so they do not change.

## This repository's own cut-over

It ran on 2026-12-12, on Claude Code 2.1.346 and Windows 11, and every check passed. The governance window's own
record is `board/briefs/ceo-trio-20261211-4/cutover-record.md`. The runbook it followed is
`docs/atrio-cutover-runbook.md`, kept as a record: it has each step's check and undo, and it uses the names of
before the rename. The record numbers its steps by that runbook (1 to 13); the steps below are this page's own.

The rename landed before the guards were switched on
(`board/decisions/2026-12-11-rename-before-arming.md`), so nothing was armed while names moved.

Before it: the installer change was merged; the rename was a branch made by a script, and it passed the tests and
the name check; a rehearsal in a copy of the repository had passed three times on Windows.

1. **The repository was renamed on GitHub.**
2. **Quiet point.** No lane in flight, no sub-agent running, every branch pushed, the open worktrees removed.
3. **The CTO and the Architect handed over to a new window,** and their windows closed.
4. **The TL froze `main`,** ran the rename script on that head and had the result reviewed.
5. **The CEO opened the governance window** before the rename merged. It wrote the interpreter variable, under its
   new name, into the untracked local settings, and the CEO then closed and reopened it: a hook sees a mid-session
   edit of that file's `env` block one call later than the shell does (`docs/harness-facts.md`), and a guard whose
   interpreter is missing refuses every call. Then **the TL merged the rename** (`493cc59`), with the CEO's go on the
   CEO-gated files, handed over, and its window closed.
6. **The governance window ran the installer,** after its dry run. It renamed the profile folder, removed the old
   skill link and linked `skills/atrio`; a second dry run reported no change. A project that has a seat folder moves
   it to its new place first (`.claude/trio/seats` to `.claude/atrio/seats`); this repository had none, so none
   moved.
7. **`/atrio` became available in the same window, by itself.** About a minute after the install the session did not
   know the skill; about two minutes after it, the session listed it and it loaded. Neither `/reload-skills` nor a
   fresh window was needed. The window invoked it through its skill tool; typing the command was not tried. So the
   governing skill could be started by the model, not only by the CEO's typing: the guards do not depend on which
   it was (`docs/atrio-guard.md`, "Named limits"). Since `e9bb4ee` the skill is set so that the model does not
   start it; that flag is not yet tested live on the installed Claude Code.
8. **That window applied one governing patch** (`393f487`): the 15 paths under `.claude/` and nothing else, with the
   new names and the guards, armed once. It then ran the lock-out live test and set the remote's new address.
9. **Checks, with no role window open:** the tests (2351 passed, 3 skipped), the name check, the installer's dry
   run reporting no change, and one headless boot of each role command. The live runs were made in a throwaway clone
   of `main` outside the project, not in the rehearsal copy and not in the real checkout, and the boots were
   narrowed to the refused write, the state file and the seat file.
10. **The folder on this machine** was renamed (below).
11. **The CEO opened three windows** and typed `/atrio-cto`, `/atrio-architect` and `/atrio-tl`. Each boot's test
    write under `.claude/` was refused with a reason naming the governing path, and each seat file named its window
    at generation 1.

**Why every role window closed first.** A window keeps the role name it booted with. After the rename the gauge and
the guard no longer know that name: the gauge goes silent in that window, and an armed guard refuses it everything.

**The guards were armed only after** the guard doc had its "Locked out" section and the live test behind it. Both
exist since 2026-12-11 (`docs/atrio-guard.md`; finding A9 in `docs/architect-findings.md`).

### The folder

The standard takes a project's name from its folder, so the folder follows the rename. Here it was renamed on
2026-12-12, after the checks of step 9, from a plain window opened one folder up. That window closed before it
wrote a record, so the CTO rebuilt one from what can still be read on disk and in git:
`board/briefs/ceo-trio-20261211-4/cutover-record-stage2.md`. It shows the result of steps 1, 3 and 4 below: the
checkout is the new folder, both skill links were remade and resolve into it, and the per-project folder exists
under the new name with the old one left in place. No worktree was left to repair. It does not show whether the
installer was given `--old-checkout`, its second dry run, or the trust question of step 5.
1. It is renamed from a window opened one folder up. Windows refuses to rename a folder that a running program
   works in (tested).
2. `git worktree repair` mends any worktree left (tested: without it, git no longer finds the worktree).
3. The installer is run again with `--old-checkout <the old path>`, so that it knows the two broken links are
   its own and remakes them.
4. Claude Code keeps a project's memory and transcripts under a name made from the folder's path. That folder is
   copied to the new path's name, and the old one is left in place.
5. Claude Code asks once whether it trusts the new folder.

## Going back

No role window is open during any of this.

**The cut-over, steps 5 to 8.** The order matters once the guards are armed: the settings file names the guard's
script, and if the script's name goes back while the settings still name the new one, every call in the project is
refused.
1. The CEO's window takes the governing patch out first. That also switches the guards off.
2. The rename's merge is reverted.
3. The installer is run once in the reverted checkout.
4. What git does not track goes back by hand, since a revert does not reach it: the interpreter variable in the
   local settings file, and the seat folder if it was moved.

The GitHub rename can stay; the old address redirects.

**The folder.** Rename it back, then run the installer with `--old-checkout <the path it had while renamed>`.
Without that option the installer sees two broken links it does not know and refuses. Nothing else changed.

## When a step goes wrong

| What you see | What it means | What to do |
|---|---|---|
| `/atrio` is not found after `git pull` | the installer has not run since | run the installer |
| the installer refuses and changes nothing | something that is not its own sits where a link goes | read what it printed; `--replace` moves the thing to a backup folder and links |
| the installer says both profile folders exist | it will not choose between two profiles | keep one, move the other away, run it again |
| the installer fails while renaming the profile folder | a program has something open inside the old profile folder (seen on Windows). Nothing was removed: the old link and the profile are as they were | close what holds the folder and run the installer again; it finishes from where it stopped |
| the installer reports a broken link it does not know, after a folder was renamed | the link points at the checkout's former path | run it with `--old-checkout <the former path>` |
| the installer stops because the old skill link belongs to another checkout | two installs share one profile folder, and moving it would break the other | remove the other install from its own checkout (`--uninstall`), then run this one again |
| the installer stops because a real folder sits at the old skill's place | it is not a link, so not something the installer made, and `--replace` does not apply to it | move that folder away by hand, then run the installer again |
| the gauge says nothing in a role window | the window was not booted with the new role command | type the role command; the gauge's `status` command shows what it sees |
| every tool call in the project is refused | the guard's script cannot start | `docs/atrio-guard.md`, "Locked out": the repair is made from a window one folder up |
| git does not find a worktree after the folder's rename | the worktree still points at the old path | `git worktree repair <worktree>` |
| the old folder is back after the rename, holding one settings file | a desktop Git client was still pointed at the old path and wrote its per-repository settings there (seen here, in the second the folder moved) | point the client at the new folder, then delete the old one; it holds no project content |
| the project's memory is missing after the folder's rename | Claude Code looks under the new path's name | copy the per-project folder as in "The folder", step 4 |
