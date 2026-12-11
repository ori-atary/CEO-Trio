---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-guard-fix
head: 1af90b95cb03afa9bf928ecc537c0881e364f861
class: high-assurance
stage: 2
round: 3
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of N6-fix at 1af90b95 (round 3): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer, against the CEO's guard bar).

**Rounds 1 and 2 are closed:** `timeout` and the other wrappers, Start-Process in every form, `npx.cmd`, backticks,
`{claude`, and the budget before a redirect.

**Evidence:** 990 real hook calls (the guard as a subprocess) for worker, reviewer, an unnamed type, TL, CTO and
Architect, in Bash and PowerShell.
- **Must-pass, all 25 forms pass for every caller:** the commit trailer (in `-m`, `--trailer`, here-documents and
  PowerShell here-strings), the PR footer, and the `.claude` paths.
- **About 75 start forms** are refused for every non-TL caller, and for the TL in the project.
- **The TL's capped form:** it passes only in scratch, and is refused without a budget, with a bad budget, in the
  project or its parent, with `--add-dir` into the project, or with two starts.
- **The accepted price, and the capitalised limit,** behave as the doc says.

**Suites:**
- At the head: `1719 passed, 4 skipped`.
- Merged onto ca612ae: `1722 passed, 1 skipped`, plus `test_merge.py` `171 passed, 3 skipped`.

## Must fix
None.

## Should fix
1. `tools/trio_guard.py:713-715`: the scratch check accepts a `cd` into a folder that does not exist. So
   `cd <scratch>/typo; claude -p ...` would start a capped session in the project. Fix: require the folder to exist,
   or refuse a `cd` joined to the start by `;`.

## Nice to have
1. `:571`: the package pattern needs `[/\\]`.
2. `docs/trio-guard.md:97` understates `env -i` and `eval` (both are refused).
3. `:196`: name a script file holding the plain word.
4. `:30-56`: no rule line for the claude-start rule.
5. Over-long lines.

**Not checked:** live runs; Linux and macOS; a real hook's cwd and stdin; PowerShell's short parameter names.

**The TL's disposition:** merge at this head. Should fix 1 matters for the TL's own live runs. Until it is fixed,
the TL writes each live-test line with `&&` after the `cd`, never `;`. The fix and the Nice-to-haves go to a
follow-up after the cut-over.
