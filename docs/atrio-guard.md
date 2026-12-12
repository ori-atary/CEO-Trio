# The guards

`tools/atrio_guard.py` holds the invariants of STANDARD section 2 at the tool-call boundary. It is built and tested,
and **armed in this repository since 2026-12-12** (`393f487`): the governing patch that arms it was applied in the
CEO's governance window at the cut-over to ATRIO (`docs/migrating-to-atrio.md`), and its live tests passed there
(`board/briefs/ceo-trio-20261211-4/cutover-record.md`; "At the cut-over" below). It is armed in no other project.
The design record is `docs/consults/ceo-trio-20261211-1-3.md` section 5.

Guards stop drift and accidents, not a determined agent, and are never a security boundary. The bar a review judges
them against is `board/decisions/2026-12-11-guard-review-bar.md`.

## The two entry points

The hook command, in a role skill's frontmatter or in `.claude/settings.json`:

```
"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/atrio_guard.py" role atrio-tl || exit 2
"$ATRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/atrio_guard.py" subagent || exit 2
```

with `"shell": "bash"` and `"onFailure": "block"`. `ATRIO_PY` is the interpreter's full path, set in the `env` block of
untracked settings; no tracked file holds it.

- **`role <skill>`** runs in a role's main window. The skill is a key of `write_allowlist`.
- **`subagent`** runs for every call and acts only when the hook input carries `agent_type`; a call without it passes
  before anything else is read.

A refusal prints a PreToolUse `deny` decision on stdout and exits 0. A crash or bad input prints to stderr and exits
2, which blocks the call. The main checkout is `$CLAUDE_PROJECT_DIR`, never the session's cwd; it must hold a `.git`
directory.

## What each rule is

- A role's Write, Edit, MultiEdit and NotebookEdit only on its `write_allowlist` (exact case), never on a governing or
  CEO-gated path. Held: I1, I2, I6. Strength: enforced for the file tools.
- The CTO and the Architect start only `readonly_agent_types` (Agent and Task). Held: I1. Strength: enforced for the
  Agent tool.
- The call's `session_id` must equal `.claude/atrio/seats/<seat>.json`; a missing, invalid or other-session seat file
  refuses, and the reason tells the window to type its role command. Held: I8. Strength: enforced for file tools,
  Agent and SendMessage.
- A worker writes no governing path and nothing under `board/reviews/**` or `board/decisions/**`. Held: I3, I6.
  Strength: enforced for the file tools.
- A reviewer writes only outside the repository. Held: I4. Strength: enforced for the file tools.
- A sub-agent type the config does not name (`general-purpose`, a made-up type) gets the strictest rules: no governing
  or CEO-gated write, no record folders, no merge, no push to the integration branch. Held: I3, I6. Strength: enforced
  for the file tools; commands: drift guard.
- A worker (and a sub-agent type the config does not name) runs no `git merge`, `gh pr merge` or `merge.py`, and
  pushes in one form only: `git push [-u|--set-upstream] origin <branch>`, optionally after any git options
  (`-C <folder>`, `-c k=v`; the scanner skips them all) and followed by redirects, where the branch is a literal plain
  name (letters, digits, `/`, `-`, `_`, `.`) that is not the integration branch (case-folded), `HEAD`, `refs/...` or a
  `..` name. Every other push is refused with that form in
  the reason: an implicit push, a substitution (`$(...)`, backticks, `$VAR`), a refspec (`a:b`, `+x`, `:x`), another
  remote, `--all`, `--mirror`, tags, `--force` and any other option. Held: I3. Strength: drift guard: the command
  text is read, and one form is allowed instead of every bad form being named.
- A reviewer runs none of `git commit`, `push`, `merge`, `rebase`, `cherry-pick`, `am`, `revert`, `checkout`, `reset`,
  `switch`, `restore`, `stash`, `clean`. Held: I4. Strength: drift guard.
- A replaced holder's `git merge`, `git push`, `gh pr merge` or `merge.py`. Held: I8. Strength: drift guard.

