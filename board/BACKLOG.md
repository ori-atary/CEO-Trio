# Backlog

Ranked by the CTO. P0: authority, safety, integrity. P1: scrutiny, recovery, adoption. P2: measurement and economy.

**In flight:** items 1, 1b, 2 and 3 under brief `ceo-trio-20261211-1` (2026-12-11).

**Milestones** (the CEO's direction, `board/decisions/2026-12-11-roadmap-and-vision.md`):
- M1, proven at home: items 1, 1b, 2 and 3 accepted; the CEO's `/trio` window here arms the guards and audits clean.
- M2: the first adopting project, through `/trio` mode A (items 5 and 11).
- M3: the second adopting project, the same way (item 11).

| # | P | Item | Size |
|---|---|---|---|
| 1 | P0 | **The guards** (`tools/trio_guard.py`, STANDARD §2 I1 to I4, I6 and I8). A role guard called from each role skill's PreToolUse hook: write allowlists, read-only agent types, governing paths, all from `.claude/trio.json`, failing closed. A sub-agent guard in `.claude/settings.json` keyed on `agent_type`. Live tests with `claude -p`: CTO write refused and docs write allowed; TL code write refused while its worker's edit passes; worker merge refused; reviewer write inside the repo refused; the guard re-armed after an in-place compaction; the boot self-test; a replaced holder's write refused after a new claim; a role refused writing another role's state file. | M |
| 1b | P0 | **Seat files written by the gauge** (STANDARD §1): the UserPromptSubmit hook that sees `/<p>-<role>` writes `.claude/trio/seats/<role>.json` under a per-seat lock with an atomic replace. A different session's claim raises the generation; the same session keeps it. Tests, including two windows claiming at once. | S |
| 2 | P0 | **The merge tool** (`tools/merge.py`): accepts a PR only on STANDARD §6's acceptance conditions, reading verdicts and per-finding waivers from `board/reviews/` and the CEO's go from `board/decisions/`. It merges in a scratch worktree, pushes, fast-forwards the main checkout, and is safe to re-run. | M |
| 3 | P0 | **Role skills arm the guard** once item 1 lands: frontmatter hooks plus the boot self-test (a `/trio` window, since `.claude/**` is governing). Each role skill points at `.claude/trio.json` for its write limits instead of repeating a wider list (finding A2). |  S |
| 4 | P1 | **`docs/harness-facts.md`**: the verified Claude Code behaviours the standard rests on, with the test or the doc behind each, and the version. First: a hook's input carries `session_id`; UserPromptSubmit's `prompt` carries the typed `/<role>`; the role's shell has `CLAUDE_CODE_SESSION_ID` (finding A3). Lanes A and B of `ceo-trio-20261211-1` verify the first two live. | S |
| 5 | P1 | **Adoption guide** for a project with an older trio: the audit-then-migrate path of `/trio` mode A, keeping live roles running. | S |
| 6 | P1 | **Evaluate `claude --agent`** as the role launch, which makes the restrictions a launch property rather than a skill hook. | S |
| 9 | P1 | **README: restore what a user needs to adopt.** The CEO's rewrite (on the remote, now `main`) keeps the essay and drops the Install, Status and Layout sections of the earlier README. Add them back as short sections after the essay, without changing the CEO's text; tick each Roadmap box only once it is true. The Architect's (docs truth). Waits for lane D of `ceo-trio-20261211-1`, whose patch adds `README.md` to the Architect's write allowlist (finding A1). | S |
| 10 | P1 | **The vision is read.** `README.md` is the CEO's vision; the standard and skills are normative. The Architect lists every place where the standard and the README disagree, for the CEO to decide. The `CLAUDE.md` vision line is lane E (`ceo-trio-20261211-1/7`, with the CEO's go). The roles' boot and `/trio` pointing to the README go to the `/trio` window. Needed before M2. | S |
| 11 | P1 | **Adoption in the two other projects (M2, M3),** one at a time, each through `/trio` mode A in a window the CEO opens there. Each project's audit stays in its own repository; its lessons come back here as backlog items. Starts after M1. | M |
| 12 | P2 | **Role windows in the VS Code extension's own panel.** The documented road today is the CLI run in VS Code's integrated terminal, which keeps the launch flags. For the panel, two things are not documented: the auto-compact threshold (no `--autocompact`; the `CLAUDE_CODE_AUTO_COMPACT_WINDOW` and `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` env vars are documented, but not for the extension) and cross-session messages. Test both live before any role runs in the panel. Record the results in `docs/harness-facts.md`. | S |
| 7 | P2 | **`tools/trio_metrics.py`** (STANDARD §10): lead time, review rounds, cost per accepted deliverable, the CEO's operational interventions per week, read from git and session transcripts. | M |
| 8 | P2 | **The spend gate:** a hook that refuses new Agent spawns once a lane's grant is used, after item 7 proves the cost reading. | S |

## Findings awaiting the CTO's rank

A1 to A3 (the Architect's first boot) were ruled on 2026-12-11 and folded into items 9, 3 and 4.

A4 to A6 (the Architect's answer to consult `ceo-trio-20261211-1/3`) were ruled on 2026-12-11: scope message
`ceo-trio-20261211-1/4`. The `CLAUDE.md` line of A6 is lane E (`/5`), with the CEO's go.

- **TL, from lane B's review of `ceo-trio-20261211-1` (44780a2b, PASS-WITH-MINORS).** Gauge follow-ups, size S:
  a failed seat claim's line is lost when the rest of the prompt run also raises (two faults at once; safe, the
  reason is just not shown); the gauge's docstring usage lines and "no output on error"; one `project_root(hook)`
  helper for the rule repeated twice; tests for "a sub-agent never claims" and "a failed claim beside a hand-over
  line"; `skills/compaction-roleopt/SKILL.md` (CEO-gated) should run the new seat tests and tell an installer the
  gauge writes `.claude/trio/seats/`. Details: `board/reviews/issue-ceo-trio-20261211-1-seats-44780a2b.md`.

- **A7. Architect, from item 10 (`docs/standard-vs-readme.md`): item 9 now conflicts with the vision decision.**
  Item 9 has the Architect add Install, Status and Layout sections to `README.md`. The decision of 2026-12-11 says the
  CEO writes the README and no role edits its text. The CEO's new "Getting started" covers use, not install or
  layout. The road I advise: those facts go in a page under `docs/`, which the Architect may already write, and the
  README stays the CEO's. Then lane D's patch need not add `README.md` to the Architect's allowlist (finding A1).
