---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-claude-md
head: 37f9bf83b99bbc70fa0313c09a22c4b6087c8951
class: fast
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of lane E at 37f9bf83: FAIL (one Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier).

**What this change does:** two changes to `CLAUDE.md`, nothing else: the CEO's vision line as its own paragraph after
the opening paragraph, and the Tests bullet pointing at `.claude/trio/PROFILE.md` instead of repeating the command.

**Stage 1: PASS.** Both changes are what the go (`board/decisions/2026-12-11-claude-md-test-command.md`) and scope
`/5` and `/7` approve; class right.

**Passed:** the vision line matches the decision record word for word (checked mechanically, line breaks and quote
markers ignored); no line over 120 columns; the rest of the file byte-identical; nothing public-unsafe.

## Must fix
1. `CLAUDE.md:18` says "the command and its machine rules are in `.claude/trio/PROFILE.md`". The profile holds the
   command and the test policy; the machine rules (interpreter, forbidden commands, the pytest autoload rule) live in
   the private installation profile, as the file's own first bullet says. A session following the pointer would run
   the suite without the autoload rule, and governing text would invite machine rules into a public file. Fix: "the
   command is in the "Tests" paragraph of `.claude/trio/PROFILE.md`; `<PY>` and the machine rules come from
   LOCAL.md." The go's wording ("Point to the profile") covers it; the go binds to the new head.

**Not checked:** the suite (this head changes only `CLAUDE.md`); lane D's patch, not yet written.
