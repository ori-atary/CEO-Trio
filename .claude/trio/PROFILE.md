# Project profile: CEO-Trio

**What it is:** the CEO trio standard and the Claude Code harness that runs it. The product is text (the standard,
the skills) plus small Python tools (the context gauge, soon the guards and the merge tool). It is public under
Apache-2.0.

**Stack:** Markdown; Python 3.14, standard library only; pytest for tests; PowerShell for `install.ps1`. No other
dependencies. A new dependency needs the CEO's go.

**Tests:** `<PY> -m pytest skills -q -p no:cacheprovider` (`<PY>` from `~/.claude/ceo-trio/LOCAL.md`). Tests run on
the machine; there is no CI yet. Every tool change has tests and a live test with a headless `claude -p` run where
it touches hooks. A live test costs real money: state it first, and keep it under $1 unless the brief grants more.

**Branches and merges:**
- `main` is the integration branch, and the main checkout stays on it, because `install.ps1` links `skills/` into
  `~/.claude/skills` and a branch checked out there would change every project on the machine.
- Work happens in worktrees: `git worktree add .worktrees/<slug> -b issue/<slug> main`.
- There is no `gh` CLI. Until the merge tool exists (backlog item 2), the TL merges on STANDARD §6's acceptance
  conditions in a scratch worktree, never in the live main checkout:
  1. `git worktree add --detach .worktrees/merge-<slug> main`
  2. `git merge --no-ff issue/<slug>`, then run the tests there
  3. `git push origin HEAD:main`
  4. in the main checkout, `git pull --ff-only origin main`; then remove the scratch worktree

**Paths:**
- code: `skills/**/*.py`, `install.ps1`, `tools/**`.
- docs: `README.md`, `NOTICE`, `docs/**`, `board/**`.
- CEO-gated: `skills/trio/STANDARD.md`, `skills/*/SKILL.md`, `CLAUDE.md`, `LICENSE`. Workers may edit them on a
  branch under a brief; the merge needs the CEO's go recorded in `board/decisions/`, because once merged they govern
  every project on the machine.
- governing: `.claude/**`. Changed only in a `/trio` window the CEO opens.

**Board:**
- `board/BACKLOG.md`: the one backlog, ranked by the CTO.
- `board/briefs/<id>.md`: one file per brief.
- `board/decisions/`: the CEO's recorded decisions, one dated file each.
- Each role's state file: `board/state/<role>.md`, written only by its role. The seat files are
  `.claude/trio/seats/<role>.json`, written only by the gauge hook and ignored by git.

**Hard rules:**
- Public repository: no personal data, machine paths, secrets or other projects' internals in tracked files or
  commits.
- Third-party ideas come with their notices.
- Commits are written for an outside reader.
- Never assert a harness behaviour without a test or a doc citation; record verified facts in `docs/harness-facts.md`.

**Expected load:** one machine, one CEO, a handful of projects, each with three role windows and up to about 4
sub-agents at once.

**Not read:** nothing else exists yet; this profile was written at the repository's first commit.
