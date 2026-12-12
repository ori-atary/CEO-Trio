---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-atrio-skill-c
head: 6a0f58544cba3fdd17e47f1aeffb395940641729
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: []
---
# Review of lane T, option C, second head, at 6a0f5854: FAIL (one phrase)

Recorded by the TL from the reviewer's own result. Two commits on 1525074 (62f60b8, 6a0f585), changing only
`skills/atrio/SKILL.md` (CEO-gated), under `-2/cto/10`. Class: high-assurance. Stage 1 passes. Every point of
`-2/cto/10` is met; every earlier finding is resolved except Nice 4, which only a live run can settle.

## Must fix
1. `SKILL.md:6`, the description: "installs the guards where the project holds them". Under option C nothing
   installs a guard (`:126` "No guard hook is written"; `-2/cto/10`). A project holding the guard's files without
   their hooks is promised an install, the body forbids it, and the report says "unavailable". The description is
   read by a person (the skill is not model-invoked), so it breaks the brief's DoD 3 and the point of CEO §3.6. Fix:
   "reports which guards the project holds (it installs none yet)". Not a security or data-loss finding, so the CTO
   may waive it individually (STANDARD §6).

## Should fix
1. `SKILL.md:58-59` with `:77`, `:80`: mode A's renames and its kept hooks are not reconciled. A hook naming a
   renamed role keeps the old name; with this repository's guard an unknown role is refused
   (`tools/atrio_guard.py:83-86`), so a renamed role window is refused every write (for example this repository
   cloned into a folder `atrio-fork`); a project's own hook keyed on the old name silently stops matching. Fix: a
   rename whose old name appears in a hook is listed for the CEO and not applied.

## Nice to have
1. `:40-41` with `:125`: the inventory lists hooks only in the settings files, not in skill or agent frontmatter.
2. `:108-109`: "where no guard is recorded" does not say where; in mode B say the guards are unavailable, so the boot
   skips the test.
3. `:128-129`: the "present" test checks the sub-agent hook but not the role skills' hooks.
4. `:110`, `:113`: generated role skills name "the merge tool" where it is unavailable.
5. Mode B has no "never overwrite an existing file" rule apart from the settings files (an existing
   `.claude/agents/<p>-worker.md` with hooks would be replaced).
6. Lines 25, 30 and 145 run past 120 characters; 143-147 wrap oddly.
7. 6a0f585's message ("Neither settings file is written where one exists") is broader than the file, since
   `/compaction-roleopt` merges into an existing `settings.local.json`.

## Independent evidence (the reviewer's own)
Step-by-step walks, each file written or changed checked against `-2/cto/10`: mode A run here (no guard hook
written, no existing hook removed; the role skills' hook blocks kept byte for byte); mode B in an empty project
(neither settings file written; `/compaction-roleopt` writes the four gauge hooks, reported "installed,
unverified"); a project with its own PreToolUse hook and hooked role-like skills (mode A; its hooks kept, the rename
gap of Should 1). A requirement table quoting the line for each. Text rule, the name check and the public-repository
check on the file and both commit messages: clean. Every path named exists at the head.

**Not checked:** any live run (the model-invocation flag; a prefix on deny reasons); whether `/compaction-roleopt`,
re-run where its hooks exist, duplicates entries or drops the `env` block of `settings.local.json`.
