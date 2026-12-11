# Moving from CEO Trio to ATRIO: migration and recovery

CEO Trio is being renamed ATRIO. This page says what changes, how a machine and a project move over, how to go
back, and what to do when a step goes wrong. It is kept by the Architect.

**Status, 2026-12-11: planned.** Two steps are done: the repository is renamed on GitHub, and the installer's
migration is merged and tested on Windows and in WSL (`1258d00`). It is dormant: on today's names it finds nothing
to move. The rename itself, the cut-over and the folder's move are not done, and those sections describe the plan.
Each is checked against the rehearsal and the merged code as it lands, and this line changes then. The design and
its evidence are in `docs/consults/ceo-trio-20261211-4-1.md`.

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

The rename lands before the guards are switched on
(`board/decisions/2026-12-11-rename-before-arming.md`), so nothing is armed while names move.

Before it: the installer change is merged; the rename is a branch made by a script, and it passes the tests and the
name check; a rehearsal in a copy of the repository has passed.

1. **The repository is renamed on GitHub.** Done.
2. **Quiet point.** No lane in flight, no sub-agent running, every branch pushed, the open worktrees removed.
3. **The CTO and the Architect hand over to a new window,** and their windows close.
4. **The TL freezes `main`,** runs the rename script on that head and has the result reviewed.
5. **The CEO opens the governance window,** with `/trio`, while that command still exists. Then **the TL merges
   the rename,** with the CEO's go on the CEO-gated files, hands over, and its window closes.
6. **The governance window runs the installer,** so that `/atrio` exists on the machine. A project that has a
   seat folder moves it to its new place first (`.claude/trio/seats` to `.claude/atrio/seats`); this repository
   has none until the guards are armed.
7. **`/atrio` is made available.** It is typed in the governance window. If Claude Code does not find it there,
   `/reload-skills` is typed and then `/atrio` again; failing that, the CEO opens one fresh window for it. Which
   of the three was needed is recorded at the cut-over, with the Claude Code version.
8. **That window applies one governing patch:** the names under `.claude/`, the interpreter variable, and the
   guards, armed once under the new names. It then runs the guard's live test and sets the remote's new address.
9. **Checks, with no role window open:** the tests, the name check, the installer's dry run reporting no change,
   and one headless boot of each role command in the rehearsal copy.
10. **The folder on this machine** is renamed (below).
11. **The CEO opens three windows** and types `/atrio-cto`, `/atrio-architect` and `/atrio-tl`.

**Why every role window closes first.** A window keeps the role name it booted with. After the rename the gauge and
the guard no longer know that name: the gauge goes silent in that window, and an armed guard refuses it everything.

**The guards are armed only after** the guard doc had its "Locked out" section and the live test behind it. Both
exist since 2026-12-11 (`docs/trio-guard.md`; finding A9 in `docs/architect-findings.md`).

### The folder

The standard takes a project's name from its folder, so the folder follows the rename.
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
| every tool call in the project is refused | the guard's script cannot start | `docs/trio-guard.md`, "Locked out": the repair is made from a window one folder up |
| git does not find a worktree after the folder's rename | the worktree still points at the old path | `git worktree repair <worktree>` |
| the project's memory is missing after the folder's rename | Claude Code looks under the new path's name | copy the per-project folder as in "The folder", step 4 |
