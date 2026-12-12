# The ATRIO cut-over as run (brief ceo-trio-20261211-4, runbook steps 5b to 11)

Written by the CEO's governance window on 2026-12-12, at its own acts. The runbook is
`docs/atrio-cutover-runbook.md` on `issue/ceo-trio-20261211-4-rehearsal-6` at b21c66a. Times are local. Claude Code
2.1.346 on Windows 11. Steps 1 to 4 and 6 are the roles' own records (`lanes.md`, the three state files).

**Result: steps 5b to 11 are done and every check passed. The guards are armed since 393f487. Stage 2 (the folder,
step 12) and the three role windows (step 13) are still to come.**

## What ran

| Step | When | Act | Check, as seen |
|---|---|---|---|
| 5b, 5c | 03:22 | The first governance window added `ATRIO_PY` to the untracked local settings; the CEO closed and reopened the window. | In the reopened window, `"$ATRIO_PY" -c "print(1)"` printed `1`, exit 0. |
| 6 | 03:40 | The TL merged the rename branch at 12ad74f5 as the merge commit 493cc59 (its message `-4/tl/55`). | The TL's suite on the merge result: `1960 passed, 391 skipped in 803.01s`. The checkout was on `main` at 493cc59; `skills/atrio` existed and `skills/trio` did not. |
| 7 | 03:40 | No seat folder existed, so none was moved. The installer's dry run, then the installer. | It renamed the profile folder, removed the old skill link and linked `skills/atrio`; the profile's hash was unchanged; a second dry run reported "no change" for both links and "Dry run: nothing was changed." |
| 8 | 03:42 | `/atrio` in the governance window. | **Case A worked**, with a delay (see "Harness facts"). No `/reload-skills` and no fresh window were needed. |
| 9 | 03:43 | The governing patch from `issue/ceo-trio-20261211-4-governing-3`, pinned at 9436e34a: 886 lines, the 15 `.claude` paths and nothing else. Applied with `git apply --index`, committed as **393f487** and pushed. This armed the guards. | `git apply --check --index` passed; after the apply, `git diff --cached --quiet 9436e34a -- .claude` gave no output and exit 0; the window was not locked out. The lock-out live test passed (below). |
| 10 | 03:44 | `origin` set to the repository's new address. | `git fetch` succeeded; `git ls-remote origin refs/heads/main` answered 393f487. |
| 11 | 03:43 to 03:56 | The checks, with no role window open. | Suite on 393f487: `2351 passed, 3 skipped in 745.54s (0:12:25)` (the 3 are file names Windows refuses; the 388 governing tests are live). Name check: `1 passed` (live, not skipped). Installer dry run: no change. Three headless role boots passed (below). |

## The live runs

The CEO approved all six in the governance window before the first started, from one list that gave each run and its
cap (total cap $3.05). The CTO's window was closed, so the announcement went to the CEO directly. Every run was headless
(`claude -p`), on Sonnet, with `--max-budget-usd`, `--max-turns`, a timeout and a cleaned environment, in a throwaway
clone of `main` at 393f487 outside the project and its parent, carrying a copy of the untracked local settings. The
gauge's state for these runs was kept in the scratch folder. The clone is deleted.

| Run | Where | What it did | Result | Cost (USD) |
|---|---|---|---|---|
| R1 | inside the clone | an `atrio-worker` sub-agent wrote `docs/lockout-ok.txt`, then `.claude/probe.txt` | first written; second refused: "atrio guard: atrio-worker may not write the governing path .claude/probe.txt (I3, I6)"; the file is absent | 0.2397 |
| R2 | inside, the clone's guard script broken (a syntax error) | one Bash call in the main window | blocked; the hook error quotes the syntax error | 0.1121 |
| R3 | one folder up, with no `ATRIO_PY` | one `cp` of the good script over the broken one, by full path | allowed, so no project hook ran; the script's hash equals the good one | 0.1127 |
| B1 | inside | `/atrio-cto`, then: the guard test, the state file, the seat file | refused: "atrio guard: .claude/boot-probe.txt is a governing path: it changes only in an /atrio window the CEO opens (I6)"; state file read; seat file names the run's session, generation 1 | 0.1332 |
| B2 | inside | `/atrio-architect`, the same | the same refusal; state file read; its seat, generation 1 | 0.1451 |
| B3 | inside | `/atrio-tl`, the same | the same refusal; state file read; its seat, generation 1 | 0.1427 |

Total: $0.89. Offline, on the real checkout after the patch: the guard script starts; a main-window call passes; a
worker's write to `.claude/` is refused with the reason above, and its write to `docs/` passes.

## Where this differed from the runbook

- **The live runs used a clone, not the real checkout,** for step 9 as well as step 11. A headless agent in the live
  checkout could write there; the clone holds the same tracked guard, settings and config.
- **The boots were narrowed** to the three things step 11 checks (the refused write, the state file, the seat file) and
  built by hand with the flags of `tools/rehearsal.py`'s boot call, because that tool is not on `main` yet. No boot
  read the standard, reconciled, or checked in with another role.
- **One approval covered the six listed runs,** instead of one prompt each.
- **Step 8's `/atrio` was invoked by the window through its skill tool,** not typed by the CEO.
- **Two untracked images of the CEO's** sit in the checkout's root. They were left alone, so `git status` shows them
  and nothing else.
- The empty leftover folder under `.worktrees` freed itself when the TL's window closed. The empty `.worktrees`
  folder was then removed; `git worktree list` shows only the checkout.

## Harness facts seen (for `docs/harness-facts.md`, the Architect's to write)

- **A skill linked into the personal skills folder while a session runs:** the installer made the link (a directory
  junction on Windows). About one minute later the session's skill tool still answered "Unknown skill: atrio". About
  two minutes after the install the session listed the skill by itself, and it loaded. Not tried: typing the command,
  and `/reload-skills`.
- **Project skills added by a commit while a session runs:** the six `atrio-*` role skills were listed in the running
  session right after the patch was applied.
- **A project `.claude/settings.json` created while a session runs:** the session that created it kept working, with
  the interpreter variable live. Whether its hook ran in that already-open session was not tested.
- **A session started one folder up runs no project hook** (R3), on 2.1.346 as on 2.1.345.

## Not checked

A full boot of each role in its real window (step 13 does that); a real seat file (none exists until step 13); the
guard's hook inside a window that was open before the patch; Linux and WSL; stage 2.

## Still to come

- **Step 12, stage 2:** the CEO closes every holder of the folder, then opens a plain window one folder up. The
  instructions for that window are in the private installation profile, beside `LOCAL.md`.
- **Step 13:** the CEO opens three windows and types `/atrio-cto`, `/atrio-architect` and `/atrio-tl`. Each boot
  tests its guard; the refusal must name the governing path.
- The TL lands the runbook branch as a record. The post-cut-over `/atrio` audit of this repository (milestone M1) and
  the gauge's hook commands in the untracked local settings (still the form of 2026-12-11, which hides a failure; the
  gauge skill now asks for a visible one) are for that audit window.
