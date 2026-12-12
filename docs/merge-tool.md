# The merge tool

`tools/merge.py` accepts a branch into `main` only on STANDARD §6's four acceptance conditions, at the branch's
exact head. It is the standard-library implementation of §6's "merge tool", for a repository with no pull-request
host and no CI.

**Status: merged on 2026-12-11 (`009c578`); the merge road of this repository since 2026-12-12; its first merge
went through that day (`4fd5198`).** The tool refuses to run unless the config on `origin/main` lists the patterns
below (one constant, `REQUIRED_PATTERNS` in `tools/merge.py`). The governing patch applied at the cut-over to
ATRIO (`393f487`, `board/briefs/ceo-trio-20261211-4/cutover-record.md`) added them to `.claude/atrio.json`,
and the tool's own gate
finds none missing on `main` (checked on 2026-12-12 by calling its functions on the config). The last merge before
that, the rename, went by the interim road that `.claude/atrio/PROFILE.md` still describes for a config without the
patterns.

- governing: `**/.claude/**`, `**/.mcp.json`, `**/.worktreeinclude`, `**/.gitattributes`;
- CEO-gated: `**/CLAUDE.md`, `**/CLAUDE.local.md`, `**/AGENTS.md`.

The reason: Claude Code reads instruction and configuration files below the top level. A config that lists only the
top-level ones lets `docs/CLAUDE.md` or `docs/.claude/x` class as docs and merge with no review. The tool's tests run
under a config with the patterns and show a nested `CLAUDE.md`, `CLAUDE.local.md` or
`AGENTS.md` refused without a go, and a nested `.claude/` file, `.mcp.json`, `.worktreeinclude` or `.gitattributes`
always refused. The CEO has ruled on the list (`board/decisions/2026-12-11-instruction-files.md`, and
`2026-12-11-gitattributes-governing.md` for `**/.gitattributes`); the tool requires all seven patterns.

