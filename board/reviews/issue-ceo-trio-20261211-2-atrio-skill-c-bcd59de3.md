---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-atrio-skill-c
head: bcd59de3f56f493e926341bd7bb80637a7c697fa
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane T, option C, final fold, at bcd59de3: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result. Delta-only, per `-2/cto/11`: 6a0f585..bcd59de, one commit, six
lines of `skills/atrio/SKILL.md` (CEO-gated). Class: high-assurance. The full file was reviewed at 6a0f5854; that
review's Must 1 and Should 1 are the scope here.

**Must 1 (at 6a0f5854): resolved.** The description says `/atrio` "reports which guards the project holds (it
installs none yet)", true to section 4, mode B and `-2/cto/10`; the gauge's hooks are not guards.
**Should 1 (at 6a0f5854): resolved for step 7.1 and the sweep;** one part remains (Should 1 below).

## Must fix
None.

## Should fix
1. `SKILL.md:60-61` with `:80-83`: a rename step 3 holds back can still be applied by steps 7.3 to 7.5, which write by
   the standard's names (the `write_allowlist` keys of `.claude/atrio.json`, a role skill's `name:`, the `-oldtonew`
   skills). Example: this repository cloned as `atrio-fork`; the hook says `role atrio-tl`, and a config keyed
   `atrio-fork-tl` makes the guard refuse every write (`tools/atrio_guard.py:846`). It fails closed. Fix: "Such a role
   keeps its old name in everything else this window writes: the keys of `.claude/atrio.json`, its skill's `name:`
   and its `-oldtonew` skill."

## Nice to have
1. `SKILL.md:6` is 125 characters, over the file's wrap; inside a folded YAML block, so the description reads
   correctly.
2. `SKILL.md:39-41` against `:60`: step 3 now needs hooks in agents' frontmatter, which the inventory never reads
   (the earlier Nice 1, now with a second step depending on it).

## Independent evidence (the reviewer's own)
A walk of mode A on a project whose role skill `foo-lead` carries a hook naming `foo-lead`: the rename is held back
and listed for the CEO, 7.1 applies no rename and no sweep, 7.4 keeps the hook byte for byte, no hook is written,
removed or rewritten; the open points are 7.3 to 7.5 (Should 1). Repeated with this repository's guard on an
`atrio-fork` clone, traced through `role_decide`. Text rule, line widths and the front matter's folding checked on the
raw blob. Public-repository check on the diff and the commit message: clean.

**Not checked:** a live `/atrio` run (whether the harness takes a skill's slash name from `name:` or the folder);
the test suite (no test reads this file); the file outside the six changed lines.
