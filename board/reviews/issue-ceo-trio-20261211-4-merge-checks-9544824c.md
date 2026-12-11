---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-merge-checks
head: 9544824cdfe48e019be297dd74d18fa21a418294
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: [S3]
---
# Review of lane N2b at 9544824c (round 2): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly).

**Round 1 is closed:**
- **The main-window probe:** the worker's two mutations and the reviewer's own, made in `tools/atrio_guard.py` under
  the real settings, are all refused.
- **The Cc rule:** 77 cases (11 control characters in 7 kinds of file) are all refused, and CRLF passes.
- **The rest:** Should-fix 2 and Nice-to-haves 1 to 4 are closed. Lane C's closed routes stay closed, and a malformed
  `main_only` is refused even for an empty diff.
- **The governing patch's real settings.json** (19d0678): the tool finds `tools/atrio_guard.py`, a harmless branch
  merges, and three breaks are refused.

**Suites:** `1515 passed, 4 skipped` at the head; merged onto 2c1f43f, `1344 passed, 1 skipped` plus
`171 passed, 3 skipped` (`test_merge.py` alone, about 24 minutes).

## Must fix
None.

## Should fix
1. `tools/merge.py:355-358`: the main-window probe sends Bash only. A guard broken only for non-Bash main-window calls
   merges, and once armed it would leave every window without Read, Write, Edit or Agent. Today's main-window path
   ignores the tool, so today's accidental breaks are caught. Fix: one main-window call per tool kind, plus a test.
2. `tools/merge.py:300`, `:331`: a hook command in another form is ignored silently, and the fallback guard is probed
   instead: `"$CLAUDE_PROJECT_DIR"/x.py` (the docs' own form), `${...}`, or a relative path. The governing patch's
   form is read correctly. Fix: refuse an unreadable hook command naming a `.py`, or read those forms.
3. **For the CEO:** text hidden in variation selectors (category Mn) after an emoji merged with a PASS and a go, and
   so did U+2028, U+3164, U+034F and U+2800. None is on main. If the CEO extends the ruling: refuse U+E0100 to U+E01EF,
   and runs of more than one variation selector.

## Nice to have
1. `:358`: the role probe stops before the seat check.
2. `:354-357`: the Write probe assumes an unnamed agent may write `docs/`.
3. `:564-573`: `main_only_hit` repeats `trio_paths.match_any`.
4. `docs/merge-tool.md:288`: says the tool "does not call a hook".
5. `tools/test_merge.py:1096`: 128 columns.
6. Commit 6b7eaf9 is titled "WIP: merge tool checks".

**Not checked:** Linux; a live armed session; whether a model reads variation-selector text; the suite on main after
ff32f4b; the rename's conversion of `merge.py`'s config name and `GUARD_ENTRY`; two copies of the tool at once.

**The TL's disposition:** merge at this head. Should-fixes 1 and 2 and Nice-to-haves 1 to 5 go to a small follow-up
before the freeze. Should-fix 3 goes to the CEO through the CTO. Nice-to-have 6 is accepted: rewording the title would
move the head away from its verdict. The merge commit says what changed.
