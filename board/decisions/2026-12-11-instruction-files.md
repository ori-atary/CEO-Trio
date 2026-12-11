---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-1
---
# More instruction files are protected, and tracked instruction files use no imports

**The CEO's words**, choosing among the recommended protection, gating without an import ban, and discussing first:
"As recommended".

**The ruling.** It extends `2026-12-11-nested-governing-files.md`; nothing is superseded.
- CEO-gated at any depth, beside `**/CLAUDE.md`: `**/CLAUDE.local.md` and `**/AGENTS.md`.
- Governing, beside `**/.claude/**`: `.mcp.json` and `.worktreeinclude`.
- A tracked instruction file may not hold an `@` import. The merge tool refuses a branch that adds one, and `/trio`'s
  audit lists any that already exist with the CEO's options before it arms the merge tool (scope
  `ceo-trio-20261211-2/4`).
- Why: Claude Code reads each of these as instructions or settings (`CLAUDE.local.md` and `AGENTS.md` as memory,
  `.mcp.json` as servers loaded without a prompt in `-p` runs, `.worktreeinclude` at worktree creation, and an import
  pulls another file in as instructions). Classed as docs, any of them could steer sessions while merging unreviewed.
- Where it lands: lane C's prepared fold (839457b5) after a full suite and a fresh review, and the patterns in lane
  D's patch for the CEO's `/trio` window.

Raised by lane C's second review (9ea6f31f).