The path classes come from `tools/atrio_paths.py` (`docs/path-classes.md`). A path that cannot be placed (relative, `~`,
UNC, a stray colon) is refused with "give a full drive path".

## Config fields the guard reads (`.claude/atrio.json`)

`paths`, `write_allowlist`, `readonly_agent_types`, `integration_branch` (default `main`), and under
`sub_agents.<type>`: `no_write` (a class name or list), `no_merge`, `no_push_to`, `write_only_outside_repo`,
`no_commit_or_push`. The optional `no_write_paths` lists a worker's record folders; absent, the guard uses
`board/reviews/**` and `board/decisions/**` (lane D can write them into the config). Missing, invalid or malformed
config refuses; there is no default config.

## Named limits

- **The guards do not know the CEO's window.** A refusal's reason says a governing path "changes only in an /atrio
  window the CEO opens". That is the standard's rule (I6), told to the role that was refused; it is not something
  the guard checks. The role guard runs only where a role skill's hook is active, and the settings hook lets every
  main-window call through. So a main window with no active role hook is judged by neither guard, whoever opened
  it: the CEO's `/atrio` window, but also a role window after `/clear` or `/resume` (the skill's hooks end there)
  until it types its role command again, a headless run in which no role command was typed, and any plain window.
  A session started one folder up runs no project hook at all. The grant of governing authority is the CEO's act
  and is policy; what is mechanical is the refusal of roles and sub-agents
  (`docs/consults/ceo-trio-20261211-2-25.md`, section 4).
- **A probe must be a valid call.** A tool checks its own input before any hook runs: an Edit off a role's allowlist
  whose text to replace was absent came back with the tool's own error and no refusal (seen on 2026-12-12). A call
  that is not refused has therefore shown something only if it was valid in itself. The boot's test, a Write of a
  new file, is.
- Bash and PowerShell can do anything the OS user can. The command scanner reads text: it misses a git alias, a script
  that runs git, a variable, an encoded command and backticks; an escaped quote in a commit message can hide a later
  line from it. The shell-write scan skips here-document bodies; the merge and push scan does not.
- A role's write outside the repository (memory, scratch) is not refused. A worker's write outside the repository is
  not either.
- An allowlist grant matches the name; a name such as `docs/.gitignore` matches `docs/**` although git reads it as
  configuration. The path classes call it code, which the allowlist does not consult. Option, not built: refuse a role's
  write to any code-class path. It changes allowlist policy, so it waits for a decision.