**The first merge, `4fd5198`,** was the tool's first run outside its tests: a branch of code and docs paths under
a stage-2 verdict of PASS-WITH-MINORS at its head. Its commit has the two parents and the message this page
describes: the brief, the branch, the head, the verdict file and the suite's line, `2387 passed, 3 skipped in
820.50s`. The tool advanced the main checkout itself (the TL's lane file).

**The second merge, `e9bb4ee`,** the same day, carried a CEO-gated file (`skills/atrio/SKILL.md`), so it ran the
CEO's go for real: its commit names the go record beside the verdict. Two things happened on the way, both as this
page describes them and both worth knowing:
- the go was first written with its path in quotes, and the tool refused the merge. A record's values are bare:
  a quote is read as part of the value ("Record formats"). The refusal said the path needed the CEO's go and did
  not name the quoted item, which is backlog item 26;
- one run was lost when a board commit moved `main` during the suite: the push was rejected, and the run started
  again. While a run is on, the main checkout must stay still, pushes and local commits alike ("Re-runs").

A waiver, a docs-only branch and a checkout that could not be advanced have still run only in the tests.

## Use

    python tools/merge.py issue/<slug> <full 40-character head> [--brief ID] [--repo DIR]

`--repo` is the main checkout; by default it is found from the current folder. `--brief` is required for a
docs-only branch, which has no verdict to take the brief from. When a verdict exists, it must carry that brief.

| Exit | Meaning |
|---|---|
| 0 | merged and the main checkout advanced, or already merged and nothing left to advance |
| 1 | usage error or an unexpected failure; nothing was pushed |
| 2 | refused; each reason is printed on stderr |
| 3 | the push was rejected because the base moved; re-run, nothing changed on origin |
| 4 | merged on origin, but the main checkout was not advanced |

## What stands in for a PR and a required check

- **A PR** is the branch `issue/<slug>` on `origin` at a named head. The tool fetches and refuses unless the branch
  is at the head given.
- **A required check** is the allowed-text scan and the guard probe (below), then the full suite,
  `python -m pytest skills tools -q -p no:cacheprovider`, run by the tool
  with its own interpreter and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, in a scratch worktree, on the merge of that head
  into the current `origin/main`. It must exit 0 and end in a `N passed` line, and must leave no tracked file
  changed. The tool then pushes that exact merge commit with a plain push. A rejected push means the base moved; the
  run starts again, which is what makes the check green on the current base.

## What the tool trusts

The path classes, the verdicts, the waivers and the CEO's go are read from `origin/main`, never from the branch or a
working tree. `board/**` is docs-class, so a branch could carry a record that approves itself, or rewrite a brief or
a state file that the roles read at boot. `board/**` is therefore **main-only**: the tool refuses any branch whose
diff touches a name under it, at any depth and in any ASCII case, on either side of a rename. The patterns are the
built-in `board/**` plus the top-level `main_only` list in `.claude/atrio.json` on `origin/main`, when it has one
(`MAIN_ONLY_DEFAULT` in `tools/merge.py`). A config can add patterns but never remove the built-in one: an absent or
empty `main_only` still refuses `board/**`, and a malformed one refuses every merge, checked next to the config
gate. Records reach `main` only as their owner's own commit.
That is a drift guard, not a lock: all seats share one Git credential (STANDARD §2).

## Record formats

One grammar for all three: front matter between two `---` lines, each line `key: value`, a value a scalar or an
inline list `[a, b]`. Nothing nested, no blank or continuation lines, no repeated key. A record with a required key
missing or malformed does not count. Only `.md` files directly inside `board/reviews/` (verdicts) and
`board/decisions/` (waivers, gos) are read.

**Verdict**, by the TL from the reviewer's own result, one file per branch and head:

    board/reviews/<branch with / as ->-<head8>.md
    ---
    brief: ceo-trio-20261211-1
    branch: issue/ceo-trio-20261211-1-guards
    head: <full sha>
    stage: 2
    verdict: PASS-WITH-MINORS
    must_fix: []
    ceo_only: []
    ---

`stage` is 1 or 2. `must_fix` holds finding numbers; `ceo_only` (optional) lists the security or data-loss ones and
must be a subset. A PASS or PASS-WITH-MINORS with a Must-fix, and a stage-2 FAIL with none, do not count. The tool
matches on the front matter; the file name is for people. Two files for one branch and head is a refusal (with
`--brief`, two that also name that brief).

**Waiver**, by the CTO (or the CEO), one per finding:

    board/decisions/<date>-waiver-<...>.md
    ---
    kind: waiver
    brief: ...
    branch: issue/...
    head: <full sha of the verdict>
    finding: 2
    owner: CTO
    reason: ...
    ---

`owner` is `CTO` or `CEO`. A finding in the verdict's `ceo_only` needs a waiver whose owner is `CEO`.

**The CEO's go**, by the CTO, bound to a branch and head:

    ---
    date: 2026-12-11
    kind: go
    brief: ...
    branch: issue/...
    head: <full sha>
    paths: [skills/atrio/STANDARD.md]
    ---

`paths` are exact repository paths, written bare: `[skills/atrio/SKILL.md]`. A quoted item is read with its quotes
and matches no path, so that go does not count (seen on the tool's second merge). A go without `branch` and `head`
does not count yet.

## The acceptance conditions as the tool applies them

1. List the commits in `origin/main..<head>` and compare each with its first parent. If none touches a path outside
   the docs class, the branch is docs-only and needs no verdict. Otherwise the last commit that touches a code or
   CEO-gated path must be the `head` of a stage-2 verdict, and every other such commit must be its ancestor.
2. That verdict is PASS or PASS-WITH-MINORS, or every Must-fix in it has a waiver at that head. A stage-1 FAIL is
   never waivable.
3. The required check, above.
4. If the branch touches CEO-gated paths, one go for this brief and branch has as its `head` the last commit that
   touched a CEO-gated path, and its `paths` cover every CEO-gated path the branch touches. A later commit on such a
   path needs a new go.

A rebase changes the commits and so asks for a fresh review.

**Branches stay linear.** The tool refuses any commit in `origin/main..<head>` with more than one parent. The
first-parent walk above cannot see what a merge commit hides: `git merge -s ours` brings a commit's changes in
under a merge whose first-parent diff is empty, so unreviewed code, or CEO-gated text the CEO never saw, would pass
under a verdict or go bound to an earlier head. The cost to honest work is small: never update a branch by merging
`main` into it. The tool merges the reviewed head onto the current `main` itself, so an update is not needed.
When that merge conflicts, or the suite fails on the merge result, rebase the branch onto `origin/main` and have it
reviewed again.

## Every refusal

Each refusal to merge prints `REFUSED: <reason>` and exits 2. The only thing a refusal changes is the fetched
remote-tracking refs.
The tool's own scratch worktree is always removed. It never prunes other worktrees' entries, and a failed
clean-up is a warning, never a failure after a push. (A re-run that finds the branch already merged is not a
refusal to merge: it may still fast-forward the main checkout.)

- The branch is not `issue/<slug>`, the head is not a full lower-case sha, or the brief id is malformed.
- `origin` has no such branch, or the branch is not at the head named.
- `origin/main` has no readable `.claude/atrio.json`, or that config names an integration branch other than `main`.
- The branch shares no history with `main`.
- **A governing path**, or any name outside the plain set (see `docs/path-classes.md`), in any commit or in the net
  diff. Always refused, even with a verdict and a go.
- **A main-only path**: a change, or either side of a rename, under `board/**` (any depth, any case) or under
  another `main_only` pattern of the config.
- **A mode** other than 100644 and 100755 on either side of any entry: symbolic links and submodules.
- **An ignored name**: a name `git check-ignore --no-index` reports under the ignore rules of `origin/main`.
- A name that is not valid UTF-8, or has a `..` segment.
- No stage-2 verdict at the last non-docs head; a stage-1 verdict; a verdict for another head; two verdicts for one
  head; the commits that need review do not form one line.
- A FAIL whose Must-fix has no waiver, or whose `ceo_only` finding has no CEO waiver.
- A CEO-gated path without a go that matches the branch, the last gated head and every gated path.
- **A merge commit** in `origin/main..<head>`: any commit with more than one parent.
- The config on `origin/main` lacks any of the seven required patterns (the list at the top): four as governing
  (`**/.claude/**`, `**/.mcp.json`, `**/.worktreeinclude`, `**/.gitattributes`) and three as CEO-gated
  (`**/CLAUDE.md`, `**/CLAUDE.local.md`, `**/AGENTS.md`).
- The branch does not merge cleanly into the current `origin/main`: rebase it onto `origin/main`.
- **A suspect instruction file** (`CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, at any depth, any case) in the
  merge result, whether or not the branch touched it: not strict UTF-8, holding a NUL byte, or holding an `@` not
  directly after an ASCII letter or digit, or whose index entry is not a blob. See below.
