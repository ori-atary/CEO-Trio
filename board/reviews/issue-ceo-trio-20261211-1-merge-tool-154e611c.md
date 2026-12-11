---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-merge-tool
head: 154e611ce45ff297a14482a01201fb7ffc05bc07
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane C at 154e611c (round 5): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly). Suite at the head:
`362 passed, 3 skipped`; merged onto origin/main 086eaf9 (clean): `951 passed, 14 skipped`.

**What this change does:** the ruling `2026-12-11-gitattributes-governing.md`. `**/.gitattributes` joins the
required governing patterns (seven in all). The tool refuses a merge result where any instruction file
(`CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, any depth, any ASCII case) has `filter` or `working-tree-encoding`
set (`git check-attr --cached -z --stdin`). A non-blob instruction entry is refused. The tree is written before the
checks, compared after the suite, and the merge commit is built from exactly that tree. The docs name all seven
patterns. Stage 1 passes.

**Prior Must-fixes:** rounds 1 to 4 are closed (round 4 confirmed end to end, by the pattern and by the attribute
check). Round 4's Should-fix and both Nice-to-haves are closed, each caught by a test.

## Must fix
None.

## Should fix
1. **For the CEO's ruling** (`tools/merge.py:147-159`): an instruction file that holds invisible Unicode (tag
   characters spelling an instruction) merges with a PASS and the CEO's go, and a terminal or `git diff` shows only
   the visible text (probe H1). The same gap applies to every CEO-gated text (`skills/*/SKILL.md`, `STANDARD.md`).
   Smallest fix: refuse a character in Unicode categories Cf, Co, Cn or Cs in an instruction file. Main holds none
   today. Not a Must-fix: it needs a stage-2 PASS and the CEO's go, and no ruling covers this content.

## Nice to have
1. `docs/merge-tool.md:17-18` exceed the 120-column wrap.
2. `tools/merge.py:230-236` (`read_blobs`): for an existing non-blob object the contents are not skipped, so the
   following entries parse out of step. It fails closed today. Fix: skip `size + 1` bytes for any three-field header.

**For the CTO, outside lane C:** `board/briefs/**` and `board/state/**` are docs-class, so a branch can rewrite a
brief or a state file and merge with no review, and roles read those files at boot. That is a config gap, not a tool
gap.

**Probes:** a macro-set filter; attributes from `info/attributes` and `core.attributesFile`; `core.ignorecase`;
the patterns `*`, `[Cc]LAUDE.md`, `/CLAUDE.md`, `*.md`, `docs/**`; the round-4 attack with a verdict and a go; name
variants of `.gitattributes`; five injected faults, each caught. All refused or caught. **Not checked:** Linux; a
live run (whether a model acts on tag characters); whether `&#64;` is read as an import; per-worktree config of the
main checkout; two copies of the tool at once.

**The TL's disposition:** merge at this head (STANDARD §6). Should-fix 1 goes to the CTO for the CEO's ruling;
if ruled, it joins brief 4's lane N2b, which changes the merge tool next. The Nice-to-haves join N2b.
