---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-atrio-skill-c
head: 62f60b86586a4b58354f912afa98a16223a687cb
stage: 2
verdict: FAIL
must_fix: [1, 2, 3]
ceo_only: []
---
# Review of lane T, option C, at 62f60b86: FAIL

Recorded by the TL from the reviewer's own result. One commit on 1525074, changing only `skills/atrio/SKILL.md`
(CEO-gated), under `-2/cto/9`. Class: high-assurance. Stage 1 passes: it serves CEO §3.1, §3.3 and §3.6 and the
ruling; one CEO-gated file, no governing path, the parked check not named.

## Must fix
1. `SKILL.md:80` with `:128-129`: mode A step 7.4 rewrites each role skill "with no hook line". At c6bf79fa section
   4 wrote the hooks back; under option C nothing does. Run here, mode A strips the armed role guard hooks
   (`.claude/skills/atrio-{cto,architect,tl}/SKILL.md`), turning off I1, I2 and I8, and the report still says
   "present". In an adopting project its own role-skill hooks go silently. Fix: keep every hook line a skill
   already holds, add none; section 4 says `/atrio` changes or removes no hook already in a project.
2. `SKILL.md:101-102`, `:115-116`: mode B writes STANDARD §12's settings files "with no hook", and discovery never
   reads `.claude/settings.json`, so a project's own hook (for example a secrets scanner) is overwritten with no
   backup and no report line. Fix: `/atrio` writes neither settings file; an existing one is left unchanged.
3. `SKILL.md:115-116`, `:123-124`, `:134`: the file says `/atrio` writes no hook in `.claude/settings.local.json`,
   then runs `/compaction-roleopt`, which adds four gauge hooks there (`skills/compaction-roleopt/SKILL.md:32`). Two
   orders that cannot both hold; either the gauge is not installed, or hooks the file says are never written appear
   with no report line. Fix: narrow the rule to guard hooks (none running `tools/atrio_guard.py`), add the gauge's
   fail-open hooks to the report as "installed, unverified", correct the commit message; the CTO confirms that
   `-2/cto/9`'s "no hook" leaves out the gauge.

## Should fix
1. `SKILL.md:108`: generated role skills still "arm and test the guard"; with no guard the boot's refused write
   succeeds, and STANDARD §8 then sends every role read-only. Fix: use §8's no-guard boot (skip the test, say so).
2. `SKILL.md:130-131`: a refusal by a project's own hook would move the guard from "unavailable" to "installed,
   unverified". Fix: quote any other reason on its own line, changing no mechanism's state.
3. `SKILL.md:125-129`, `:141`: "this repository" reads, in a stranger's window, as its own project; the in/out test
   mixes files and history; role guard hooks are placed in `.claude/settings.json`. Fix: one test by files (the three
   tools and the sub-agent hook present; today only the ATRIO repository), else "unavailable".

## Nice to have
1. `:25`: "Where the guards are installed" omits "and its live tests pass" (carried from c6bf79fa Nice 4).
2. `:30-31`: "A sub-agent's write is refused" overclaims; say "a sub-agent's governing write".
3. `:71-72`: "before the merge tool is armed"; `/atrio` arms nothing now; say "where the merge tool is used".
4. `:131`, `:137`: whether the harness prefixes the deny reason the model sees is unchecked (if so, refusals are
   under-reported, the safe direction).

## Independent evidence (the reviewer's own)
Text rule on the file and the commit message: clean. Every path the file names checked against `main`'s tree: none
missing. A step-by-step walk of mode A run here and of mode B in an empty project, listing every file the window
writes (the source of Must 1 to 3). A requirement table: met for model invocation, the authority statement, its end,
read-only discovery, drafting sub-agents, the four-part report, "unavailable", "present" with the pointer, scopes
`-2/3` and `-2/4`; not met for "no hook written" and "no existing hook changed".

**Not checked:** any live run; how the harness shows a deny reason; `/compaction-roleopt`'s own writes beyond the
lines cited.
