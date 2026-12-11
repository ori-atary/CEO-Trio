---
name: compaction-roleopt
description: >
  Compaction role optimisation: sets up, or verifies, the in-place hand-over cycle for a project's role windows (CTO,
  Architect, Team lead). At 60 % of context the role runs its old-to-new in place, Claude Code compacts it near 65 %
  into a pointer-only summary, and the window boots again as the same role from its state file, with no window
  closed. Use when the CEO runs /compaction-roleopt, when /trio finishes, or when asked to make a project's roles
  "hand over by themselves", "cycle in place" or "survive the night".
---

# /compaction-roleopt

The rules are in `../trio/STANDARD.md` §8; read it first. This skill installs them. Read
`~/.claude/ceo-trio/LOCAL.md` for the machine's interpreter (`<PY>` below) and launch lines. Work from the project's
main checkout; `<p>` is its folder name in lower case.

## 1. Find the roles
- List `.claude/skills/<p>-cto`, `<p>-architect`, `<p>-tl` and their `-oldtonew` folders.
- A role without its skill is not set up: run `/trio` first.

## 2. The gauge: one per project, never two
- **The project already has its own context gauge** with in-place support (an `in_place_roles` style config):
  - put each role in it with a hand-off line of 60;
  - check that its PreCompact hook is installed;
  - make the change through the project's own PR road.
- **Otherwise, install the shared gauge** (`roleopt_gauge.py` beside this file):
  1. Write `.claude/roleopt.json`:
     ```json
     {"usable_tokens": 967000, "compacts_at": 65,
      "roles": {"<p>-cto": {"hand_off_at": 60}, "<p>-architect": {"hand_off_at": 60}, "<p>-tl": {"hand_off_at": 60}}}
     ```
  2. Add four hook entries to the project's `.claude/settings.local.json`. It is machine-local, so it may hold the
     machine's paths.
     - **The events:**
       - `UserPromptSubmit`, mode `prompt`;
       - `PostToolUse`, matcher `*`, mode `post-tool`. It must be synchronous, never `"async"`, or a line read
         before a compaction lands after it.
       - `PreCompact`, mode `pre-compact`;
       - `SessionStart`, matcher `compact`, mode `session-start`.
     - **Each entry** has `"shell": "bash"`, `"timeout": 15`, and this command:
       ```
       p="<PY>"; [ -x "$p" ] || { echo "roleopt: interpreter $p not found" >&2; exit 1; }; "$p" -I "<absolute path of roleopt_gauge.py>" <mode> || exit 1
       ```
       A failure leaves as exit 1, never 2 (an exit 2 from `UserPromptSubmit` rejects the prompt), so the harness shows
       its own hook-failed notice and the work goes on. The gauge itself says a caught fault in the window
       (`docs/gauge-failures.md`).
     - Merge them into the hooks already there; never replace any.
  3. Confirm with `git check-ignore` that `settings.local.json` is ignored by git. If it is not, tell the CEO before
     writing.

## 3. The skills
Each role skill gets:
- **a launch line:** the role's line from LOCAL.md (`--model` and `--autocompact`), then `/<p>-<role>`;
- **an in-place re-boot in its boot:**
  - the gauge says this window was compacted, so run the boot again;
  - this window and its running sub-agents are its own;
  - the state file and reality win over the summary;
  - check in with one line to each other role.

Each `-oldtonew` skill gets:
- the in-place steps of STANDARD §8, ending with the `handed-off` command its gauge line gives;
- the new-window steps, with `--retire`, for when the CEO or the CTO asks.

Change only these parts. Keep everything else in the skill as it is.

## 4. Verify, then report
1. Run the gauge's tests: `"<PY>" -m pytest <this folder>/test_roleopt_gauge.py -q -p no:cacheprovider`. For a
   project's own gauge, run its own suite instead.
2. Feed each hook one sample JSON on stdin and check its effect:
   - `prompt` with `"prompt": "/<p>-tl"` records the role in the gauge's state;
   - `pre-compact` without a hand-over prints nothing;
   - `"<PY>" -I "<gauge>" status` from a role window's shell prints one line and exits 0 when healthy.
3. Tell the CEO, in plain words, the three launch commands, the 60 % line, and that the cycle runs by itself.

The cycle's facts, measured on 2026-12-10 with Claude Code 2.1.340:
- PreCompact's plain stdout becomes the summary's instructions;
- SessionStart(compact) fires after an automatic compaction, and the session continues on its own;
- compaction fires 15k to 20k tokens below `--autocompact`.

Measure again before relying on them with a later Claude Code version.
