---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-1
---
# Instruction files at any depth are protected

**The CEO's words**, choosing between protecting them everywhere and leaving the top level only: "Protect them
everywhere".

**The ruling.**
- In `.claude/trio.json`, a `.claude/` folder at any depth is governing (`**/.claude/**`), and a `CLAUDE.md` at any
  depth is CEO-gated (`**/CLAUDE.md`).
- Claude Code reads nested instruction files, so a nested one classed as docs could steer sessions while merging
  unreviewed.
- The change goes into lane D's patch, applied in the CEO's `/trio` window.
- **Until that patch is applied, the merge tool is not used.** Merges follow the interim road in
  `.claude/trio/PROFILE.md`, where the TL checks every path by hand.

Raised by the TL from lane A1's round-7 verdict.
