# CEO-Trio: working in this repository

This repository holds the CEO trio standard (`skills/trio/STANDARD.md`) and the harness that runs it. Its own trio
develops it under the same standard. Read the standard's §0 to §2 before acting.

- **Machine facts are private:** read `~/.claude/ceo-trio/LOCAL.md` at session start. It holds the interpreter to
  use, the model ids and the launch lines. Its machine rules go into every sub-agent brief.
- **The main checkout is live.** `install.ps1` links `skills/` into `~/.claude/skills`, so the main checkout's files
  run in every project on this machine. Keep it on `main`. Build in worktrees (`.worktrees/<slug>`, branch
  `issue/<slug>`), and land work through review and the merge road in `.claude/trio.json`.
- **The repository is public.** No personal data, no machine paths, no secrets, no other project's internals in any
  tracked file or commit. Third-party ideas come with their notices (`NOTICE`).
- **Commits are written for an outside reader:** what changed and why.
- **Tests:** `<PY> -m pytest skills -q -p no:cacheprovider`, with `<PY>` from LOCAL.md.