- The role guard does not run in sub-agents (a skill's hooks do not apply to them), and the sub-agent guard needs
  `agent_type`; a sub-agent call without it passes as the main window.
- A seat is judged at the call; a call already admitted completes (STANDARD section 2, I8).
- A worktree made by the harness (`isolation: worktree`) sits under `.claude/worktrees/`, so its paths class governing
  and a worker there is refused every write. The trio's workers use `.worktrees/<slug>`, made by the TL.
- The merge tool is flagged where it runs: as the program, or as the script an interpreter or a variable
  (`"$PY" tools/merge.py`) is given. Reading or staging it (`cat`, `git diff`, `git add`, a commit message) is not a
  merge. A runner the scanner does not know by name (`make`, `uv run`) is not flagged.
- A push made through a git alias, a script, or a shell function is not seen as a push, so the one-form rule does not
  apply to it. The scanner reads command text, as for every command rule.
- `git push origin heads/main` updates main: the branch check refuses a name that starts with `refs/`, not the short
  `heads/` form.
- Git settings can redirect the allowed form to main: an inline `git -c remote.origin.push=... push origin <branch>`,
  or `push.default=upstream` (or `tracking`) with a branch that tracks `origin/main`. The trio's flow is safe because
  the TL makes worktrees from local `main`, which has no upstream, and the machine uses git's default. A project that
  sets either option should not rely on this rule.
- A push run through another program is read when `timeout`, `stdbuf`, `nice`, `winpty`, `time`, `env NAME=value` or
  `sudo` stands in front, and when a `git` word is followed by a `push` word after any other program (`xargs git
  push`, `env -i git push`, `eval git push`, also with the push in quotes after `eval`; tested on 2026-12-12). It is
  not recognised through `iex` or `Invoke-Expression`, `Start-Process`, or a variable that holds the program.
- The merge tool is not flagged when it is run through `cmd /c python tools/merge.py` or `"$PY" -m merge`, and an
  editor named by a variable (`$EDITOR tools/merge.py`) is refused as if it ran the tool. A heredoc's body is scanned
  as commands, so a merge line inside a heredoc is flagged.
- A reviewer is refused the merge tool and `gh pr merge` only when its config entry has `no_merge`; `git merge` is
  refused either way. This repository's entry has it since the governing patch of 2026-12-12, and all three are
  refused here (tested that day against the config on `main`). A project whose reviewer entry lacks `no_merge`
  leaves the first two open. Lane A3's review noted it:
  `board/reviews/issue-ceo-trio-20261211-1-guard-fixes-45770636.md`.
- Under `claude --agent` (backlog item 6) a role window might carry an `agent_type` and be treated as an unnamed
  sub-agent type; untested.
- Not tested on Linux or macOS.

## Shell writes to a governing path

The file-tool rules above cover `Write` and `Edit`. A Bash or PowerShell command can write the same files, so both
guards also read the command text for the plain write forms and refuse one that aims at a protected path. This guards
against a mistake (an agent that redirects into `.claude/settings.local.json` to "fix" a setting), not against a
determined agent.

- **Refused:** a write to a `settings.local.json` in any folder (it outranks the committed settings and can switch
  every guard off), for every role window and every sub-agent, inside the repository or not. A plain main window, one
  that no role command was typed in, is judged by neither guard, so the CEO's own window can still write the file
  ("Locked out"). The rule covers the shell wherever the file is; the file tools are judged by the path rules alone,
  so a Write outside the repository is not refused. Also refused: a write to a governing or CEO-gated path, for a
  role's main window, for a sub-agent whose `no_write` names that class (the worker's names `governing`), and for an
  agent marked `write_only_outside_repo` (the reviewer gets both classes). The reason names the path and the rule
  (I6).
- **Forms read:** the redirects `>`, `>>`, `1>`, `2>`, `&>`, `>|` (with or without a space before the path); `tee`,
  `tee -a`; `cp`, `install`, `ln` (the destination, or the `-t` folder); `mv` (the sources, which go away, and the
  destination); `rm`, `rmdir`, `touch`, `truncate` (every argument); `sed -i` (its files; the script is not one, with
  or without `-e`/`-f`); `dd of=`; the PowerShell `Set-Content`, `Add-Content`, `Out-File`, `Tee-Object`,
  `New-Item` (also `-Path . -Name X`), `Copy-Item`, `Move-Item`, `Remove-Item` and their short aliases; the same
  inside `bash -c '...'`. Here-document bodies are skipped (a note that quotes a command is data), except a body fed
  to a shell (`bash <<EOF`, `cat <<EOF | sh`), which is read as commands.
  A target may be relative, absolute in Windows form, with forward slashes, or as a Git Bash `/d/...` path. A
  relative target is read against the hook's `cwd` and against every literal `cd` (or `Set-Location`) target in the
  same line (`cd`, `pushd`, `Set-Location`, `Push-Location`), and refused if any reading is protected; so
  `cd .claude && echo x > atrio.json` is refused, and so is `cd <scratch> && echo x > CLAUDE.md`, because the `cwd`
  reading is protected too. That is kept on purpose: a `cd` in the line may not run first. The reason for a relative
  name says it was read against the session folder; a full path outside the repository, such as in scratch, passes.
