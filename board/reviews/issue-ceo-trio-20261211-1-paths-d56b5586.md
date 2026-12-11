---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: d56b5586585c8ee85f8c1a8be4645d9ad627ed8b
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane A1 at d56b5586 (round 7): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier; the one 7th review the CEO
approved).

**What this change does:** `classify` adds three rules: a first segment `.worktrees` (any case) is governing; a
`.git` segment anywhere is governing; a last segment `.gitattributes`, `.gitignore` or `.gitmodules` is never docs.
The docs class matches with exact case; governing, CEO-gated and code still fold case.

**Stage 1: PASS.**

**Evidence:** suite on an export `207 passed, 1 skipped`, in a scratch clone `198 passed` for `tools` with the
tracked-names test; 47 crafted names via `git mktree`, none below the bar; an independent model of where a name lands
on Windows and Linux main checkouts with live worktrees: 0 of 203,528 generated names class below where they land
(the same model finds 8,804 on round 6's head). Round 6 Must fix 1 resolved and pinned; rounds 1 to 5 re-run, no
regression. **Honest-name cost: zero** across 162,463 names (counts only).

## Must fix
None.

## Should fix
1. **For the CTO and the CEO (a config gap, not this module):** `docs/CLAUDE.md` and `docs/.claude/skills/x/SKILL.md`
   class `docs`, because `.claude/trio.json` lists only the root `.claude/**` and `CLAUDE.md`. Claude Code loads
   nested `CLAUDE.md` files and nested skills (read from the binary's strings, not run live), so a docs-only merge
   could steer every role (I6). Fix in a `/trio` window: `**/.claude/**` governing and `**/CLAUDE.md` CEO-gated
   (the reviewer checked the parser accepts both); consider `.mcp.json`. Must be decided before lane C ships. Carried
   into lane D's notes.
2. `tools/trio_paths.py:51`: the docstring says the guard's allowlists fold case like the protective classes; lists
   that grant writes should match exactly. Folded into lane A2 (same worker, same module), reviewed there.

## Nice to have (folded into lane A2)
- `:43-44` wording on `.worktrees` disk paths (stripped, not refused); a 140-column line.
- `docs/path-classes.md`: "whose last segment is" for the git control files.
- `:67-69`: tell the merge tool to list with `--raw -z --no-renames` to see file modes.

## Named limits
- An honest name outside the plain set cannot merge through the merge tool and the guard refuses it (by design).
- `README.MD` through the guard: refused on Linux (a separate file), free on Windows (`realpath` restores case).

**For lane C:** a caller of this module can do all three of the Architect's items (refuse modes other than 100644
and 100755 from `git diff --raw -z --no-renames`; `git check-ignore --no-index -z --stdin`; `--no-overwrite-ignore`).

**Not checked:** Linux and macOS checkouts; case-sensitive NTFS folders; GitHub's acceptance of crafted trees; the
callers (not built); no live run.