- **A checkout attribute on an instruction file**: `filter` or `working-tree-encoding` set to anything but
  unspecified or unset, from any `.gitattributes` in the merge result (`git check-attr --cached`). See below.
- **Text outside the allowed set** in a CEO-gated, governing or instruction file of the merge result, whether or not
  the branch touched it: any character but printable ASCII, TAB, LF, CR directly before LF and the few the config
  allows, or a file that is not strict UTF-8. See below.
- **A guard that does not start** on the merge result: the guard entry is missing, crashes, denies or prints on a
  harmless call, or does not answer in time. See below.
- The merge result changes a name the branch's own diffs do not show, or fails the same path checks.
- The required check fails, times out, or changes a tracked file.

Every name is listed with `git diff --raw -z --no-renames`, so a rename shows both of its sides and no name is
quoted.

## The instruction-file check

Claude Code's memory files may pull in another file's text with `@path`. An imported file is then read as part of the
instruction file but is not itself an instruction file, so it classes as docs and could change unreviewed what a
reviewed and CEO-approved `CLAUDE.md` says. The CEO ruled the check
(`board/decisions/2026-12-11-lane-c-import-check.md`): the tool does not try to know what Claude Code treats as an
import, because any guess at Markdown (fences, indented code, code spans, odd space characters) can be bypassed.
It applies one blunt rule to every instruction file in the merge result (the index, not a working tree), and refuses
the file when:

- its bytes are not strict UTF-8, or hold a NUL byte; or
- it holds any `@` not immediately preceded by an ASCII letter or digit (`[A-Za-z0-9]`). That includes an `@` at the
  start of the file or of a line, after a space, a tab, a Unicode space, U+FEFF or NEL, or after punctuation.

The refusal names the file and the line, and says why. `user@example.com` and `a@b` pass. The accepted cost: a
harmless `@` in a code example or code span inside an instruction file is refused too; write such a file's examples
without a bare `@`. The check covers files the branch did not touch, because a branch can change an imported file
without touching the importer. Claude Code's import syntax is recorded in `docs/harness-facts.md`; the tool does not
depend on that record, since it does not parse the syntax.

### Checkout attributes

