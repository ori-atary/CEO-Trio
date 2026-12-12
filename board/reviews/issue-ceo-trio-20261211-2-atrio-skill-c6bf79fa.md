---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-atrio-skill
head: c6bf79fa5168de459f651c08151fe1b414b123cd
stage: 2
verdict: FAIL
must_fix: [1, 2]
ceo_only: []
---
# Review of lane T, round 2, at c6bf79fa: FAIL

Recorded by the TL from the reviewer's own result. Scope: a full stage-2 review of 7b3b7da..c6bf79f (one commit:
`skills/atrio/SKILL.md`, `tools/atrio_check.py`, its tests), every earlier finding, and stage 1 for the branch.
Stage 1 passes. This is round 2; under `-2/cto/8` the lane stops.

## Must fix
1. `tools/atrio_check.py:266-278` (with `:84-99`): a role skill's second hook naming a missing script still reads
   "present". Only scripts followed by `role` are compared; a command `merge.hook_scripts` cannot read is skipped; an
   unquoted YAML `command:` is not read. Reproduced with three forms of a second hook in the TL skill, each exit 0;
   a missing script exits 2, so the role window is refused every call at boot. The earlier M2, not closed.
2. `skills/atrio/SKILL.md:127-133`: the setup gate is the single "guard script: starts" line. Reproduced: a guard
   that crashes on any Write, and one whose role entry crashes, each keep "starts" ok beside failing probe lines, and
   the skill then writes the fail-closed hooks (the lock-out `-2/cto/6` forbids). The merge tool's own probe refuses
   on any failed call, so the skill's gate is weaker than the tool's. Fix: no hook unless every probe line is ok,
   with only the hook, gauge and `roleopt.json` lines allowed to read "absent".

## Should fix
1. `tools/atrio_check.py:272-276`: a role skill's event and matcher are not tied to its command; a `PostToolUse`
   hook, or a `Read` matcher with the nine names in a comment, passes.
2. `tools/atrio_check.py:179-193`: `disableAllHooks: true` in either settings file is not noticed.
3. `tools/atrio_check.py:194`: only the first sub-agent hook is probed; a second one whose script exits 2 passes.

## Nice to have
1. `docs/atrio-check.md:31`: a project's own name can carry a banned word; say the check's own text never does.
2. `SKILL.md:137-139`: no instruction for a refusal whose reason is not the guard's.
3. `SKILL.md:140`: in mode B the check runs before `/compaction-roleopt`, so the gauge lines read FAIL on a correct
   setup.
4. `SKILL.md:25`: "Where the guards are installed" omits STANDARD §2's "and its live tests pass".
5. A settings hook without `|| exit 2` (fail-open) reads "present".

## Earlier findings (review at 7b3b7da1)
M1 resolved as asked (its gate's content is now Must 2). M2 partly resolved (the one-hook cases fail; Must 1 is the
rest). S1 to S6 and Nice 1 to 3 resolved, each reproduced or read.

## Independent evidence (the reviewer's own, outside the repository)
`tools/test_atrio_check.py`: 30 passed. Every earlier case reproduced against the head with the right result. New
hostile inputs N1 to N4 passed when they should not (above); N7, a second hook through `-m`, was caught. Two
injected guard faults gave the gate failure of Must 2. Every case left the project unchanged. Text rule on the
CEO-gated file: clean.

**Not checked:** any live run (the model-invocation flag, the probe flow, whether the harness honours
`disableAllHooks` and frontmatter events as assumed); `tools/merge.py` (not in this delta).