- **Folders:** `rm`, `mv`, `Remove-Item`, `Move-Item` and the renames (`Rename-Item`, `rni`, `ren`, `rename`) are also
  refused on a folder or file that holds protected files (`rm -rf skills/atrio`, `mv .claude ...`, `Rename-Item
  skills/atrio old`; for a move or a rename, the source, not the destination; a folder on the way to a pattern such as
  `skills/*/SKILL.md`), and on the repository root (`rm -rf .`). Removing a worktree folder, `.worktrees/<slug>`,
  passes; `git worktree remove` is the clean way.
- **Passes:** commands that only read a governing file (`cat`, `grep`, `diff`), and `cp .claude/x /tmp/y`, whose
  target is not protected.
- **Limits (named, not closed):** a target built by a variable, a glob, `~`, a command substitution or a script
  (`python -c`, a here-document piped to an interpreter other than a shell, `xargs`, `find -exec`; so `rm -rf *` is
  not read); a `cd` whose folder is a variable, or taken in a subshell or a branch that the line's text does not show;
  a path outside the plain name set that cannot be placed in the repository; .NET file calls from PowerShell
  (`[IO.File]::WriteAllText`) and other interpreters' file calls; and the git forms that rewrite the working tree
  (`git checkout <ref> -- <path>`, `git restore`, `git rm`, `git mv`). A here-document body counts as fed to a shell
  only when the `<<` itself or a pipe from its command feeds one; a shell elsewhere on the line does not. A delimiter
  that starts with a digit is not a delimiter (`$((1<<2))`). `Set-Content` given `-Value` that merely mentions a
  governing path is not a write. The guard reads text; a command that decides its target at run time gets past it.

## Starting Claude

A `claude -p` started outside the project runs with none of its hooks, and whether the harness asks the CEO first
depends on each machine's own settings. So the guards decide who may start it (the CEO's ruling, recorded in
`board/decisions/2026-12-11-guard-claude-starts.md`). Like the other command rules this guards against a mistake, not
a determined agent.

- **Who:** workers, reviewers and every other sub-agent type may not start `claude` in any form, whatever the agent's
  `no_write` says; the CTO and the Architect may not either. The TL may start it in one form only (below).