A stored instruction file is not always the file Claude Code reads: a `filter` (for example `lfs`) or a
`working-tree-encoding` attribute changes the bytes at checkout, after review. `**/.gitattributes` is therefore
governing (`board/decisions/2026-12-11-gitattributes-governing.md`), and the tool also refuses a merge result in which
any instruction file (the same set and cases as above) has either attribute set to a value other than unspecified or
unset. It asks `git check-attr --cached -z --stdin` in the scratch worktree, against the merge result's index, with
every name fed NUL-separated so none is quoted. The check covers an attribute set by a `.gitattributes` in any
folder, and ignores a filter on any other file. An index entry that is not a blob is refused instead of read as empty.

`git check-attr --cached` also reports attributes from the repository's `info/attributes` and from
`core.attributesFile`, so a filter or encoding set there is refused too. A stated limit: it does not report a
`.gitattributes` that sits in a working folder but is not in the index, although git applies that file at checkout.
Such a file cannot arrive by a merge, so the tool does not check for it.

## The allowed text

The CEO ruled (`board/decisions/2026-12-11-invisible-text.md`) that no CEO-gated, governing or instruction file may
hold text a terminal and `git diff` do not show, since a go would approve words the CEO cannot see. The CTO's forward
line, under that ruling, turned the list of hidden categories into an allowlist: hidden text takes many forms
(format characters, private use, unassigned code points, control characters, variation selectors, line separators,
Hangul fillers, the combining grapheme joiner, braille blanks), and a list of forms always lags. Over every
CEO-gated, governing or instruction file in the merge result's index (classed by the same rules as above, plus the
instruction files at any depth and in any case), the tool refuses the merge when the file:

- is not strict UTF-8 (a file that does not decode, binary or not, cannot be read as text; an instruction file that is
  not UTF-8 is already reported by the instruction-file check), or
- has an index entry that is not a blob, so there is no text to check, or
- holds any character outside the allowed set: printable ASCII U+0020 to U+007E, TAB, LF, CR directly before LF (so
  CRLF files pass; a lone CR can overwrite a line on a terminal), and `§` U+00A7, `…` U+2026, `≠` U+2260 and
  `→` U+2192. Everything else is refused, including NUL, ESC, DEL, the byte-order mark, an em dash, an accented
  letter and an emoji.

The set is the `allowed_text` key of the config on `origin/main`:
`{"ranges": [["0020", "007E"]], "chars": ["0009", "000A", "00A7", "2026", "2260", "2192"], "cr_before_lf": true}`.
Code points are 4 to 6 hex digits; the keys are exactly these three. With no key the built-in default
(`ALLOWED_TEXT_DEFAULT` in `tools/merge.py`) is exactly that set. A malformed key refuses every merge, checked next to
the config gate. The config is governing, so a branch that changes `allowed_text` is refused like any governing
change: the set grows only in the CEO's window.

A refusal names the file, the first three offending characters with their code point, name, line and column, and the
count. Strict UTF-8 never decodes to a surrogate, so a surrogate can only arrive as bytes `ED A0 80` to `ED BF BF`,
which the first rule refuses; the tests cover that end to end and the scan on a lone surrogate given as text. The
tests also run main's rename script on a clone and check that the converted tree stays inside the set. `main` passes
as it stands (the scan reported no hits).

## The guard must start

With the guard armed, `.claude/settings.json` runs it on every tool call and blocks the call when the command fails
(`docs/atrio-guard.md`), so a change that stops it from starting would lock every window of the project
(`docs/architect-findings.md` A9). The required check therefore also proves, on the merge result, that the guard
starts. The tool exports the result's index to a probe folder beside the scratch worktree (with an empty `.git`
folder, which the guard wants in a main checkout) and runs the guard exactly as the hook does:
`<interpreter> -I <script> <entry>`, with `CLAUDE_PROJECT_DIR` set to the probe and a PreToolUse call on standard
input. The interpreter is the tool's own.

