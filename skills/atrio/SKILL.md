---
name: atrio
description: >
  The CEO's own command for the trio. Type it yourself in a window of the project; it is set so the model does not
  start it (`disable-model-invocation`). It sets up a CTO, an Architect and a Team lead with their hand-over skills
  (or audits an existing trio against the ATRIO standard), reports which guards the project holds (it installs none yet), and
  ends with a report of what is installed and verified, installed but unverified, unavailable, or policy only. Close
  the window when it is done.
disable-model-invocation: true
---

# /atrio

Read `STANDARD.md` beside this file in full first. It is the bar; this file only says how to apply it. Then read the
installation profile, `~/.claude/atrio/LOCAL.md`: the machine's rules (for example which Python interpreter to use,
called `<PY>` below), the model ids and the launch lines. Carry the machine rules into every sub-agent brief.

## 0. Where you are, and what your authority is
- **The project root** is the top of the git repository that holds the current directory. `<p>` is its folder name
  in lower case, with hyphens for spaces.
- **Work from the main checkout,** and read facts from the remote integration branch. A local checkout may be behind.
- **The grant is policy.** The CEO grants governing authority by opening a window in the project and typing `/atrio`
  there, for what the CEO asks in that window (STANDARD §2 I6, §9). Nothing checks who typed it. It is not
  authentication and not a security boundary.
- **The mechanism is narrower.** Where the guards are installed and their live tests pass, they refuse a governing write by a role window
  and by every sub-agent: enforced for the file tools, a drift guard for plain shell forms (STANDARD §2). They do not
  judge a main window with no role, so they cannot tell this window from any other.
- **The authority ends when the window closes.** The last step tells the CEO to close it. A role command typed here
  ends it in mechanism, but `/clear` or `/resume` undoes that.
- **The window writes its own record before it closes.** What the CEO said here and what this window did are gone
  when it closes, and no role saw them. Section 5 says what the record holds and where it goes.
- **Sub-agents read and draft; this window writes every governing file,** in both modes. A sub-agent's governing write is
  refused where the guards are present.

## 1. Inventory, read-only
List, with paths:
- **role skills:**
  - the standard names (`.claude/skills/<p>-{cto,architect,tl}` and their `-oldtonew`);
  - any other skill whose description makes it a CTO, orchestrator, architect or team lead (read the frontmatter of
    every `.claude/skills/*/SKILL.md`).
- **sub-agent definitions** in `.claude/agents/`, with their `model:` and `tools:` lines.
- **guards and gauge:** `.claude/atrio.json`, `.claude/roleopt.json`, and the hooks in both `.claude/settings.json` and
  `.claude/settings.local.json`, each listed as found.
