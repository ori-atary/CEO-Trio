# Backlog

Ranked by the CTO. P0: authority, safety, integrity. P1: scrutiny, recovery, adoption. P2: measurement and economy.

**In flight:** items 1, 1b, 2 and 3 under brief `ceo-trio-20261211-1` (2026-12-11).

| # | P | Item | Size |
|---|---|---|---|
| 1 | P0 | **The guards** (`tools/trio_guard.py`, STANDARD §2 I1 to I4, I6 and I8). A role guard called from each role skill's PreToolUse hook: write allowlists, read-only agent types, governing paths, all from `.claude/trio.json`, failing closed. A sub-agent guard in `.claude/settings.json` keyed on `agent_type`. Live tests with `claude -p`: CTO write refused and docs write allowed; TL code write refused while its worker's edit passes; worker merge refused; reviewer write inside the repo refused; the guard re-armed after an in-place compaction; the boot self-test; a replaced holder's write refused after a new claim; a role refused writing another role's state file. | M |
| 1b | P0 | **Seat files written by the gauge** (STANDARD §1): the UserPromptSubmit hook that sees `/<p>-<role>` writes `.claude/trio/seats/<role>.json` under a per-seat lock with an atomic replace. A different session's claim raises the generation; the same session keeps it. Tests, including two windows claiming at once. | S |
| 2 | P0 | **The merge tool** (`tools/merge.py`): accepts a PR only on STANDARD §6's acceptance conditions, reading verdicts and per-finding waivers from `board/reviews/` and the CEO's go from `board/decisions/`. It merges in a scratch worktree, pushes, fast-forwards the main checkout, and is safe to re-run. | M |
| 3 | P0 | **Role skills arm the guard** once item 1 lands: frontmatter hooks plus the boot self-test (a `/trio` window, since `.claude/**` is governing). | S |
| 4 | P1 | **`docs/harness-facts.md`**: the verified Claude Code behaviours the standard rests on, with the test or the doc behind each, and the version. | S |
| 5 | P1 | **Adoption guide** for a project with an older trio: the audit-then-migrate path of `/trio` mode A, keeping live roles running. | S |
| 6 | P1 | **Evaluate `claude --agent`** as the role launch, which makes the restrictions a launch property rather than a skill hook. | S |
| 9 | P1 | **README: restore what a user needs to adopt.** The CEO's rewrite (on the remote, now `main`) keeps the essay and drops the Install, Status and Layout sections of the earlier README. Add them back as short sections after the essay, without changing the CEO's text; tick each Roadmap box only once it is true. The Architect's (docs truth). | S |
| 7 | P2 | **`tools/trio_metrics.py`** (STANDARD §10): lead time, review rounds, cost per accepted deliverable, the CEO's operational interventions per week, read from git and session transcripts. | M |
| 8 | P2 | **The spend gate:** a hook that refuses new Agent spawns once a lane's grant is used, after item 7 proves the cost reading. | S |

## Findings awaiting the CTO's rank

From the Architect's first boot, 2026-12-11. Each is read from the files named, not tested.

- **A1. Item 9 gives the Architect a file it may not write.** `README.md` is docs-class, but it is not on the
  Architect's write allowlist in `.claude/trio.json`, and the role skill names only `docs/**`, `board/**` and the
  state file. Two roads: add `README.md` to that allowlist in lane D's `/trio` patch (my recommendation, since the
  README's truth is docs work), or run item 9 as a fast docs lane through the TL. Until one is chosen, item 9 waits.
- **A2. The role skills state wider write limits than the config.** All three say "write only `board/**`, `docs/**`
  and your state file". `.claude/trio.json` is narrower: each role gets `board/BACKLOG.md`, its own state file and
  its own board folders. The guard will read the config, so the skill text will over-state. Lane D's patch can make
  each skill point at the config instead of repeating the list (STANDARD §11, one home per rule).
- **A3. `docs/harness-facts.md` lacks three behaviours the brief in flight rests on** (part of item 4): a hook's
  input carries `session_id` (I8 compares it with the seat file); UserPromptSubmit's `prompt` carries the typed
  `/<role>` (the seat claim; the gauge already relies on it); the role's shell has `CLAUDE_CODE_SESSION_ID` (the
  `handed-off` command and the boot's seat check). Each needs its test or doc citation before it is listed.