**Which script.** The one the result's own `.claude/settings.json` runs. Each hook command that names a `.py` is read in
these forms: `"$CLAUDE_PROJECT_DIR/x.py"`, `"$CLAUDE_PROJECT_DIR"/x.py` (the docs' form), `${CLAUDE_PROJECT_DIR}/x.py`
and a path relative to the project (`x.py`, `./x.py`). Any other form that names a `.py` (an absolute path, another
variable, `~`, `..`, a command that does not parse) refuses the merge, and so does a named script the result does not
have: the tool never falls back silently to a guess. A script followed by `role` or `subagent` is a guard and is probed,
so the rename needed no edit to the tool. This repository's settings file names `tools/atrio_guard.py subagent`, and
the tool reads exactly that script from it (checked on 2026-12-12). With no settings file, or none naming a guard (a
project whose guard is not armed), the constant `GUARD_ENTRY` in `tools/merge.py` (`tools/atrio_guard.py`) stands in.
A settings file that is not JSON refuses the merge. So does a hook command that names `role` or `subagent` but yields no
guard script the tool can read (a `-m` module form, an option), a `$` inside single quotes, and a `.py` that is not a
word of its own (inside a quoted `-c` program, or after a `#`: no comments are read).

**Which calls**, for each guard script. The guard only answers; a probe Write names a file that is never created.
- A main-window call, as a role window sends it: no `agent_type`, and the hook fields `session_id`,
  `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`, `tool_use_id`, `tool_name`, `tool_input`. One call
  per kind of tool (Bash, Write, Read, Agent, Edit, SendMessage) goes to the `subagent` entry, which must pass each: a
  guard broken only for the main window, or only for one tool, would block every window.
- From an unnamed sub-agent type, also to `subagent`: a Bash `echo`, a Write outside the project, and a Write to a
  docs-class path in the project, which runs the guard's path classing and record checks.
- When the config's `write_allowlist` has a role that holds a seat (cto, architect or tl), a seat file is written in
  the probe and two Writes go to the `role` entry for that role: one outside the project and one to a path on the
  role's allowlist. Both must pass, so the role entry runs past the seat check, the class check and the allowlist.
  One role is probed, the first by name: with this repository's config that is `atrio-architect`, and the allowlisted
  path is its state file. The second Write is skipped when the role's allowlist yields no path that is neither
  governing nor CEO-gated.
- A Write for an unknown role to the `role` entry, which must answer with a well-formed PreToolUse deny and exit 0.

An allowed call is exit 0 with nothing on standard output and nothing on standard error, within `GUARD_TIMEOUT`
(30 s). A missing script, a syntax error in the guard or in `tools/atrio_paths.py`, a crash, a deny where an allow is
expected, noise or a time-out refuses the merge. This runs before the suite.

A named limit: the probe runs the guard with the tool's own interpreter, not with the one the hook command names
through its variable. A missing or wrong interpreter variable in a machine's untracked settings still locks that
machine's windows, and no merge can show it (`docs/atrio-guard.md`, "Locked out").

## The tested tree

The tool writes the merge result's tree (`git write-tree`) before the instruction-file checks, runs the suite, and
refuses if the index tree changed meanwhile. The merge commit is built from exactly that tree
(`git commit-tree`, parents the base and the branch head), so the commit is the tree that was checked and tested.

## Re-runs

- When `origin/main` already holds the head, the tool reports "already merged" and only retries the fast-forward.
- A rejected push (exit 3) means the base moved. Nothing changed on origin; run the same command again. It merges
  onto the new base and runs the check again.
- **Keep `main` still during a run.** The suite takes about fourteen minutes. A push to `main` in that time
  rejects the tool's push (exit 3) and costs the whole run; a local commit in the main checkout makes the final
  fast-forward refuse (exit 4). The roles commit to that checkout all day, so the TL announces a run and the
  other roles hold both until it ends. That is policy; nothing enforces it (finding A11).
- The main checkout has role windows committing to it. The tool fast-forwards it with
  `git merge --ff-only --no-overwrite-ignore`, only when it is on `main`. It never resets, stashes or forces. When
  git refuses (local commits, a conflicting local change, a local ignored file in the way), the tool prints "merged on
  origin; main checkout not advanced" and exits 4. Fix the checkout by hand and re-run: only the fast-forward is
  tried again.

## The merge commit

It names the brief, the branch, the head, the verdict file (or "none (docs-only branch)"), each waiver and go file it
relied on, and the suite's literal result line.

## What it does not do

It is a drift guard, not a security boundary (STANDARD §2). It does not run a hook as Claude Code does (it runs the
guard script alone, in a probe folder), hold a lock between two runs of itself, or check who wrote a record. It reads
the class of a path from `docs/path-classes.md`'s rules and never guesses at what a name outside them imitates.
