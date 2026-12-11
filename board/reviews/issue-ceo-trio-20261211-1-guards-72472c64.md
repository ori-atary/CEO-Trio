---
brief: ceo-trio-20261211-1
branch: issue/ceo-trio-20261211-1-guards
head: 72472c646642b6de975f26e9bc155d3080ad862d
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane A2 at 72472c64 (round 2): PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer agent, strong tier), under the CEO's guard bar.

**What this change does:** an `agent_type` the config does not name gets the strictest rules (`UNNAMED_AGENT`: no
governing or CEO-gated write, no record folders, no merge, no push to the integration branch); the `subagent` entry
lets a main-window call through before the root check; the reviewer is also refused checkout, reset, switch,
restore, stash and clean; shell keywords no longer hide a command; the CEO-gated refusal names the CEO's go; no
bytecode; `docs/trio-guard.md` labels commands "drift guard" and lists seven live runs with costs ($0.6154).

**Stage 1: PASS.**

**Evidence:** suite on an export `498 passed, 1 skipped`; 674 crafted hook inputs run as the hook runs them (six
unnamed types, four file tools, path forms, Bash and PowerShell; three through the exact hook line under Git Bash):
629 as required, the other 45 all under Should fix 1 and 2. No bytecode written.

**Round 1:** Must 1 and 2 resolved; Should 1 to 3 resolved; nice-to-haves done or recorded.

## Must fix
None.

## Should fix (filed for lane A3, before lane D's patch is applied)
1. Any command naming `merge.py` is refused as a merge (`trio_guard.py:60`, `:241`): `cat tools/merge.py`,
   `git diff -- tools/merge.py`, `git add tools/merge.py` are refused for read-only types and workers. Refuses too
   much. Flag `merge.py` only where it runs.
2. A push with an implicit target (`git push`, `git push origin HEAD`) from a checkout on `main` is not caught
   (`:211-222`); `docs/trio-guard.md:42-45` does not name the gap. Read the current branch from the hook's `cwd`, or
   at least name the limit.

## Nice to have
- Under `claude --agent` (backlog item 6) a role window might carry `agent_type` and be treated as unnamed; untested.
- `docs/path-classes.md` lacks a final newline.

## Named limits
Escaped quotes, backticks, aliases, variables, encoded commands (in the docs).

**Not checked:** no live run this round (the new rules are unit-tested and driven by hook inputs); Linux and macOS;
`claude --agent`.
