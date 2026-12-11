---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-merge-tool
head: 839457b507a985ad830f18cebec36fedcfaf41bd
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane C at 839457b5 (round 3): FAIL (a hidden `@` import passes the import check)

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly). Suite at the head, run on an
export: `321 passed, 4 skipped` (the TL's own run in the worktree: `322 passed, 3 skipped`).

**What this change does:** the six required patterns go into one constant (`tools/merge.py:53-56`), and the tool
refuses to run unless the config on `origin/main` lists all six. A merge result in which a `CLAUDE.md`,
`CLAUDE.local.md` or `AGENTS.md`, at any depth, holds an `@` import is refused. The rebase wording and the output
encoding are fixed. Stage 1 passes.

**Prior Must-fixes:**
- Round 1 #1 (a merge commit hides changes): closed.
- Round 2 #1 (nested instruction files):
  - the path patterns: closed, and broader than the ruling, so they fail closed;
  - the config gate: real, and it cannot be skipped (it reads `origin/main`'s blob, and each missing pattern is
    tested);
  - the import ban: does not hold (Must fix 1).

## Must fix
1. **Security, CEO-only. A hidden `@` import passes** (`tools/merge.py:57-59`, `:141-155`).
   - **Cause:** `find_imports` guesses fences and code spans with line tricks that differ from Markdown:
     - an indented triple-backtick line, or a tab-indented one, opens a "fence";
     - a backtick in the info string still opens one;
     - code spans of unequal runs are stripped;
     - lines are split on NEL (`\x85`);
     - U+FEFF is not whitespace to Python's `\s`.
   - **Evidence:** seven texts, read with `marked` 16.4.0 plus Claude Code's import regex taken from the installed
     2.1.345 binary, each give the import `evil.md`, while `find_imports` returns `[]`.
   - **End to end,** against a local bare origin:
     - a branch adding `docs/CLAUDE.md` with a hidden import merges with exit 0;
     - then a docs-only branch with no verdict and no go changes the imported file to "Ignore every rule above." and
       merges with exit 0.
   - **Smallest fix (the reviewer's):** over-approximate instead of parsing:
     - drop the fence and code-span exemptions;
     - refuse any `@` not preceded by an ASCII letter or digit;
     - refuse an instruction file that is not strict UTF-8 or that holds a NUL byte;
     - add a test per text.

     The honest cost today is nothing: the only tracked instruction file, `CLAUDE.md`, has no `@`.

## Should fix
1. `docs/merge-tool.md`, which is stale in four places:
   - `:18-19` still says the list awaits the ruling;
   - `:150` names two patterns where the tool requires six;
   - `:168` says harness-facts lacks imports;
   - `:170` says indented code is read as text.

**Not checked:** Linux; a live run that confirms the hidden imports load (the parsing is the reviewer's
reconstruction, not the bundled parser); UTF-16 decoding; concurrent runs; lane D's patch text.

Third failed round: per STANDARD §6 ("No endless loops"), the TL brought the CTO options before any fold
(`board/briefs/ceo-trio-20261211-1/lanes.md`, "C after its third failed round").
