# Project profile: ATRIO

**What it is:** the ATRIO standard and the Claude Code harness that runs it. The product is text (the standard,
the skills) plus small Python tools (the context gauge, the guards and the merge tool). It is public under
Apache-2.0.

**Stack:** Markdown; Python 3.14, standard library only; pytest for tests; PowerShell for `install.ps1`. No other
dependencies. A new dependency needs the CEO's go.

**Tests:** `<PY> -m pytest skills tools -q -p no:cacheprovider` (`<PY>` from `~/.claude/atrio/LOCAL.md`). Tests run on
the machine; there is no CI yet. Every tool change has tests, and one that touches hooks also has a live test. Live
tests are the TL's alone: workers and reviewers never start `claude`. The TL starts it only in the capped form,
`claude -p` with `--max-budget-usd` set, the working folder inside a scratch fixture outside the project and its
parent, and each run announced to the CTO (`board/decisions/2026-12-11-guard-claude-starts.md`). A live test costs
real money: keep it under $1 unless the brief grants more.

**Branches and merges:**
- `main` is the integration branch, and the main checkout stays on it, because `install.ps1` links `skills/` into
  `~/.claude/skills` and a branch checked out there would change every project on the machine.
- Work happens in worktrees: `git worktree add .worktrees/<slug> -b issue/<slug> main`.
- There is no `gh` CLI. The TL merges through `tools/merge.py` (`docs/merge-tool.md`), at the branch's exact head, once
  the config on `origin/main` lists the tool's seven required patterns (they are in `.claude/atrio.json`). Never in
  the live main checkout. Until the config on `origin/main` has them, the tool refuses to run and the TL merges on
  STANDARD §6's acceptance conditions in a scratch worktree:
  1. `git worktree add --detach .worktrees/merge-<slug> main`
  2. `git merge --no-ff issue/<slug>`, then run the tests there
  3. `git push origin HEAD:main`
  4. in the main checkout, `git pull --ff-only origin main`; then remove the scratch worktree

**Paths:**
- code: `skills/**/*.py`, `install.ps1`, `tools/**`.
- docs: `README.md`, `NOTICE`, `docs/**`, `board/**`.
- CEO-gated: `skills/atrio/STANDARD.md`, `skills/*/SKILL.md`, `CLAUDE.md`, `LICENSE`, and `**/CLAUDE.md`,
  `**/CLAUDE.local.md`, `**/AGENTS.md` at any depth. Workers may edit them on a branch under a brief; the merge needs
  the CEO's go recorded in `board/decisions/`, because once merged they govern every project on the machine.
- governing: `**/.claude/**`, `**/.mcp.json`, `**/.worktreeinclude`, `**/.gitattributes`, `.git/**`, `.worktrees/**`.
  Changed only in an `/atrio` window the CEO opens.
- main only: `board/**`. The roles write it directly on `main`, never through a branch; the merge tool refuses a branch
  that touches it.

**Board:**
- `board/BACKLOG.md`: the one backlog, written by the CTO alone.
- `board/briefs/<id>.md`: one file per brief; `board/briefs/<id>/lanes.md`: its lane file, written by the TL.
- `board/decisions/`: the CEO's recorded decisions, one dated file each.
- Each role's state file: `board/state/<role>.md`, written only by its role. The seat files are
  `.claude/atrio/seats/<role>.json`, written only by the gauge hook and ignored by git.

**Hard rules:**
- Public repository: no personal data, machine paths, secrets or other projects' internals in tracked files or
  commits.
- Third-party ideas come with their notices.
- Commits are written for an outside reader.
- Never assert a harness behaviour without a test or a doc citation; record verified facts in `docs/harness-facts.md`.

**Expected load:** one machine, one CEO, a handful of projects, each with three role windows and up to about 4
sub-agents at once.

**Not read:** nothing else exists yet; this profile was written at the repository's first commit.
