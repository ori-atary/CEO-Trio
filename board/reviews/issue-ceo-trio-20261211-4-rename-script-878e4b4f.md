---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-script
head: 878e4b4fa9e1e39cea2fb97faeff6d29d6191b7e
class: high-assurance (output CEO-gated)
stage: 2
verdict: FAIL
must_fix: [1, 2, 3]
ceo_only: [1]
---
# Review of lane N2a phase 1 at 878e4b4f: FAIL (the script breaks sentences the check cannot see)

Recorded by the TL from the reviewer's own result (a fresh reviewer). Merged onto main 5a0c1c3: `918 passed,
1 skipped`. The script run on 5a0c1c3 with the patch applied: `919 passed`, name check live, 0 violations. The
output is deterministic (identical with `core.autocrlf` false and true), idempotent, and its patch is identical to
the trial's. Stage 1 passes. `.claude/**` is never written into the branch, and history is left alone.

## Must fix
1. **The CEO-approved README text** (`docs/readme-atrio-draft.md:64`, `:65`, `:798`; `tools/rename/name_map.json:63`):
   the script turns it into "ATRIO was formerly named ATRIO", "Moving from ATRIO to ATRIO" and "Migration from a
   ATRIO installation"; used unchanged, the live check flags the same three lines. Fix: keep those lines verbatim
   in both the script and the check (for the draft and `README.md`), with a test. ceo_only: it is the CEO's text.
2. **An active doc's two-generation sentence becomes false** (`docs/adopting.md:44`): "the old names
   (`skills/atrio`, ...) and the new ones (`skills/atrio`, ...)". Fix: a keep anchor; a test that runs the transform
   on the real tracked files and asserts sentences that must survive; and the script prints changed lines whose
   original names an old generation on purpose (`old`, `formerly`, `generation`, `migrat`) for the Architect.
3. **The script rewrites the role state files** (`board/state/cto.md:76`, `architect.md:54-55`, dated lines in
   `tl.md`), so past lines become false and the one-writer rule (STANDARD §1) breaks. Fix: never touch
   `board/state/**`. How those files convert is a scope point for the CTO.

## Should fix
1. `name_map.json:70`: "trio" after a plain word passes in file names (`the trio.json`, `edit the
   trio/PROFILE.md`, `one trio.py`). Fix the lookahead; add negative tests.
2. `rename_lib.py:248-251`: `name: ATRIO`, `cd ATRIO`, `ATRIO.txt`, `ATRIO_GUARD.py`, `ATRIO_Py` pass. Accept only
   a whole variable name `ATRIO_[A-Z0-9_]+`; flag `ATRIO` before `.<letter>`, after `name:` and after `cd`.
3. `rename.py:67-75`: a destination clash is found after earlier `git mv`s ran. Check every destination in `plan()`
   first.

## Nice to have
1. `rename_lib.py:179`: code-block alignment runs in non-Markdown files; limit it to `.md`.
2. Outside a git checkout, `test_repository_name_check` fails with `CalledProcessError`; give a clear message and
   keep it failing.
3. `rename_lib.py:289-291`: the check skips when neither `skills/trio` nor `skills/atrio` is tracked; skip only while
   `skills/trio/SKILL.md` is tracked.
4. The check lives in the exempt `tools/rename/`; say in its docstring that deleting the tools deletes the check.
5. Output wording: `docs/adopting.md:119` "The standard, v2.2"; `tools/atrio_paths.py` docstring "for the ATRIO".

**Not checked:** WSL; the README swap at the cut-over; lanes landing before the freeze; any live run; that the
documented test command (`pytest skills`) never runs the name check (lane D's profile change).
