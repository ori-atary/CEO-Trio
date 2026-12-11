---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-install
head: e3cbe05fc2dd15e75218900b55bf1e74be5df27c
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane I at e3cbe05f: PASS-WITH-MINORS (round 2)

Recorded by the TL from the reviewer's own result. This is a fresh reviewer; the first round-2 reviewer hung
mid-command and was stopped (backlog item 17). The suite at the head, run on an export: `55 passed` on Windows, and
`55 passed` in the WSL distro `ceo-trio-test`. The reviewer's CLI runs all used a temporary config folder:
- a linked parent `skills/` with `--replace` is refused as CONFLICT, and the checkout is unchanged (Windows and WSL);
- a failure partway through prints what was already done and the failing action, then exits 1;
- `--replace` backs up and names the backup;
- `--uninstall` removes only the links.

**Stage 1: PASS.**

**Prior findings:** 1 to 7 are all closed. For 2, the install path is closed and the uninstall path is open, as S1.

## Should fix
- **S1.** `install.py:329-341`: `uninstall` has no failure report. If a later removal raises, the earlier removals are
  never printed. No user data is lost, but it breaks "report exactly what it changed". The fix is the same handling
  as `install`, with a test.
- **S2.** `LOCAL.example.md:35-47`: CEO §3.2 asks for supported model tiers and harness requirements, but the example
  gives only `<model id>`. Name the requirement: a 1M-token window and the minimum Claude Code version.

## Nice to have
- **N1.** `install.py:34-37, 196`: a config folder inside the checkout is accepted; refuse it with `_inside`.
- **N2.** `install.py:231`: the `--replace` plan should show the real path when `skills/` is a link elsewhere.
- **N3.** `adopting.md:74-88`: the WSL record should name the head it ran at.
- **N4.** The plan and the report leave out the folders the installer creates.

**Cross-lane (from lane G's review):** `LOCAL.example.md` already carries `context_window: 1000000`, marked
validated. It is inert until lane G merges, and then it would set the denominator before lane P confirms it (scope
`/2`). The TL's follow-up is in `board/briefs/ceo-trio-20261211-2/lanes.md`.

**Not checked:** a live `claude` run through a link on Linux; the `mklink /J` fallback; macOS; Ctrl-C; `install.ps1`
itself; mutation testing.
