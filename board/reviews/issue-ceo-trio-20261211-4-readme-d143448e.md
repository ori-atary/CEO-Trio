---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-readme
head: d143448e4235b8bf8175be47c3a348031dc6e7df
class: CEO-gated content, go recorded (scoped review)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of the README lane at d143448e: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result. The CEO's go: `board/decisions/2026-12-11-readme-atrio.md`
(forward line, d380d64).

**What it does:** `README.md` becomes the approved ATRIO draft and the draft is deleted. Today's paths and commands
stay, a temporary first line says the rename is under way, and the standard shows v2.2 until the cut-over.

**Checks:**
- **Draft diff:** the README differs from the draft only by the allowed changes: the header becomes the temporary
  line, v2.2 replaces v2.3 at lines 18 and 784, and there are 16 name swaps back to today's form.
- **Links and commands:** 17 relative links and 4 anchors resolve; every command is true on main.
- **The three approved lines** (62, 63, 796) are byte-identical to the draft.
- **Clean text:** no private data, control or invisible characters, or em dashes.
- **Main's rename script on a clone:** all 16 swaps return to `atrio` and the approved lines stay verbatim. The
  temporary line passes through, and v2.2 stays in both places, so the runbook must remove the one and set the other
  to v2.3.
- **Suite at the head:** `1473 passed, 7 skipped`.

## Must fix
None.

## Should fix
1. `tools/rename/test_real_files.py:23-25`: the three real-file checks of the approved lines point at the deleted
   draft, so they now skip. Fix: point them at `README.md` (a code-class delta, reviewed).
2. `docs/adopting.md:185`: still names the deleted draft.

## Nice to have
1. `tools/rename/name_map.json:58`: the reason text still names the draft.

**Not checked:** external URLs and pictures, the README as GitHub renders it, and the runbook.

**The TL's disposition:** merge at this head. Should fix 1 and Nice 1 go into the rename follow-up commit, reviewed
with N6-fix's next round. Should fix 2 is a docs fix on main after the merge.
