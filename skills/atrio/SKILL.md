---
name: atrio
description: >
  Sets up or audits a project's ATRIO: a CTO, an Architect and a Team lead, each with an old-to-new hand-over, plus
  the worker and reviewer sub-agents and their guards, to the ATRIO standard (STANDARD.md beside this file). With no
  trio, it studies the project and writes /<p>-cto, /<p>-architect, /<p>-tl and their -oldtonew skills, fitted to the
  project. With an existing trio, it lists every deviation from the standard, waits for the CEO's go, then fixes them.
  It is also the one place where governing files change. Either way it ends with /compaction-roleopt. Use when the CEO
  runs /atrio, or asks to "set up the trio", "the roles", "the CTO/architect/team lead skills", to check that a
  project's roles follow the standard, or to change a governing rule.
---

# /atrio

Read `STANDARD.md` beside this file in full first. It is the bar; this file only says how to apply it. Then read the
installation profile, `~/.claude/atrio/LOCAL.md`: the machine's rules (for example which Python interpreter to use,
called `<PY>` below), the model ids and the launch lines. Carry the machine rules into every sub-agent brief.

## 0. Where you are
- **The project root** is the top of the git repository that holds the current directory. `<p>` is its folder name
  in lower case, with hyphens for spaces.
- **Work from the main checkout,** and read facts from the remote integration branch. A local checkout may be behind.
- **This window holds the CEO's authority over governing files** (STANDARD §2, I6). It edits them only for what the
  CEO asked in this window.

## 1. Inventory, read-only
List, with paths:
- **role skills:**
  - the standard names (`.claude/skills/<p>-{cto,architect,tl}` and their `-oldtonew`);
  - any other skill whose description makes it a CTO, orchestrator, architect or team lead (read the frontmatter of
    every `.claude/skills/*/SKILL.md`).
- **sub-agent definitions** in `.claude/agents/`, with their `model:` and `tools:` lines.
- **guards and gauge:** `.claude/atrio.json`, `.claude/roleopt.json`, and the hooks in `.claude/settings*.json`.
- **seats and state** (`.claude/atrio/seats/`, `<board>/state/`, or the project's older board files), and
  whether `.claude/` is ignored by git.

**No role skill at all:** mode B. **Otherwise:** mode A.

## 2. Mode A: audit an existing trio
1. **Check** the project against every section of STANDARD.md, with one Opus sub-agent per role for a large project.
   Each gets the standard, the role's files, and the instruction to report findings only, never edits.
2. **Write** the deviations to `.claude/atrio_audit_<YYYY-MM-DD>.md`.
   - Number them, in plain English.
   - Each has: what deviates (file:line), what the standard says, the fix, its size (S, M or L), and the risk if
     skipped.
   - Group them: names and seats; authority and guards; roles and flow; models; hand-over; review and integration;
     hygiene and size.
3. **Plan renames** (a legacy name to `/<p>-<role>`) as a reference sweep: CLAUDE.md, the board, docs, scripts and
   gauge configs, the project's memory folder, hand-overs. The sweep is part of the fix.
4. **Show the CEO one page:** the counts per group, the five most important items, and the path to the full list. Wait
   for the go; the CEO may exclude items by number.
5. **On go, apply in this order:**
   1. renames and their sweep;
   2. sub-agent `model:` and `tools:` lines;
   3. `.claude/atrio.json` and the guards;
   4. each role skill rewritten small (§3 step 2);
   5. the `-oldtonew` skills;
   6. the state files and the seat files' ignore rule.

   Repo-tracked files go through the project's own branch and PR road. Before editing ignored `.claude/` files in
   place, copy them to `.claude/atrio_backup_<date>/`.
6. **A fresh Opus reviewer,** never the writer, checks the result against STANDARD.md file by file. Fold its findings,
   then report: what changed, what was excluded, what is left.

## 3. Mode B: set up a new trio
1. **Study the project** with one Sonnet sub-agent, read-only. It maps the project before judging it:
   - the README and the docs;
   - the build, deploy and release config;
   - the dependencies, the entry points, the tests and how to run them, CI;
   - the conventions in practice and the expected load;
   - any board or issue folder;
   - the hard rules: secrets, production, licences.

   It writes `.claude/atrio/PROFILE.md`, at most about 120 lines, saying what it did not read.
2. **Write the files of STANDARD §12** with one Opus sub-agent, from STANDARD.md, LOCAL.md and PROFILE.md.
   - **Each role skill stays under about 80 lines**, in this order:
     1. frontmatter: name, a description with its triggers;
     2. one line on who the role serves, then "Your rules: STANDARD §0, §2, §3 <role>, and §n…": the sections it
        must read at boot, never copied;
     3. the launch line from LOCAL.md;
     4. the boot (STANDARD §8): arm and test the guard, read the state section, reconcile, check in;
     5. the project profile the role needs: commands, paths, the merge tool, the project's hard rules.
   - **The worker and reviewer definitions** name `model:` and point to STANDARD §5.
   - **`.claude/atrio.json`** holds the write allowlists per role, the read-only agent types, the code, docs and
     governing paths, and the merge tool.
   - **`<board>/state/<role>.md`** is one empty state file per role, and `.claude/atrio/seats/` is in
     `.gitignore`.

   Fit every command, path and convention to PROFILE.md, never to another project.
3. **A fresh Opus reviewer** checks the files against STANDARD.md and PROFILE.md. Fold its findings.
4. **Show the CEO** the list of files and the three launch commands.

## 4. Always: end with /compaction-roleopt
Run `/compaction-roleopt` for the project's three roles, then tell the CEO in at most 10 lines:
- what was found or built;
- the launch commands;
- which guards are live and tested, and which are not yet (STANDARD §2: a strength holds only once installed and
  tested);
- the one decision left, if any.
