# The ATRIO cut-over, stage 2: the folder's move (brief ceo-trio-20261211-4, runbook step 12)

Written by the CTO on 2026-12-12 at 04:25 local, **after the fact**. The window that ran stage 2 (a plain window the
CEO opened one folder up, with no role) closed before it wrote a record, so this is rebuilt from what can still be
read on disk and in git. It is not a first-hand log: a check that window ran and pasted to the CEO is not quoted
here, and what no one can read now is listed under "Not checked". The step's instructions are private (they name
machine paths) and live in the installation profile, beside `LOCAL.md`; the runbook is
`docs/atrio-cutover-runbook.md` on `issue/ceo-trio-20261211-4-rehearsal-6` at b21c66a.

**Result: the folder moved. The checkout, its links and its per-project folder all resolve under the new name, and the
three role windows booted from it at step 13.**

## What the evidence shows

| Planned act | Evidence, as read at 04:23 to 04:25 |
|---|---|
| Rename the project folder to `atrio` | The checkout's top level is the new folder; `git status -sb` shows `main...origin/main` with only the CEO's two images untracked; `git worktree list` shows one line, the checkout. |
| The installer remakes the two skill links into the new folder | Both links in the personal skills folder, `atrio` and `compaction-roleopt`, are directory junctions dated 04:09 that resolve into the new folder's `skills/`. No link in that folder dangles. |
| Copy (not move) Claude Code's per-project folder to the new key | The new key's folder exists and holds the memory index; the old key's folder is still there. |
| Step 13 can start | The three role windows claimed their seats from the new folder at 04:12 to 04:14, each at generation 1, and each guard refused a `.claude/` write naming the governing path (the three state files and `board/state/cto.md` at 86af115). |

The remote is unchanged since step 10: `origin` answers at the repository's new address.

## Where it differs from the plan

- **No first-hand record.** The stage 2 window closed first; this file replaces its log with the evidence above.
- **The old folder is not quite gone.** It holds one file, a Git desktop client's per-repository settings file,
  written at 04:09:01, the second the folder moved. The client was still pointed at the old path and wrote its
  settings there. It holds no project content. It may be written again until the client is pointed at the new folder.
  It is left in place for the `/atrio` audit window (milestone M1) to remove.

## Not checked

- The installer's second dry run ("no change"): it runs a tool, and the CTO does not run tests. The TL or the audit
  window can repeat it.
- The profile's hash against its value before stage 2: the before value was shown only in the closed window.
- What the stage 2 window pasted to the CEO, and any check it may have run beyond the plan.
