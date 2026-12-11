---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-merge-tool
head: 9ea6f31f290d58d01b6f04168697c8677ec6c44b
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane C at 9ea6f31f (round 2): FAIL (one security Must-fix that needs the CEO)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), judged strictly. The lane's
second failed round (STANDARD §6): it holds at this head.

**What this change does:** refuses any multi-parent commit in `origin/main..<head>` before the conditions read
anything; refuses to run unless `origin/main`'s config lists `**/.claude/**` governing and `**/CLAUDE.md` CEO-gated;
drops `git worktree prune`; a failed scratch clean-up is a warning; the doc states the linear-branch cost.

**Evidence (local bare remotes only):** suite `291 passed, 4 skipped`; an honest branch merges and a re-run reports
"already merged"; refused with origin unchanged: both round-1 attacks, an amended merge commit, today's config, a
content-rewriting rebase, a docs tail that deletes, renames or re-modes code, a verdict on a sibling commit, a branch
on another branch, nested and case-variant `CLAUDE.md` and `.Claude`, an orphan branch, a symlink, a CEO-gated
deletion without a go. Four mutants (refusal removed, gate removed, prune restored, refusal moved after the
conditions) each caught by the new tests.

**Round 1:** Must fix 1 resolved; Should fix 1 and 2 resolved; Nice 1 resolved in code (no test).

## Must fix
1. **Security, needs the CEO:** under the config this tool demands, a nested `CLAUDE.local.md` or `AGENTS.md` merges
   with no review (runs E13, E13b), and a root `CLAUDE.local.md` merges without the CEO's go (E13c). The installed
   Claude Code describes `CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` in nested directories as instruction files
   (read from the binary's text, not run live). Fix: the CEO extends the ruling (`**/CLAUDE.local.md`, `**/AGENTS.md`
   CEO-gated; decide on `.mcp.json`); lane D's patch carries it; the tool's required list and test add the same.

## Should fix
1. A pushed merge can be reported as exit 1 when the output cannot encode a branch name (run U1): reconfigure
   stdout with `errors="backslashreplace"`; a test.
2. `docs/merge-tool.md:117` says no update is ever needed; a conflict or a failing suite on the merge result needs a
   rebase and a fresh review. Say so, and say "rebase it onto origin/main" in the conflict refusal.

## Nice to have
- No test for the clean-up warning; the "already merged" path runs before the config gate (say "refuses to merge"
  or move the gate first); `docs/merge-tool.md:9` past 120 columns.

**Not checked:** Linux; two copies at once; a slow network remote; a live run showing nested `CLAUDE.local.md` and
`AGENTS.md` are loaded; waivers and `ceo_only` by fresh runs.
