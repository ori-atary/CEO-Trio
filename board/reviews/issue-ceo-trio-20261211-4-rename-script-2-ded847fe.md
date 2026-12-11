---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-rename-script-2
head: ded847fec089424ad1069ff4b5448ea1a9752e06
class: high-assurance (output CEO-gated)
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N2a phase 1 at ded847fe (round 2): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer). The same work as round 1
(`issue-ceo-trio-20261211-4-rename-script-878e4b4f.md`), re-cut as one plain commit on main a157399. Head:
`950 passed, 1 skipped` (the dormant name check). The script on a fresh copy, with `--in-force` and the patch out
of the repo: 8 renames, 24 edits, 11 `.claude/**` files to the patch, none written under `.claude/**`, `board/**`
or history. The patch is byte-identical to trial-3's; deterministic under `core.autocrlf`; a second run and a double
rewrite change nothing. With the patch applied: `951 passed, 0 skipped`, the check live, 0 problems.

**Round 1:** Must-fixes 1 to 3, Should-fixes 1 to 3 and Nice-to-haves 1 to 5 are closed, each with tests.

## Must fix
None.

## Should fix
1. The documented test command (`pytest skills`: `CLAUDE.md:14`, `.claude/trio/PROFILE.md:10`, the role skills and
   agent definitions) never runs the name check in `tools/rename/`. Fix: a named check for the N3+D patch, "`skills
   tools` wherever the test command appears", and the `CLAUDE.md` line in the cut-over's CEO-gated set.
2. `rename_lib.py:103-113`, `name_map.json:336`: a keep region whose end is not found exempts the rest of the file
   from the script and the check, silently (proved: 19 old names kept, 0 reported). Fix: stop with an error; a test.
3. `name_map.json:50`, `:54`: history-path templates (`board/briefs/ceo-trio-<yyyymmdd>-<n>.md`, `issue/ceo-trio-<slug>`
   and the like) are neither renamed nor flagged. Fix: require a real id (`ceo-trio-\d{8}-\d+`); negative tests.
4. `name_map.json:137`: `CEO-Trio_LOGO.jpg` becomes `ATRIO_LOGO.jpg`, which the check rejects. Fix: map
   `CEO-Trio(?=[_.][A-Za-z])` to `atrio`, or an entry for the logo's name.

## Nice to have
1. `rename_lib.py:232`, `:250-254`: missed forms (`CEOTrio`, "the trio guard: refused", `import ATRIO`,
   `ATRIO = 1`, `ATRIO()`, `skill: ATRIO`, `[ATRIO]`).
2. `rename.py:144-145`: a `--patch-out` inside the repository only prints a note; refuse it.
3. `rename.py:130`: `--in-force 2026-13-45` is accepted; parse with `date.fromisoformat`.
4. `rename_lib.py:314-316`: the check skips a tracked non-UTF-8 file silently; report it.
5. The version note reads "renamed, no rule changed"; the ruling reads "renamed; no rule changed".

**Not checked:** WSL; the README swap and the cut-over checks; lanes landing before the freeze; the N3+D patch beyond
the script's renames; any live run.

**The TL's disposition:** merge at this head (the tools rename nothing and stay dormant). Should-fixes 2 to 4 and the
Nice-to-haves go to lane N2a-tail, reviewed before the freeze (the N1-tail precedent). Should-fix 1 becomes a named
check for N3+D.
