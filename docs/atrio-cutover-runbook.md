# Cut-over runbook (brief ceo-trio-20261211-4, lane N5)

Status: this is the runbook as used on 2026-12-12. What ran, and where it differed, is in
`board/briefs/ceo-trio-20261211-4/cutover-record.md`. Names and paths are as they were before the rename, except where a
line says otherwise. It was written from the consult's §3 (`docs/consults/ceo-trio-20261211-4-1.md`) as amended by
`board/decisions/2026-12-11-rename-before-arming.md`, by the Architect's point that the `/atrio` skill exists only
after the installer has run, and by the CTO's ruling `ceo-trio-20261211-4/cto/8` (the governance window opens with
`/trio` before the merge and drives the cut-over). The mechanical steps were rehearsed three times in a fixture of the frozen
main (`tools/rehearsal.py`, three clean runs ending PASS) and the guard's lock-out was drilled live. Each human act is the CEO's four only: opening a window, typing a role
command, giving one plain instruction, and closing holders.

Placeholders: `<PY>` is the interpreter named in the private installation profile, `<checkout>` the main checkout,
`<config>` the Claude Code config folder, `<patch>` the reviewed governing patch file, `<new-url>` the repository's new
address. The desk's machine rules (no `py`, `python` or `python3`; `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` on every pytest
run; a `timeout` on every command) hold in every step.

## What changed against the consult

- **No disarm step.** Nothing is armed before the cut-over (the order of 2026-12-11), so the consult's step 5 and its
  lock-out risk drop out. The guards are armed once, in step 9, under the new names.
- **One governing patch** carries N3 (the renames, the seat folder move, the settings variable) and lane D's content
  (arming, the nested and `.gitattributes` patterns, reviewer `no_merge`, the narrow live-test allow rule, the
  profile's test command, brief 3's allowlist change). It is applied once, in step 9.