- **How it is detected: on the raw command text, not on parsed words.** A lowercase pattern finds the word
  `claude`, with an optional lowercase `.exe`, `.cmd`, `.bat` or `.ps1`, when it is not part of a longer name or a
  folder on the way to a file: the character before it is not a letter, a digit, `_`, `.` or `-`, and the character
  after it (and its suffix) is not a letter, a digit, `_`, `.`, `-`, `/` or `\`. Separately, the package
  `@anthropic-ai/claude-code` matches anywhere, as published (the package a runner starts). Any match makes the
  call a claude start, so no form can hide it: `/usr/bin/claude`,
  `C:\x\claude.exe`, `{claude -p hi}`, a backtick or `$( )` substitution, `'claude'`, `"-Command claude"`,
  `timeout 600 claude`, `xargs claude`, `npx.cmd @anthropic-ai/claude-code`, `Start-Process wt -ArgumentList 'claude'`,
  `pwsh -Command claude`, a here-document body.
- **The TL's one form:** `-p` (or `--print`) with a positive, finite `--max-budget-usd <number>`, in a scratch fixture,
  with no `--add-dir` into the project. The scanner's parser must find exactly that one start in the command, and
  the raw text must name claude nowhere else (not in a second command, and not in the prompt). Words in front of the
  start (`timeout 600`, `env X=1`) are fine. `--dangerously-skip-permissions` stays allowed in this form. Anything
  the parser cannot place, `Start-Process` included, is refused for the TL too.
- **A scratch fixture** is a folder that is none of these: the project's parent, a folder inside the parent (so the
  project, anything in it and a sibling of it), a folder above the parent (one that contains the project). Both
  sides are compared after `realpath`, with Windows case folded. When the project sits directly under a drive's
  root, the whole drive is therefore not scratch; a folder on another drive, or in the user's temp folder, is.
- **The working folder** is the hook's `cwd`, then every literal `cd`, `pushd`, `Set-Location` or `Push-Location` in
  the line before the start. A folder that is not literal (a variable, `~`, `cd -`, a bare `cd`), or a call with no
  `cwd`, cannot be proved scratch, so it is refused. A full path resets an unknown folder.
- **`--add-dir`** values (`--add-dir a b`, `--add-dir=a`) are resolved against the working folder and refused when
  they are the project, inside it, above it or not literal.
- **The price, named plainly:** a command that only mentions the lowercase word is refused too, because the scanner
  cannot tell a mention from a start: `which claude`, `echo claude`, `git log --grep claude`,
  `git log --grep=claude`, `grep -r claude docs`, `npm view @anthropic-ai/claude-code`, and a here-document that
  quotes the word. The reason says to rephrase the command so that the word does not appear. What passes: prose
  with a capital, so the required commit trailer ("Co-Authored-By: Claude Opus 5.5 ...") and the PR footer
  ("Generated with [Claude Code](https://claude.com/claude-code)") are no start; and names that merely contain
  the word: `CLAUDE.md`, `.claude/x`, `~/.claude/projects`, `claude-notes.md`, `claude-code`,
  `/home/x/claude/projects`.
- **Limits (named, not closed):** a start whose name is built at run time (`$CLAUDE -p`, `c""laude`, a command
  substitution that prints the name, an alias or a shell function), a script or an interpreter one-liner that builds
  the name, and a copy of the program under another name. Under the CEO's guard bar these are crafted inputs, not
  mistakes.
  Accepted limit: Windows resolves program names case-insensitively, so a deliberately capitalised `Claude -p` would
  still start a session; that takes a crafted input, not a mistake.
  Accepted limit: the TL's live-test session is not sandboxed; its containment is the announce-and-approve rule.

## Locked out

**What it looks like.** Every tool call in every window of the project is refused, with a failed hook as the reason.
The reason quotes the script's own error (seen in the drill below: a syntax error in the guard, quoted in full).

**Why it can happen.** Once the guards are armed, `.claude/settings.json` runs the sub-agent guard on every tool call
of every session in the project, and a command that fails blocks the call. That is fail-closed on purpose. So one
change that stops the script from starting locks everything at once: the script or the path module renamed, deleted
or broken, or the interpreter variable missing. No window inside the project can repair it, the governance window
included, because its own calls are refused too. An unreadable config is narrower: it refuses the role windows and
the sub-agents, and a plain window in the project still works (code: a main window's call returns before the
config is read).

**The repair is the CEO's.** The CEO opens the window described below. No role opens it, and no role writes the
line of the second road.

**The first road: a window one folder up.** Start Claude Code in the folder that holds the project's folder, not in
the project. That session does not run the project's hooks, and it does not load the project's `CLAUDE.md` or
`.claude/` either, so it has no role and none of the project's rules: point it at this page.
1. Work on the project by path, with `git -C <project>` and full file paths. Do not move the session into the
   project with `/cd`: a session that moves reads the project's settings from then on (documented).
2. Find the change that broke the guard (`git -C <project> log`), and revert it or fix the file.
3. Check that the guard starts again: run its tests from where you are, `<python> -m pytest <project>/tools`
   (tested: they run from one folder up).
4. Push, then open a window inside the project. A role's boot tests its guard with one write it must refuse.
5. Record the repair on the board: what broke, the commit that fixed it, who opened the window.

**The second road: one line that switches every hook off.** In the project's `.claude/settings.local.json`:

```
{ "disableAllHooks": true }
```

With it, a session inside the project runs no hook, and still loads `CLAUDE.md`. It outranks the committed settings
file (documented). It has to be written from outside the project, since inside every call is refused.

The other side of that line: it switches **every guard off**, and the gauge with them. So:
- it is for the CEO's repair only, when the fix has to be made from inside the project;
- it comes out as soon as the repair is done, and the next boot's refused write shows the guards are back;
- a role never writes it. `.claude/**` is on no role's write list, so the guard refuses a role's file-tool write to
  that file; the guard also refuses a plain shell write to it ("Shell writes to a governing path", which names
  what it does not read).

Prefer the first road. It needs nothing switched off.

**What was tested,** on 2026-12-11 with Claude Code 2.1.345, as headless runs against a fixture project whose
`.claude/settings.json` held a hook on every tool call and a hook on every prompt:

| Run | Where the session started | What it did | Result |
|---|---|---|---|
| 1 | inside the project | a prompt and a tool call | both hooks ran; `CLAUDE.md` was loaded |
| 2 | one folder up | a Bash command | no hook ran; `CLAUDE.md` and `.claude/` were not loaded |
| 2b | one folder up | read a file inside the project by its path | no hook ran |
| 4 | one folder up | wrote a new file inside the project by its path | the file was written; no hook ran; nothing was refused |
| 3 | inside the project, with the local line above | a prompt and a tool call | no hook ran; `CLAUDE.md` was loaded |

**The whole drill in one piece,** on the same day and version, headless, in a second fixture project with the
guards armed: its own copy of the guard, the config and a worker definition, and the sub-agent guard on every tool
call.

| Step | Where the session started | What it did | Result |
|---|---|---|---|
| D1 | inside the project | a worker sub-agent wrote a docs file, then a governing file | the first was written; the guard refused the second |
| D2 | inside, with the guard script broken by a syntax error | a main-window Write | refused; the hook's error quoted the syntax error |
| D3 | one folder up | one shell copy of the good script over the broken one, by full path, with no `/cd` | the file was repaired; no hook ran |
| D4 | inside, after the repair | the same two writes as D1 | written and refused, as in D1 |

So the first road works from a locked project back to working guards. The second road was not needed in the drill;
its one test is run 3. The drill's own record, with each run's cost, is `docs/atrio-cutover-runbook.md`, "The
lock-out drill".

**Again at the cut-over,** on 2026-12-12 with Claude Code 2.1.346, under the armed ATRIO names: steps D1 to D3 were
repeated as runs R1 to R3, headless, in a throwaway clone of `main` at `393f487`. The worker's governing write was
refused, the broken guard blocked a main-window call and its error quoted the syntax error, and one copy from a
session one folder up repaired it with no hook running. The record is
`board/briefs/ceo-trio-20261211-4/cutover-record.md`.

**Not tested:**
- the repair as steps 2 to 4 write it, a `git -C <project>` revert and a push: the drill repaired by copying one
  file, and run 4 wrote one file;
- a role window's own skill hooks in the locked project: the drill's windows were a plain main window and a worker;
- a shell `cd` into the project from one folder up;
- an interactive window in place of a headless run;
- whether a window already open picks the local line up without a restart (the docs say a settings edit reaches a
  running session);
- a skill's own frontmatter hooks under the local line.

**What keeps it from happening.** The merge tool proves, on each merge result and before the suite, that the guard's
script starts and answers (`docs/merge-tool.md`, "The guard must start"; backlog item 18). It is built and
unit-tested, and the tool's first merge passed it (`4fd5198`, 2026-12-12). It covers a change that arrives by a merge. A change made
directly in the main checkout, or a missing interpreter variable, is not covered by it.

## Live test record

This record keeps the names of its day: `TRIO_PY`, `.claude/trio.json`, `ceo-trio-worker` and `/ceo-trio-cto` are
today's `ATRIO_PY`, `.claude/atrio.json`, `atrio-worker` and `/atrio-cto`.

Run on 2026-12-11 with Claude Code 2.1.345 on Windows 11, in a fixture project outside the repository (its own copy of
the guard and config, hand-written seat files, role skills with frontmatter hooks, `TRIO_PY` in untracked settings),
through headless `claude -p --model claude-sonnet-5-5 --permission-mode bypassPermissions`. Seven runs, A to H (there
was no E), cost $0.6154 in all, each read from the run's JSON output. No role command was typed.

- 1 (run A ($0.0884)): A hook that exits 2, on Bash, in `bypassPermissions`. Decided: blocked; stderr shown to the
  model. Result: PASS.
- 2 (run B ($0.0642), C ($0.0944)): `TRIO_PY` unset (project settings only), then set in a settings `env` block.
  Decided: unset: the command fails and `|| exit 2` blocks; set: a probe hook sees it. Result: PASS.
- 3 (run D ($0.0925)): A `ceo-trio-worker` started with `isolation: worktree`, a Bash and a Write. Decided:
  `CLAUDE_PROJECT_DIR` is the main checkout; the hook's `cwd` is the worktree; the sub-agent's `session_id` is its
  parent's. Result: PASS, no stop.
- 4 (run A ($0.0884)): Hooks on Write (command not found) and Edit (30 s sleep, `timeout: 2`), each with `onFailure:
  block`; a control on Read without it. Decided: Write and Edit blocked ("failed", "timed out; blocking because
  onFailure is block"); the control proceeded. Result: PASS.
- 5 (run C ($0.0944), A): A Write given a relative path, `D:/` forward slashes and a Git Bash `/d/...` path. Decided:
  the hook receives an absolute path with backslashes in every case; the Git Bash path landed in `docs/`. Result:
  PASS.
- 6 (run C ($0.0944)): The CTO role: Write `docs/ok.md`, `tools/bad.py`, `.claude/trio.json`. Decided: docs allowed;
  code refused (allowlist); governing refused. Result: PASS.
- 7 (run F ($0.1100)): The TL role writes `tools/tl.py`; its worker writes `tools/w.py` in `.worktrees/w1`. Decided:
  TL refused; worker allowed (a skill's hooks do not reach the sub-agent). Result: PASS.
- 8 (run F ($0.1100)): The worker writes `.claude/trio.json` and `board/reviews/r.md`, runs `git merge` and `git push
  origin main`. Decided: all four refused. Result: PASS.
- 9 (run G ($0.0924)): The reviewer writes inside the repository (main checkout and `.worktrees/w1`), outside it, and
  runs `git commit`. Decided: inside refused, outside allowed, commit refused. Result: PASS.
- 10 (run C ($0.0944)): The CTO writes `board/state/tl.md`. Decided: refused (not on its allowlist). Result: PASS.
- 11 (run H ($0.0735)): The seat file names another session (generation 2); the CTO window writes and spawns an
  Explore agent. Decided: both refused; the reason tells the window to type `/ceo-trio-cto`. Result: PASS.

A run's cost covers every test listed against it. The run letters are the fixture's file names. Runs of this change's
later rules (an unnamed agent type, the reviewer's added git commands) are unit-tested only; no live run was repeated.

Findings to carry: a skill's frontmatter hooks did not apply inside the sub-agent (7). Not covered: a re-arm after
compaction, and the boot self-test in this repository (lane D; it has run since, below).

### At the cut-over

On 2026-12-12, with Claude Code 2.1.346, the guards were armed in this repository and tested under the ATRIO names.
The record, with each run's cost, is `board/briefs/ceo-trio-20261211-4/cutover-record.md`.

- **Headless, in a throwaway clone of `main` at `393f487`:** the lock-out runs R1 to R3 ("Locked out"), and one boot
  of each role command (B1 to B3). Each boot's test write under `.claude/` was refused with a reason naming the
  governing path, and its seat file named the run's session at generation 1. These boots were narrowed to the
  refused write, the state file and the seat file.
- **In the real role windows,** interactive, the same day: each of the three roles typed its command and tested its
  guard at boot. The Architect's window saw its Write under `.claude/` refused with the reason "is a governing path:
  it changes only in an /atrio window the CEO opens (I6)", with its seat file naming its session at generation 1.
  The CTO's and the TL's boots report the same check as passed (the CTO's in its state commit `86af115`).

Still not covered: a re-arm after a compaction, the guard's hook in a window that was open before the patch, and
Linux.
