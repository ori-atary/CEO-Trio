---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-tail
head: c245b8132aaccc8c4337db768fd432fe5c39f992
class: high-assurance (output CEO-gated)
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of lane N2a-tail at c245b813 (round 2): FAIL (misspelled markers still slip past the marker shape)

Recorded by the TL from the reviewer's own result (a fresh reviewer). Full suite at the head: `1210 passed,
4 skipped`. The script on a fresh clone: 8 renames, 27 edits, 11 governing files to the patch; nothing under
`.claude/**`, `board/**` or the consults. With the patch applied: `1211 passed, 3 skipped`, the check live and
0 problems. The version line, `install.py`'s table and the article rule at all 8 sites come out right; a second run
changes nothing. About 150 crafted inputs and 15 full script runs.

**Earlier findings:** df3a4e72's Must 1, Should 1, Nice 1 and Nice 2 are closed. Nice 3 is partly closed.

## Must fix
1. `tools/rename/rename_lib.py:181` (`_MARKER_SHAPE`): the shape misses common misspellings, so a block marked to
   keep is converted, silently (proved, both tools): `# rename:keep:begin`, `rename:keep–begin` (en dash),
   `rename:keep<TAB>begin`, `rename:keep -begin`, `rename.keep-begin`, `rename::keep-begin`, `renamekeep-begin`.
   It breaks the CTO's bar: any marker-shaped token in any spelling that is not a matched pair stops both tools.

## Should fix
1. `rename_lib.py:226` vs `:342`: the script splits lines with `splitlines()` (CR, form feed, U+2028 and more), the
   check with `"\n"`. A CR-only file or a `.py` file with form feeds holding a marker pair is rewritten by the script
   and then rejected by the check. Fix: one line model in both.
2. `rename.py:36-40`, `rename_lib.py:380-385`: a listed binary file that decodes as UTF-8 is rewritten as text
   (proved: an ASCII-only `.pdf` was edited, which corrupts it). Fix: never read a listed file as text.
3. `name_map.json:102-107`: the article rule needs exactly one space and an optional backtick; two spaces, a tab,
   `**`, `[`, a quote or a line break leave "a /atrio", and the check passes it. Fix: a check finding for
   `[Aa]\s+[`*\["]*/atrio`, with property cases.

## Nice to have
1. `name_map.json:132-149`: more `CEOTrio` forms still become upper-case identifiers (`return CEOTrio`,
   `CEOTrio[0]`, `@CEOTrio`, `CEOTrio2`); the check misses `CEOTrios`, `trioGuard`, `trioguard`.
2. `tools/rename/test_rename.py:490`: `== [] or True` can never fail.
3. `rename_lib.py:268`: a folder named like a binary type (`docs/x.png/`) hides its files from both tools.

**Not checked:** WSL or Linux; escaped forms; the README swap; the N3+D patch beyond the script's renames; the run on
the frozen head; any live run.

Second failed round of this lane: options go to the CTO (STANDARD §6).
