---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-paths
head: 7f8fd2e583517695ff3569a11de2e667ed0e336c
class: high-assurance
stage: 2
verdict: FAIL
must_fix: [1]
ceo_only: [1]
---
# Review of lane A1 at 7f8fd2e5: FAIL (one security Must-fix)

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier). Suite at the head, exported
outside the repository: `77 passed`.

**What this change does:** adds `tools/trio_paths.py` and its tests: it parses and checks `.claude/trio.json`
(failing closed with `ConfigError`), turns a tool call's path into a repo-relative path or "outside", and classes it
governing, CEO-gated, code or docs, most protective first, with `.worktrees/<slug>/` stripped.

**Stage 1: PASS.** The one shared module the consult asks for, in `tools/`, class right, standard library only.

**Stage 2.** Correct for every tracked file at the head; links, junctions, `..`, case, trailing dots and spaces,
`::$DATA` and `\\.\` all resolve right (each tested by the reviewer).

## Must fix
1. **Security: a forbidden write passes.** `to_repo_relative` (`tools/trio_paths.py:66-75`) reports as outside the
   repository the forms `\\?\R\...`, `//?/R/...`, `\\localhost\D$\...`, `\\?\UNC\...` and the Git Bash form
   `/d/...`, although writes through each land inside it (the reviewer wrote through the first three with `open`, and
   the Write tool converted the Git Bash form). A worker could then write `.claude/**`, a reviewer inside the
   repository (I3, I4, I6). Fix: normalise `\\?\X:\` and `//?/X:/` and `/x/...` to `X:\...` before `realpath`; raise
   on anything still UNC or device form after it; a negative test per form.

## Should fix
1. `parse_config` accepts patterns that never match (`.claude\**`, `/.claude/**`, `docs/`, `/`), so one typo empties
   the governing class silently. Reject `\`, a leading or trailing `/`, and `.` or `..` segments.
2. A relative path is joined to the root, not the session's cwd (a worker's worktree); `~` is taken literally. Raise
   on a non-absolute path or one starting with `~`.
3. The contract does not warn the merge tool that `git diff --name-only` hides the source side of a rename and quotes
   non-ASCII names. State that callers list both sides (`--no-renames -z`).

## Nice to have
- Read the config with `utf-8-sig`, so a saved BOM does not refuse every role write.
- Raise on a path that is not a string (`None` is classed as a file named "None").
- For lane D's config: `.git/**` is in no list, so it counts as code; consider it governing.

**Not checked:** the form of `file_path` the PreToolUse hook really receives (lane A2's live test); Linux and macOS;
8.3 short names.