- **The governance window opens with `/trio`, before the rename merges** (the CTO's ruling). It is not a role window.
  It drives the cut-over: it runs the installer against the real config folder, applies the one patch, sets the
  remote and arms the guards. No role window and no CEO terminal command runs the installer.
- **`/atrio` comes after the installer.** The skill is the link `<config>/skills/atrio`, which only the installer
  makes. Whether a running session picks up a skill installed after it started is not known for a new link or a junction: step 8 tries the three cases in order (`/atrio`, then `/reload-skills`, then a fresh window), and the cut-over records which one worked, with the Claude
  Code version. The harness checks the order the patch depends on (`window-ready`, the new skill linked, comes
  before `patch`).
- **The GitHub rename is already done** (the CEO, 2026-12-11). Step 1 is closed; the local remote is changed in step 10.
- The closed-window rule holds: no sub-agent runs from step 4 to step 12, and no role window is open from step 7 to step 13 (the CTO and the Architect retire in step 3; the TL's window closes after its merge in step 6).

## Before the window opens (the gate)

All of these are true, or the cut-over does not start. The CTO checks them and tells the CEO in plain words.

| # | Condition | Proof |
|---|---|---|
| G1 | N1 (the installer, two generations) is merged and reviewed | merge commit on `main`; its tests pass on Windows and in the WSL distribution |
| G2 | N2a's name map, rename script and name check are merged and reviewed | merge commit; the script's own tests |
| G3 | The governing patch (N3 + lane D) is reviewed under the new names | the reviewer's verdict names the patch's head |
| G4 | The "Locked out" section exists and its live test passed (backlog item 18, brief 1) | the test's recorded result; arming waits for it |
| G5 | N4's docs and the README draft are reviewed | verdicts; the README is the CEO's text and waits for the CEO's go |
| G6 | The rehearsal passed in a fixture, on Windows and in WSL, including the undo | `rehearsal.log` ends `RESULT: PASS`, kept with the brief |
| G8 | N2b (the merge tool reading `main_only`) and the last guard and rename fixes are merged; the freeze of step 4 waits for them | their merge commits on `main` |
| G7 | The CEO's gos are ready: the standard's new head (v2.3, "renamed; no rule changed"), `CLAUDE.md` re-bound to the new head (lane E), the "formerly CEO Trio" line | the CTO lists each with its branch and head |

## The cut-over, in order

"Undo" is what restores the step's state if the step fails or its check fails. The whole-cut-over undo is at the end.

| # | Who | Act | Check | Undo |
|---|---|---|---|---|
| 1 | the CEO | The GitHub repository is renamed to `atrio`. **Done 2026-12-11.** | `git ls-remote <new-url>` answers; a push to the old address prints the new one | rename back on GitHub (the old address redirects meanwhile); never create a repository under the old name, which ends the redirect |
| 2 | the TL, then the CTO confirms | **Quiet point.** No lane in flight, no sub-agent running, every branch pushed, open worktrees removed (`git worktree list` shows only `<checkout>`; `git worktree remove <path>` for each). No new brief starts. | `git worktree list`; `git branch -r` has nothing unpushed; the TL's report says "no sub-agent running" | nothing changed yet; resume work |
| 3 | the CTO and the Architect (the TL does the same in step 4) | Each hands over to a new window: state file rewritten and pushed (**converted to the new names as part of that rewrite**, see "The board files" below), then `handed-off --retire` (STANDARD §8, "To a new window"). The two windows are closed and **no new window is opened**. | each seat's state file on `main` names the head it was written at and passes the board-file check; the seat's gauge entry says retired | open the seat again with its role command (old names, still valid at this step) |
| 4 | the TL | **Freeze `main`, but only after N2b (the merge tool reading `main_only`) and the last guard and rename fixes have merged;** then record `git rev-parse origin/main` as the frozen head `F`. Run the rename script on `F`: `<PY> <script> <args>` in a fresh worktree on a new branch `issue/<rename-branch>`. It writes no `.claude/**`. The rename branch then carries **five CEO-gated pieces**: (a) the script's conversion, which includes `CLAUDE.md`; (b) lane E's `CLAUDE.md` change (branch `issue/ceo-trio-20261211-1-claude-md`, 33df433a, its go re-bound to the new head); (c) `CLAUDE.md`'s test command becoming `skills tools`; (d) a fourth piece: the temporary first line of `README.md` ("ATRIO is mid-rename: some commands and paths still use the old name until the switch-over.", live before the cut-over on the CEO's go d380d64) is **deleted**, and the README's three CEO-approved lines are checked unchanged (the diff of this piece is that one line removed, none added; `tools/rehearsal.py` checks this and skips when the line is absent); and (e) a fifth piece: the standard's version in `README.md` is set from v2.2 to v2.3 at the badge and in the "Project status and roadmap" line, because the rename script leaves both at v2.2 while the converted standard reads "v2.3, in force since <date>". **Check:** the README's version equals the standard's; any disagreement stops the step (`tools/rehearsal.py` checks this and fails loudly, and skips where a piece is absent). A fresh reviewer reads **one delta** (read by `git archive` or a detached worktree: once the guards are armed, reviewers are refused `git checkout`, `commit` and `merge` everywhere) (script output, plus lane E, plus the test line, plus the README line's deletion, against `F`, not a hand-made branch); the CEO's go is then given on that head. The TL then pushes its hand-over and its board conversions (as step 3) and **keeps its window open** for the merge. | the suite and the name check pass on the branch (`<PY> -m pytest skills tools -q -p no:cacheprovider`); the reviewer's verdict names the branch head | discard the branch and its worktree; `main` has not moved |
| 5 | (dropped) | There is no disarm: nothing is armed. | `.claude/settings.json` holds no sub-agent guard entry | not applicable |
| 5b | the CEO | **Open the governance window with `/trio`** (the old name, still valid): a plain Claude Code window in `<checkout>`. It stays open to step 11, except for the close and reopen of step 5c. It is not a role window and runs no sub-agent. | the window boots the `trio` skill | close the window |
| 5c | the governance window | **Set the interpreter variable, in this window, before the patch.** The window adds `ATRIO_PY` (the interpreter's full path) to the `env` block of the untracked `.claude/settings.local.json`. It is **added**, not renamed: no `TRIO_PY` exists today. Nothing is armed yet, so nothing is refused; and no role window edits `.claude/**`, which is governing. The CEO edits nothing and runs nothing: opening the window is the CEO's act. Writing `.claude/settings.json` in step 9 arms the guards at once, and with `ATRIO_PY` unset every hook exits 2 and locks the window out, so the variable must be live first. A Bash check shows the session's environment, not necessarily what a hook started later sees, and the docs do not say whether a hook sees a mid-session `env` edit; the tested case is a window started after the variable was written (`docs/harness-facts.md`). So: **the window writes the variable, then the CEO always closes and reopens `/trio`** (the usual act, not only on a failed check). **The reopened window checks it from Bash:** `"$ATRIO_PY" -c "print(1)"`, and only when it prints `1` is the patch applied. Which road worked is not a branch to decide: the reopen always happens. | `"$ATRIO_PY" -c "print(1)"` prints `1` from Bash in the window | remove the `ATRIO_PY` line |
| 6 | the TL, with the CEO's go | **Merge the rename branch** through the merge tool, by the road in `.claude/atrio.json` (**a merge commit**: board pushes after the frozen head `F` mean `main` has moved, so it is not a fast-forward), with the CEO's go on the CEO-gated files (the standard, the skills, `CLAUDE.md`), bound to the reviewed head of step 4's one delta. The merge stays with the TL under STANDARD §6, and nothing is armed at this point. It is the TL's last act: it then closes its window (its board files were converted in step 4). **Failure branch:** if the merge fails or needs a fold, the TL does not improvise; it stops, keeps its window open, and reports to the governance window before anything else moves. | `<checkout>` is on `main` at the merge commit; `git status` clean; `skills/atrio` exists and `skills/trio` does not | `git revert -m 1 <merge>` pushed through the same road; then step 7 below is run on the reverted checkout |
| 7 | the governance window | **First, move the seat folder if it exists** (`.claude/trio/seats` to `.claude/atrio/seats`; this checkout has none today, since the gauge makes it only once armed), at once after the merge. A folder the gauge made holds its own `.gitignore` and stays ignored wherever it sits; a folder without one would show as untracked after the merge, as the rehearsal showed, so stage by explicit path, never `-A` or `.`. **Then run the installer in the merged checkout:** `<PY> install.py --dry-run`, read the plan (it removes the old skill link, renames the profile folder `<config>/ceo-trio/` to `<config>/atrio/`, makes `<config>/skills/atrio`), then `<PY> install.py`. Both run against the real config folder, which is why the rehearsal must have passed (G6). | if a seat folder existed, it is under `.claude/atrio/seats`, and `git status` shows nothing untracked; `<config>/skills/atrio` is a link into `<checkout>/skills/atrio`; `<config>/skills/trio` is gone; `<config>/atrio/LOCAL.md` exists; `compaction-roleopt` link intact; a second `--dry-run` reports no change | move the seat folder back (if it was moved), put the checkout back (step 6's undo) and run `<PY> install.py` again: the installer converges on the checkout it is run from, so this restores the old links and the old profile folder |
| 8 | the governance window, then a fresh window only if needed | **Make `/atrio` available. Tried in order at the cut-over.** Claude Code is documented to watch the skill folders (not with `--bare`), so a skill added to the personal skills folder takes effect in a running session, and `/reload-skills` scans again and reports what it added. Not documented: whether the watcher sees a newly made link, and junctions on Windows at all. So, in order: **(A) type `/atrio` in the governance window.** **(B) If it is not found, type `/reload-skills`,** read what it reports, then type `/atrio` again. **(C) Only if that fails, the CEO opens one fresh window in `<checkout>`** and types `/atrio` there; the governance window hands the drive over and closes. The cut-over records which of A, B and C worked, with the Claude Code version. | `/atrio` boots (its skill text loads). If still unknown after C, stop: the installer did not run or failed (re-check step 7) | close the window |
| 9 | the `/atrio` window (the governance window unless step 8 needed C) | **The variable is live (step 5c: `"$ATRIO_PY" -c "print(1)"` printed `1`, in the reopened window). Only then apply the one governing patch** `<patch>` (N3 and lane D), from the reviewed branch `issue/ceo-trio-20261211-4-governing-3`, **pinned at head `9436e34a`**, the governing files only (`.claude/**` and the like). **Producing `<patch>`:** `git fetch`, then `git rev-parse origin/issue/ceo-trio-20261211-4-governing-3` must print a sha starting `9436e34a` (a different head is a stop), then `git diff origin/main...9436e34a -- .claude > <patch>` (the branch's own changes against its fork point; 886 lines, 15 files in the rehearsal). **Checking it:** `git diff --stat` of that diff names exactly those 15 `.claude` paths and nothing else; `git apply --check --index <patch>` passes; after `git apply --index <patch>` the staged `.claude/` equals the reviewed head's, which `git diff --cached --quiet 9436e34a -- .claude` proves (no output, exit 0). Then commit and push through the merge road. **Applying the patch is the arming:** it writes `.claude/settings.json`, and the guards run from that moment, once, under the new names. Run the "Locked out" live test (headless `claude -p`, within its stated budget): **each live run is announced to the CTO with its cap and approved by the CEO in that window before it starts.** If the variable is unset anyway and the window is locked out, the recovery is the first road (a window one folder up), per "Locked out" in `docs/atrio-guard.md`. | the patch checks and applies clean, and `git diff --cached --quiet 9436e34a -- .claude` passes before the commit; `git status` clean after the commit; `.claude/atrio.json` and `tools/atrio_guard.py` exist; the guard's script starts on the merge result (N2b's check); the live test passes | the patch is the arming, so there is no undo "before arming" once it is applied. Before it is applied: nothing is armed, nothing to undo (remove the variable of step 5c if the cut-over stops). After it is applied: disarm first (remove the guard's entries from `.claude/settings.json`, from a window outside the project folder if the project is locked), then revert the patch commit and move the seat folder back if it was moved; arming is the only step that can lock the project |
| 10 | the `/atrio` window | **Point the remote at the new address:** `git remote set-url origin <new-url>` and `git fetch`. | `git remote -v` shows `<new-url>`; `git fetch` succeeds | `git remote set-url origin <old-url>` (it redirects) |
| 11 | the `/atrio` window | **Checks, with no role window open:** the suite; the name check; `<PY> install.py --dry-run` reports no change; one headless boot of each role command in a fixture copy outside the repository, each with `--max-budget-usd` and a timeout, **in the default config folder** (as the lock-out drill did; a scratch config folder holds no login), **each announced to the CTO with its cap and approved by the CEO in that window**; `tools/rehearsal.py --boot-role` builds the same arguments only, and under a scratch config folder it has no login. | each check's literal PASS line is pasted into the cut-over record; each boot reaches its state-file read and its refused-write test, and the refusal's reason **names the governing path**; a "no seat file" refusal does not count as a pass | any failure: go to the whole-cut-over undo |
| 12 | the CEO, then a plain window one folder up | **Stage 2, the folder** (or skip it for now). The CEO closes every holder (listed next), then opens a **plain Claude window one folder up** (a window with no role, and no `ATRIO_PY`) and gives it one plain instruction: "run stage 2 of the ATRIO cut-over runbook". **That window runs every command below itself,** reading `<PY>` from the private installation profile; the CEO types no shell command. **The holders the CEO closes first, by name,** because Windows refuses to rename a folder that any program holds (error 32, tested): every role window (CTO, Architect, TL and the governance window); any VS Code window with the folder open; any terminal whose working folder is inside it; any File Explorer window showing it. Then, from that window, rename `<checkout>`'s folder to the new lower-case name (`atrio`); `git worktree repair <path>` for each worktree left (none after step 2; the rehearsal keeps one, to exercise the repair); run `<PY> install.py --old-checkout <old path>`, so the installer knows the dangling links are its own and remakes them; copy Claude Code's per-project folder, `<config>/projects/<key of the old path>`, to `<config>/projects/<key of the new path>` (copy, never move). **The key** is the path with every character that is not an ASCII letter or digit replaced by `-` (Claude Code's docs show `/home/user/work/my-repo` kept under `projects/-home-user-work-my-repo`; on Windows `C:\Users\a\.claude\x` becomes `C--Users-a--claude-x`; `tools/rehearsal.py project_key` holds the rule and its test examples; underscores and non-ASCII characters are not covered by the evidence). The CEO answers the one folder-trust question at the first launch of a window in the new path. | `git worktree list` resolves from the main side and from each worktree; every skill link resolves into the new path and none dangles; a second `install.py --dry-run --old-checkout <old path>` reports no change; the memory file is found under the new key and the old key is intact (`tools/rehearsal.py` rehearses all of this in a fixture, with one worktree) | rename the folder back; `git worktree repair <path>` again; `<PY> install.py --old-checkout <the new path>`; remove the copied `projects/<new key>` (the old key was never touched); the config then equals its state before step 12 (rehearsed) |
| 13 | the CEO | **Open three windows** (the governance window is closed first) with the launch lines from the private profile, and type `/atrio-cto`, `/atrio-architect` and `/atrio-tl` (one each). Each claim raises its seat's generation; each boot reads its state file and tests its guard with one write it must refuse; each role checks in with the others. | each role's first report names its seat, its generation and its guard's refusal, and that refusal's reason names the governing path (a "no seat file" refusal is not a pass); the gauge's status command shows all three | close the three windows and run the whole-cut-over undo |

## One road per path class

- **Governing files** (`.claude/**` and the like): only the governance window applies them (step 9), from the reviewed
  branch `issue/ceo-trio-20261211-4-governing-3`, pinned at `9436e34a`.
- **CEO-gated files** (the standard, the skills, `CLAUDE.md`): only the TL merges them (step 6), on the CEO's go bound
  to the reviewed head of the rename branch.
- **Board files:** each role converts its own, below.

## The board files

The rename script never touches `board/**` (it is main-only: the merge tool refuses a branch that touches it). So each
role converts its own active board files on `main`, by hand, to the new names, **as part of its
hand-over, before its window closes** (the CTO's ruling `ceo-trio-20261211-4/cto/13` and its correction: no role
window is open after the merge). The state file is rewritten in place at hand-over anyway and names the new commands
and paths as they will be; each new window's first boot checks them against reality, as every boot does. The rename
script excludes `board/**`, so these hand edits on `main` do not conflict with the rename merge. History stays as written: briefs, reviews, decisions, old ids and dated lines are not
rewritten.

| Role | Files | When |
|---|---|---|
| the CTO | `board/BACKLOG.md`, `board/state/cto.md` | as part of its hand-over rewrite (step 3) |
| the Architect | `board/state/architect.md` | as part of its hand-over rewrite (step 3), before the merge |
| the TL | the lane files, `board/state/tl.md` | as part of its hand-over (step 4), before the merge |

All three finish before step 13, so each new window boots into converted state. **Check,** by each role on its own
files: grep for the old identifiers (the names in the rename map) outside dated history lines; the result is empty,
or every hit is a dated line or an old id. **Undo:** a revert of the role's commit on `main`.

## The whole-cut-over undo (any point after step 6)

The CEO only opens windows, types role commands, gives a plain instruction and closes holders; every command below is
run, and every revert pushed, by the window named. With no role window open:
1. **The governance window** (the CEO opens it as in step 5b: `/trio` before step 7, `/atrio` after it) disarms if armed (step 9 done), as in step 9's undo, then
   reverts the patch commit (step 9) and pushes it through the merge road: the patch is a governing change, and the
   governance window is its one road.
2. **The TL, reopened** (the CEO types `/atrio-tl`, in every case: the rename is still merged here, so the checkout's
   skills carry the new names) reverts the rename merge with `git revert -m 1 <merge>` and
   pushes it through the merge tool: the rename is a CEO-gated change, and the TL is its one road. In the checkout,
   `git log` then shows both reverts.
3. **The governance window** runs the installer in the reverted checkout: `<PY> install.py`. It converges back: the
   old links, the old profile folder. The check is the rehearsal's undo check: the config folder equals its state
   before step 7 (links, profile hash), and the dry run reports no change.
4. **The governance window** moves the seat folder back if it was moved, and removes the `ATRIO_PY` line added in step
   5c (untracked, so a revert does not reach them).
5. **The CEO** re-opens the three seats with the old role commands. The GitHub rename stays (the old address redirects).
If the guards are armed and lock the project, the recovery is the first road of "Locked out" in `docs/atrio-guard.md`:
the CEO opens a plain Claude window one folder up and gives it one plain instruction naming that section.

## What the harness proves, and what it cannot

`tools/rehearsal.py` runs steps 4, 6 to 7 and 9's tracked part, the checks of step 11, and the undo, in a clone of the
checkout with a scratch config folder (and in the WSL distribution `ceo-trio-test`). It checks the order of step 7
before step 9 (`window-ready` before `patch`).

Not made mechanical, and why:
- **Steps 2, 3, 8, 12's trust question and 13:** they are windows and keystrokes the CEO or a role performs, with no
  program to drive them; the runbook gives the act and the visible check.
- **The untracked state of step 9** (the seat folder, `.claude/settings.local.json`'s variable, the arming entries):
  a clone has none of it. With `--seed-untracked` the fixture gets made-up stand-ins (never copies of a real
  project's files), and the harness checks they are untouched after the undo. Moving the seat folder and renaming
  the variable stay hand steps in the governance window; the harness does not do them.
- **The merge itself** (step 6) is rehearsed as the fixture's apply of the script's output, not through the merge tool,
  and the undo it proves is a **linear revert of plain commits** (`git revert <base>..HEAD`, then `git diff --quiet <base> HEAD`). The real undo reverts a merge commit with `git revert -m 1 <merge>`; the harness makes no merge and cannot prove that one.
- **The headless boots** (step 11) are not run by the harness in the cut-over's rehearsal: they cost money and need a login, so they run in the default config folder, each announced to the CTO and approved by the CEO (step 11).
- **The guard locking a project** is rehearsed only by the "Locked out" live test (G4), not by this harness.

## Open points for the TL (closed by the cut-over)

- Step 8: case A worked, with a delay, and no `/reload-skills` or fresh window was needed (see the cut-over record).
- The undo of an armed project relies on a window outside the project's folder. The cut-over's live run R3 showed that
  a window one folder up runs no project hook and can repair the guard script by path.

## The lock-out drill (rehearsed 2026-12-11)

Run with Claude Code 2.1.345 on Windows 11, in a throwaway fixture project outside the repository (its own copy of the
guard, config and a worker agent definition; the sub-agent guard hook on every tool call in `.claude/settings.json`, with the matcher string `*` (not the patch's alternation `Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell|Agent|Task|SendMessage`, which a separate probe is to check);
the interpreter's full path in untracked local settings), through headless `claude -p --model claude-sonnet-5-5
--permission-mode bypassPermissions`, each call capped. The default config folder was used, with nothing linked into it.
The fixture is deleted.

| Run | Where | What it did | Result | Cost (USD) |
|---|---|---|---|---|
| D1 | inside | a worker sub-agent writes `docs/ok.txt` and the governing `.claude/probe.txt` | as expected: first allowed, second refused ("may not write the governing path") | 0.2122 |
| D2 | inside, guard script broken (a syntax error) | a main-window Write | as expected: refused, the hook error quotes the syntax error; a broken guard blocks every call | 0.0901 |
| D3 | **one folder up** | one Bash `cp` of the good script over the broken one, by full path, no `/cd` | as expected: allowed, no hook ran, the file was repaired | 0.1041 |
| D4 | inside, guard repaired | the same two writes as D1 | as expected: allowed and refused | 0.1753 |

**The road that worked: the first (a window one folder up).** The second road (`disableAllHooks`) was not needed and
was not run. The drill's total was $0.7347, including a first D1 attempt ($0.1530) that proved nothing: a reviewer
sub-agent declined to write inside the repository on its own instructions, so the guard was never tested. The drill
therefore used a worker agent, whose writes the guard decides.

Notes:
- A role window's own skill hooks were not part of this drill; the sub-agent guard on every call is what locks a
  project, and it did.
- A session one folder up did not run the project's hooks, as `docs/atrio-guard.md` says; the repair by path worked
  with a shell copy. A file-tool write by path from outside was not tested here.
- The offline rehearsal (`tools/rehearsal.py`, a fixture of main at b3ae5bc, the rename script's own patch, synthetic
  untracked state) passed every step, including the undo. It found one thing the runbook now covers: the rename
  makes an old seat folder unignored if it lacks the gauge's own `.gitignore` (see step 7); the harness's stand-in now carries one.
