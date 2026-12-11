# Backlog

Ranked by the CTO. P0: authority, safety, integrity. P1: scrutiny, recovery, adoption. P2: measurement and economy.

**In flight:** items 1, 1b, 2 and 3 under brief `ceo-trio-20261211-1` (2026-12-11). The ATRIO rename, brief `ceo-trio-20261211-4` (the CEO's directive), runs after brief 1's lane D.

**Done:** item 9, as `docs/adopting.md` (f856417). Item 10, as `docs/standard-vs-readme.md` (c97a7b2): gaps 1 to 3 ruled
by the CEO; gap 4 waits for item 7.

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
| 5 | P1 | **Adoption guide** for a project with an older trio: the audit-then-migrate path of `/trio` mode A, keeping live roles running. It includes a template of the installation profile (`LOCAL.md`) for an adopter on another machine (the Architect's note on item 9). | S |
| 6 | P1 | **Evaluate `claude --agent`** as the role launch, which makes the restrictions a launch property rather than a skill hook. | S |
| 11 | P1 | **Adoption in the two other projects (M2, M3),** one at a time, each through `/trio` mode A in a window the CEO opens there. Each project's audit stays in its own repository; its lessons come back here as backlog items. Starts after M1. | M |
| 12 | P2 | **Role windows in the VS Code extension's own panel.** The documented road today is the CLI run in VS Code's integrated terminal, which keeps the launch flags. For the panel, two things are not documented: the auto-compact threshold (no `--autocompact`; the `CLAUDE_CODE_AUTO_COMPACT_WINDOW` and `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` env vars are documented, but not for the extension) and cross-session messages. Test both live before any role runs in the panel. Record the results in `docs/harness-facts.md`. | S |
| 7 | P2 | **`tools/trio_metrics.py`** (STANDARD §10): lead time, review rounds, cost per accepted deliverable, the CEO's operational interventions per week, read from git and session transcripts. | M |
| 13 | P2 | **Standard: message ids have no owner per sender** (§7 says `<brief-id>/<n>` but not who allocates `n`). The CTO and the TL both sent `ceo-trio-20261211-2/2`. Workaround in use: the CTO uses 1 to 19 and the TL 20 up. The standard is frozen, so this goes to the CEO with a recommendation (for example `<brief-id>/<role>-<n>`) at its next revision. | S |
| 14 | P2 | **Forecasts and retrospectives from the board's estimates.** The board kit records size, class, and cost, token and time estimates beside measured values (`board/decisions/2026-12-11-board-kit-shape.md`). A learning cycle reads them: forecasts for milestones and a periodic retrospective (STANDARD §9). The CEO frames it from a future project's needs. Brief it once enough closed tasks carry both numbers. | M |
| 15 | P2 | **The push guard: two narrow forms.** A branch named under `heads/`, and `git -c ...` before `push`, are not refused for workers. Both need an unusual command, so they are named limits under the CEO's guard bar until ranked (the TL's finding from lane A3, `board/briefs/ceo-trio-20261211-1/lanes.md`). A few lines and a test. | S |
| 16 | P1 | **An idle compaction stops a role until someone types.** Overnight on 2026-12-11 the TL, the Architect and the CTO windows were each compacted while idle (Claude Code's idle compaction notice), and the gauge's start hook added the re-boot line, but no turn runs until a prompt arrives. All three windows sat still for about two hours with work queued. The in-place cycle (`compaction-roleopt`) assumes the window boots itself. Observed on 2.1.345 (the Architect, to be recorded in `docs/harness-facts.md`): a peer's cross-session message starts the turn, and the re-boot line arrives with it; the CTO's morning message woke the TL the same way. Options: a role that wakes after compaction messages the others, or idle compaction turned off for role windows (`idleCompaction`). Test the chosen road live. The Architect's finding A8 (`docs/architect-findings.md`): idle compaction fires after about an hour idle above 200,000 tokens; `idleCompaction: false` (2.1.290+) turns it off at the cost of an uncached re-read; recommended: keep it, treat it as an ordinary compaction. | M |
| 17 | P1 | **A hung sub-agent blocks its lane without a sign.** The reviewers of lane G (at e57eb927) and lane I (at e3cbe05f) of `ceo-trio-20261211-2` both stopped mid-command at about 01:00 UTC and never returned a verdict; the TL still listed them as running. The TL needs a stall check (no new transcript entry for a set time means stop and respawn), and reviewer briefs need a time limit on each test command. | S |
| 18 | P0 | **An armed guard can lock the whole project, and there is no road back** (the Architect's A9, `docs/architect-findings.md`). Once lane D arms the guards, anything on `main` that stops the guard's script from starting refuses every call in every window, the governance window included. (1) A "Locked out" section in `docs/trio-guard.md`: work from a window opened outside the project's folder. It needs one live test first, that such a window does not run the project's hooks. Lane D is not applied until both are done. (2) The merge tool checks that the guard's script starts on the merge result (brief 4, lane N2). | S |
| 19 | P2 | **The standard ties a project's role names to one folder's name** (the Architect's A10). `<p>` is the folder's name in lower case, so two clones in differently named folders disagree on their own role commands. At the standard's next revision, for the CEO: `<p>` is recorded once in the config, and the folder's name is only the default. | S |
| 20 | P1 | **Distribution as ATRIO: a Claude Code plugin and marketplace listings** (the CEO, 2026-12-11: interest from marketplaces, and early exposure must carry the ATRIO name). Package the skills as a plugin with its own marketplace file, as the plugin docs describe (`code.claude.com/docs/en/plugins/publish`), then list it. Ordered after the ATRIO cut-over and brief 2's adoption readiness, so the first stranger's install works and carries the new name. Money channels that keep Apache-2.0 (sponsorship, support) are the CEO's to frame. | M |
| 21 | P3 | **The installer's hint in the rare both-folders case, and one docstring** (the TL's finding from lane N1-tail, `board/briefs/ceo-trio-20261211-4/lanes.md`). When both the old and the new private folder exist, the printed hint names the wrong next step. It has no effect on any file. Fold it into the next installer lane. | S |
| 22 | P2 | **The suite went from about 1 minute to about 15 in a day** (the Architect's A11, `docs/architect-findings.md`). The merge tool runs the whole suite on every merge, and its own tests take about 7 of those minutes. After the cut-over: measure first, then share one prepared repository per test module. | S |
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

- **A7** was ruled on 2026-12-11: item 9 becomes a `docs/` page, and lane D's patch no longer adds `README.md` to the
  Architect's allowlist (scope `ceo-trio-20261211-1/8`). The five gaps of item 10 that need the CEO's ruling go to the CEO.
