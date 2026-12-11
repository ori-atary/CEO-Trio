---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-tail
head: 7b1d07f12b18eeffe6fa544a2a96fd01e889fb76
class: high-assurance (output CEO-gated)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N2a-tail at 7b1d07f1 (round 3): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer). Full suite at the head: `1292 passed,
4 skipped`. The script on a fresh clone: 8 renames, 27 edits, 11 governing files; with the patch applied the check is
live with 0 problems and the suite gives `1293 passed, 3 skipped`. The version line, `install.py`'s table, the
CEO-approved README lines, all 10 article lines, history and `board/**` come out right; a second run changes nothing.
About 40 marker spellings, about 500 name-in-context cases and 21 article cases probed.

**Rounds 1 and 2:** closed. Hand markers are removed (`/cto/20`): no marker spelling can keep a block, and the seven
round-2 spellings stop both tools.

## Must fix
None.

## Should fix
1. `tools/rename/rename_lib.py:105-137`, `:140-142`: a keep anchor (`keep_lines`, `keep_regions`,
   `record_sections`) that matches nothing keeps nothing, silently (proved: rewording `docs/adopting.md`'s anchor
   or `GENERATIONS = (` converts the kept text, check 0). Every anchor matches today. Fix: refuse to run when an
   entry matches nothing in its listed paths; a test over the real tree.

## Nice to have
1. Script output the check rejects, not in the human list: `CeoTrio`, `CEOtrio`, `CEOTrios`, and an article at the end
   of a line before `/trio`. Loud; none in the tree.
2. Article gaps, silent: a quote, `_`, `(` or `<code>` before the slash. None in the tree.
3. `Trioguard` is neither renamed nor flagged (`name_map.json:183`, `rename_lib.py:299`).
4. The stop fires on prose such as `Files to rename. Keep the old ones.`; typos inside the words are missed. Name
   both as limits in the map.
5. Stale text: the `transform_text` and `KeepRegionError` docstrings, and `_binary_paths_note` ("by path").
6. The binary-glob test is written twice (`rename_lib.py:263`, `:277`).

**Not checked:** WSL or Linux; escaped forms; the README swap; the N3+D patch beyond the script's renames; the run on
the frozen head; any live run.

**The TL's disposition:** merge at this head. Should-fix 1 and Nice 3 to 6 go to one last small fold, reviewed before
the freeze.
