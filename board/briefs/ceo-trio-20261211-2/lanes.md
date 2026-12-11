# Lanes of brief ceo-trio-20261211-2 (TL plan)

Written by the TL. The brief is the record of scope; this file records the TL's challenge, classes and questions.
Brief `ceo-trio-20261211-1` keeps priority: G and I start beside A2 and C (the machine's load is about 4 sub-agents
at once, `.claude/trio/PROFILE.md`, "Expected load").

## Order
1. **G** (gauge) and **I** (installer and installation profile), after the Architect's consult `ceo-trio-20261211-2/2`:
   they share the profile format and the definition of context capacity.
2. **T** (`/trio`) after brief 1's guards and merge tool merge.
3. **P** (persistence end to end) after G.
4. **R** (README and docs) after G, I and T, so every command it shows has been run; the CEO's README revision
   `bf8661f` is its base.
5. **V** (clean adoption validation) last.

## Classes
- **G: standard.** Monitoring, not authority; but it changes the gauge every project on the machine runs, so its
  review includes the differential test lane B's reviewer used (old modes unchanged).
- **I: high-assurance.** It writes into the user's Claude Code folder, where a silent overwrite loses their settings
  (data loss); it must be safe to re-run and report every change.
- T, P, R, V: classed when they start.

## Questions to the Architect (consult `ceo-trio-20261211-2/2`)
1. **The machine-readable installation profile.** The gauge (capacity, thresholds), `/trio` (launch lines, model
   ids, interpreter) and the installer (which writes it) all need it, and today's `LOCAL.md` is prose. Proposal: one
   JSON file beside it in the private profile folder, with a public example under `docs/`; `LOCAL.md` stays the
   human-readable notes. Its home, its fields and who may write it?
2. **Context capacity and utilisation.** Today `usable_tokens: 967000` sits in each project's `roleopt.json`, and
   the launch line's `--autocompact` sets where compaction fires. Proposal: capacity comes from the profile per launch
   (model and `--autocompact` value), the 55/60/65 % lines stay, and the gauge states its definition of utilisation
   (used tokens from the transcript over the same denominator the harness uses). Which denominator, and what a
   project's `roleopt.json` keeps?
3. **Discoverable gauge failures without a logging framework.** The hook command is `2>/dev/null || true`. Proposal:
   monitoring fails open but visibly (one line of context in the window, plus a health line a boot can read);
   authority guards fail closed (brief 1). Which channel, and where does the "health line" live?
4. **The installer's shape.** Proposal: `install.ps1` (Windows) and a small `install.sh` (Linux in WSL) that check
   prerequisites, link or copy the two entry-point skills, create the profile from the public example if absent,
   never touch existing settings or hooks (per-project hooks stay `/compaction-roleopt`'s job), refuse a conflicting
   install, and print what changed; `--uninstall` reverses only what they made. Link or copy, and is a manifest of
   what was installed needed for a safe removal?
