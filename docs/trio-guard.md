# The guards

`tools/trio_guard.py` holds the invariants of STANDARD section 2 at the tool-call boundary. It is built and tested; it
is **not armed** in this repository until lane D's patch is applied in a `/trio` window, and no document calls it live
before its live tests have passed there. The design record is `docs/consults/ceo-trio-20261211-1-3.md` section 5.

Guards stop drift and accidents, not a determined agent, and are never a security boundary. The bar a review judges
them against is `board/decisions/2026-12-11-guard-review-bar.md`.

## The two entry points

The hook command, in a role skill's frontmatter or in `.claude/settings.json`:

```
"$TRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/trio_guard.py" role ceo-trio-tl || exit 2
"$TRIO_PY" -I "$CLAUDE_PROJECT_DIR/tools/trio_guard.py" subagent || exit 2
```

with `"shell": "bash"` and `"onFailure": "block"`. `TRIO_PY` is the interpreter's full path, set in the `env` block of
untracked settings; no tracked file holds it.

- **`role <skill>`** runs in a role's main window. The skill is a key of `write_allowlist`.
- **`subagent`** runs for every call and acts only when the hook input carries `agent_type`.

A refusal prints a PreToolUse `deny` decision on stdout and exits 0. A crash or bad input prints to stderr and exits
2, which blocks the call. The main checkout is `$CLAUDE_PROJECT_DIR`, never the session's cwd; it must hold a `.git`
directory.

## What each rule is

| Rule | Invariant | Strength |
|---|---|---|
| A role's Write, Edit, MultiEdit and NotebookEdit only on its `write_allowlist` (exact case), never on a governing or CEO-gated path | I1, I2, I6 | **enforced** for the file tools |
| The CTO and the Architect start only `readonly_agent_types` (Agent and Task) | I1 | **enforced** for the Agent tool |
| The call's `session_id` must equal `.claude/trio/seats/<seat>.json`; a missing, invalid or other-session seat file refuses, and the reason tells the window to type its role command | I8 | **enforced** for file tools, Agent, SendMessage, and for commands that merge or push |
| A worker writes no governing path and nothing under `board/reviews/**` or `board/decisions/**` | I3, I6 | **enforced** for the file tools |
| A reviewer writes only outside the repository | I4 | **enforced** for the file tools |
| A worker runs no `git merge`, `gh pr merge` or `merge.py`, and pushes nothing to the integration branch | I3 | **drift guard**: the command text is read |
| A reviewer runs no `git commit`, `push`, `merge`, `rebase`, `cherry-pick`, `am` or `revert` | I4 | **drift guard** |
| A replaced holder's `git merge`, `git push`, `gh pr merge` or `merge.py` | I8 | **drift guard** |

The path classes come from `tools/trio_paths.py` (`docs/path-classes.md`). A path that cannot be placed (relative, `~`,
UNC, a stray colon) is refused with "give a full drive path".

## Config fields the guard reads (`.claude/trio.json`)

`paths`, `write_allowlist`, `readonly_agent_types`, `integration_branch` (default `main`), and under `sub_agents.<type>`:
`no_write` (a class name or list), `no_merge`, `no_push_to`, `write_only_outside_repo`, `no_commit_or_push`. The optional
`no_write_paths` lists a worker's record folders; absent, the guard uses `board/reviews/**` and `board/decisions/**`
(lane D can write them into the config). Missing, invalid or malformed config refuses; there is no default config.

## Named limits

- Bash and PowerShell can do anything the OS user can. The command scanner reads text: it misses a git alias, a script
  that runs git, a variable, an encoded command, and a heredoc's body is scanned as commands.
- A role's write outside the repository (memory, scratch) is not refused. A worker's write outside the repository is
  not either.
- An allowlist grant matches the name; a name such as `docs/.gitignore` matches `docs/**` although git reads it as
  configuration. The path classes call it code, which the allowlist does not consult.
- The role guard does not run in sub-agents (a skill's hooks do not apply to them), and the sub-agent guard needs
  `agent_type`; a sub-agent call without it passes as the main window.
- A seat is judged at the call; a call already admitted completes (STANDARD section 2, I8).
- Not tested on Linux or macOS.

## Live test record

See the section below, filled from the fixture runs.