- **seats and state** (`.claude/atrio/seats/`, `<board>/state/`, or the project's older board files), and
  whether `.claude/` is ignored by git.
- **the guard's files:** whether `tools/atrio_guard.py`, `tools/atrio_paths.py` and `tools/merge.py` are in
  the project, and whether `.claude/settings.json` holds the sub-agent hook. Section 4 decides from these.

**No role skill at all:** mode B. **Otherwise:** mode A.

## 2. Mode A: audit an existing trio
1. **Check** the project against every section of STANDARD.md, with one Opus sub-agent per role for a large project.
   Each gets the standard, the role's files, and the instruction to return findings as text, never edits.
2. **Write** the deviations to `.claude/atrio_audit_<YYYY-MM-DD>.md`, in this window.
   - Number them, in plain English.
   - Each has: what deviates (file:line), what the standard says, the fix, its size (S, M or L), and the risk if
     skipped.
   - Group them: names and seats; authority and guards; roles and flow; models; hand-over; review and integration;
     hygiene and size.
3. **Plan renames** (a legacy name to `/<p>-<role>`) as a reference sweep: CLAUDE.md, the board, docs, scripts and
   gauge configs, the project's memory folder, hand-overs. The sweep is part of the fix.
   A rename whose old name appears in any existing hook (in a settings file, or a skill's or an agent's frontmatter)
   is listed for the CEO and never applied: the hook keeps the old name, and a hook is never rewritten (section 4).
4. **Adopting an existing project,** the audit follows these points:
   1. keep the project's ids and id schemes, never renumber; map or alias them onto the board contract;
   2. a long-lived lane is a standing brief with its own lane file; a per-lane backlog is that lane's findings
      file, not a second backlog;
   3. audit first; change each governing file only on the CEO's word, item by item;
   4. never migrate while a release is in progress: ask, and wait;
   5. the kit and the tools stay outside what the project ships;
   6. Windows first;
   7. report an over-cap governing file with options for the CEO, never fail it outright;
   8. the line of authority beyond the standard's floor (who says merge, push, deploy) comes from the project
      profile.
5. **List the `@` imports** in the instruction files (`CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, nested ones),
   with the CEO's options, where the merge tool is used. The merge tool refuses a merge while an instruction file
   holds one.
6. **Show the CEO one page:** the counts per group, the five most important items, the imports, and the path to the
   full list. Wait for the go; the CEO may exclude items by number.
7. **On go, this window applies, in this order:**
   1. renames and their sweep, except those step 3 holds back;
   2. sub-agent `model:` and `tools:` lines;
   3. `.claude/atrio.json`;
   4. each role skill rewritten small (§3 step 2), keeping every hook line it already holds, unchanged, and adding none;
   5. the `-oldtonew` skills;
   6. the state files and the seat files' ignore rule;
   7. nothing else: section 4 says what is written and what is reported about hooks.

   Repo-tracked files go through the project's own branch and PR road. Before editing ignored `.claude/` files in
   place, copy them to `.claude/atrio_backup_<date>/`.
8. **A fresh Opus reviewer,** never the writer, reads the result against STANDARD.md file by file and returns
   findings. Fold them, then report (section 5).

## 3. Mode B: set up a new trio
1. **Study the project** with one Sonnet sub-agent, read-only. It maps the project before judging it:
   - the README and the docs;
   - the build, deploy and release config;
   - the dependencies, the entry points, the tests and how to run them, CI;
   - the conventions in practice and the expected load;
   - any board or issue folder;
   - the hard rules: secrets, production, licences.

   It returns its findings, at most about 120 lines, saying what it did not read. This window writes them to
   `.claude/atrio/PROFILE.md`.
2. **Draft the files of STANDARD §12** with one Opus sub-agent, from STANDARD.md, LOCAL.md and PROFILE.md. It
   returns the text; this window writes the files.
   - **Each role skill stays under about 80 lines**, in this order:
     1. frontmatter: name, a description with its triggers;
     2. one line on who the role serves, then "Your rules: STANDARD §0, §2, §3 <role>, and §n…": the sections it
        must read at boot, never copied;
     3. the launch line from LOCAL.md;
     4. the boot (STANDARD §8): test the guard, read the state section, reconcile, check in. Where no guard is
        recorded, it skips the test and says so in the check-in (STANDARD §8);
     5. the project profile the role needs: commands, paths, the merge tool, the project's hard rules.
   - **The worker and reviewer definitions** name `model:` and point to STANDARD §5.
   - **`.claude/atrio.json`** holds the write allowlists per role, the read-only agent types, the code, docs and
     governing paths, and the merge tool.
   - **`<board>/state/<role>.md`** is one empty state file per role, and `.claude/atrio/seats/` is in
     `.gitignore`.
   - **No guard hook** in any role skill, and neither `.claude/settings.json` nor `.claude/settings.local.json` is
     written here: an existing one stays as it is (section 4).

   Fit every command, path and convention to PROFILE.md, never to another project.
3. **A fresh Opus reviewer** reads the files against STANDARD.md and PROFILE.md and returns findings. Fold them.
4. **Show the CEO** the list of files and the three launch commands.

## 4. Hooks, and what the report says about them
- **Existing hooks stay.** `/atrio` never removes, rewrites or weakens a hook a project already has, in a settings
  file or a role skill, and never overwrites an existing settings file. It reports each hook as discovery found it.
- **No guard hook is written** (none that runs `tools/atrio_guard.py`). No check runs and no probe starts. Role guard
  hooks live in role skills, the sub-agent hook in `.claude/settings.json`.
- **One test, by files, decides:** the guards are "present" where `tools/atrio_guard.py`, `tools/atrio_paths.py` and
  `tools/merge.py` exist and `.claude/settings.json` holds the sub-agent hook. Otherwise they are "unavailable".
  - **Unavailable:** the report lists the guards, seat fencing and the merge tool as "unavailable", in those words.
    They cannot be carried into a project yet. Say so plainly.
  - **Present:** the report says "present, no check run", and points to `docs/adopting.md` for what each rule rests on.
- **The gauge's hooks** are the four that `/compaction-roleopt` writes to `.claude/settings.local.json`. They are not
  guard hooks and they stay. The report lists them as "installed, unverified".
- **A refused write:** if a write of this session is refused, quote the reason on its own line. Count it as a live
  observation only if it begins `atrio guard:`. Any other reason changes no mechanism's state.

## 5. The report, then /compaction-roleopt
Run `/compaction-roleopt` for the project's three roles first, so its result is in the report. Then tell the CEO, in
these four parts:
- **Installed and verified:** a mechanism appears here only beside a live observation you name, for example a
  refusal that begins `atrio guard:`.
- **Installed, unverified:** the gauge's hooks, and what else is present in the files that no live observation has
  shown. Each line names
  the event that will verify it: a role's first boot (its boot write is refused), a role's first prompt (the gauge: it writes the role's seat
  file), the first merge through the merge
  tool, the first review that tries a reviewer's write, a seat changing hands.
- **Unavailable:** the guards, the merge tool and seat fencing where section 4's test fails; branch protection where
  there is no host for it.
- **Policy only:** spend (I7), the permission-mode rule, and every rule a main window keeps by itself.

**The record, before the window closes.** Write `.claude/atrio_record_<YYYY-MM-DD>.md` (a later window of the same
day adds `-2`), in this window, and commit it where `.claude/` is tracked. It holds:
- what the CEO asked for, in the CEO's words;
- each file this window wrote or changed, with its commit, and each change outside the repository (machine settings,
  the installation profile) with where its backup is;
- the report's four parts;
- what was left undone, and why;
- what each role must do next, for example type its role command again.

Mode A's audit file lists deviations; the record says what the window did. Where a CTO window is listed, send it one
line that names the record's path (STANDARD §7): the file is the record, and the CEO relays nothing.

Then name the launch commands and the one decision left, if any. A command rule is a drift guard, never "enforced".
**End by telling the CEO to close this window:** its authority ends there.
