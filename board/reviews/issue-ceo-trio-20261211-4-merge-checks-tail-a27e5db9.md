---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-merge-checks-tail
head: a27e5db9bd935e38571f222556337209d3269c19
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of N2b-tail at a27e5db9: FAIL (the probe no longer reaches the guard's in-repository write path)

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly).

**What holds:**
- The allowlist is read from the base config, so a branch changing `allowed_text` is refused as a governing
  change, even with a PASS and a go.
- 12 malformed keys on main refuse every merge, and a narrower key is obeyed.
- 22 characters are refused at unit level, and 25 end to end; the four allowed characters with CRLF pass.
- Each main-window break of Bash, Write, Read and Agent (12 cases) is refused, and all 8 readable hook forms are read.

**Suites:** `1593 passed, 7 skipped` at the head, and the same merged onto b77391b.

## Must fix
1. `tools/merge.py:441`, `:445-451`: every probe Write now names a file outside the project, so the guard's
   in-repository path (`_class_of`, `classify`, `no_write`, the records check) is never run. A branch putting `1 / 0`
   in `_class_of` merged end to end; armed, it blocks every in-repository write. Main's tool (f33b18f) refuses it.
   Fix: add one sub-agent Write to an in-repository docs-class path (the guard answers and never writes), with a test
   built from that mutation. The cause is the TL's brief (Nice 2 asked for the outside Write).

## Should fix
1. `:348-372`: some hook commands still fall back silently: `#` inside a word, a `-c "...run_path(...)"` command,
   and `$` in single quotes. Fix: no lexer comments; refuse when `.py` occurs more often than tokens ending in `.py`;
   refuse `$` in single quotes. Only main's own config can carry such a form.
2. `tools/test_merge.py:1017-1033`: at the merge gate the rename test clones main's tree, not the merge result, so a
   branch that makes `rename.py` emit text outside the set passes. Fix: build from the working tree's tracked files.

## Nice to have
1. `:445-448`: send Edit and SendMessage main-window calls too.
2. The seated role's Write goes outside the project, so the allowlist match is not reached. Send it to an
   allowlisted path, or reword the doc.
3. `:401-410`: the module form (`-m tools.x_guard`) and `--entry` fall back silently.
4. `docs/merge-tool.md` lost its final newline.

**Not checked:** Linux; a live armed session; the head merged onto 78b4f28; two copies of the tool at once.
