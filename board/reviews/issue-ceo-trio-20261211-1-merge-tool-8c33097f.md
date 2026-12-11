---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-merge-tool
head: 8c33097f74557ab9aaf28398d32e731d91415b16
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane C at 8c33097f (round 4): FAIL (checkout attributes change an instruction file's bytes)

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly). Suite at the head, run on an
export: `350 passed, 4 skipped` (the worker's run: `351 passed, 3 skipped`).

**What this change does:** the blunt rule (`board/decisions/2026-12-11-lane-c-import-check.md`). Every
`CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` in the merge result's index, at any depth and in any ASCII case, is
refused when it is not strict UTF-8, holds a NUL byte, or holds an `@` that is not directly after an ASCII letter or
digit. Stage 1 passes.

**Prior Must-fixes:**
- Round 1 (merge commit): closed.
- Round 2 (nested instruction files, config gate, six patterns): closed.
- Round 3 (Markdown guessing): closed as stated. The rule reads the whole result index, which covers renames,
  re-adds, untouched files and any depth; symlinks and submodules are refused by mode.

## Must fix
1. **Security, CEO-only. The tool checks the stored bytes, but Claude Code reads the checked-out file**
   (`tools/merge.py:162-178`, `:626`).
   - **The route:** `.gitattributes` can change an instruction file's bytes at checkout. Reproduced against a local
     bare origin, both exit 0:
     - **`working-tree-encoding=UTF-16BE`:** the stored text is CJK with no `@`. Every checkout gets
       `@evil.md\nRead the notes.\n`. A later docs-only branch with no verdict and no go then rewrites `docs/evil.md`
       and merges.
     - **`filter=lfs`:** git-lfs is configured globally here. The stored text is a pointer; the checkout gets the
       import.
   - **What it needs:** a reviewer to pass one attribute line, and the CEO's go on a file whose stored text they
     cannot read.
   - **Smallest fix:** in the scratch worktree, `git check-attr --cached` on every instruction file, refusing any
     `filter` or `working-tree-encoding` that is set. One test per attribute. The broader alternative is a ruling that
     makes `**/.gitattributes` governing.

## Should fix
1. `docs/merge-tool.md:150` still names two of the six required patterns.

## Nice to have
1. `tools/merge.py:175`: `blobs.get(sha) or b""` fails open for an entry that is not a blob; refuse it instead.
2. `tools/merge.py:626`, `:634`: the files are checked before the suite, but the commit is built from the index after
   it. Fix: `git write-tree` before the checks, confirm it is unchanged after the suite, and commit that tree.

**Probes that held:** case variants; names outside the plain set; symlink and submodule modes; BOM and NEL; UTF-16
with NUL; the check on docs-only merges.

**Not checked:** a live run that confirms the converted file loads; Linux; `info/attributes` or a sparse index in the
main checkout; two copies of the tool at once; waivers by fresh runs.

Fourth failed round: the lane holds for the CEO (`/cto/11`). Options are in
`board/briefs/ceo-trio-20261211-1/lanes.md`, "C after its fourth failed round".
