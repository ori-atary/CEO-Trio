---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-merge-checks-tail
head: 94ad60cf1204b65591fa7eef38f7008e298cf2b4
class: high-assurance
stage: 2
round: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of N2b-tail at 94ad60cf (round 2): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, judging strictly).

**Round 1 is closed:**
- `1 / 0` in `_class_of`, a crash in the in-repository write branch and a broken `classify` are all refused.
- The `#`, `-c`, single-quoted `$` and module hook forms are refused.
- Three rename-code mutations (zero-width space, no-break space, word joiner) fail the renamed-tree test.
- Edit and Read breaks are refused, and so is a role guard breaking after the allowlist match.

**The allowlist:** it is read from the base config, a branch changing it is refused, and a malformed key refuses
every merge.

**Suites:**
- At the head: `1372 passed, 4 skipped` plus `test_merge.py` `237 passed, 3 skipped`.
- Merged onto bf43ea4: `1375 passed, 1 skipped` plus `237 passed, 3 skipped`.
- Main's rename on a clone, committed: `test_merge.py` `237 passed, 3 skipped` (the rename-proof test holds).

## Must fix
None.

## Should fix
1. `tools/merge.py:520-525`: the role entry is probed with Write only. A role guard broken only for Bash or Agent
   merges, and once armed every role window would lose Bash or Agent; the CEO's `/trio` window can repair it. Fix:
   send the role entry the main window's calls, plus a test.
2. `:438-445`: a hook script not followed by `role` or `subagent` (a variable entry, or `-m`) is never probed, and
   the fallback is probed instead. Only main's own governing settings can carry such a command.

## Nice to have
1. `:433`: an unused `before`.
2. `docs/merge-tool.md:242-243`: still says "on a clone".
3. `:510`: the in-project probe path is fixed, not chosen with `classify`.
4. `:403-445`: role hooks in skill frontmatter are not read.

**Not checked:** Linux; a live armed session; a real-repository end-to-end merge; two copies of the tool at once.

**The TL's disposition:** merge at this head, after N6-fix's merge. The Should-fixes and Nice-to-haves go to the
post-cut-over list: both Should-fixes are latent, since only the governing settings set in the CEO's window could
trigger them, and a broken role window can be repaired from `/trio`.
