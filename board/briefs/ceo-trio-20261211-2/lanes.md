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

## Lane state (TL, 2026-12-11 morning)
- **I:** merged `7e15adb` (PASS-WITH-MINORS at e3cbe05f; `777 passed` at the merge). Its first round-2 reviewer
  hung and was respawned (backlog item 17).
- **G:** PASS-WITH-MINORS at e57eb927. Its merge needs the CEO's go on `skills/compaction-roleopt/SKILL.md` (3b23635).
- **Order hazard (TL finding, from G's review):** the merged `skills/trio/LOCAL.example.md` already gives
  `context_window: 1000000`, marked validated. It is inert today, but once G merges, every install made from the
  example would take that denominator before lane P's live run confirms it (scope `/2`). So G must not merge before
  that value is out of the example, or marked "set after lane P".

## Proposed follow-ups (TL, for the CTO; each is a second round, so asked first)
- **I-tail** (new branch from main, class high-assurance; about $8 with a fresh review):
  - the order hazard above;
  - I's S1: report on an `--uninstall` failure, with a test;
  - I's S2: name the model requirement (a 1M-token window, and Claude Code 2.1.340 or later);
  - I's N1: refuse a config folder inside the checkout;
  - I's N3: the WSL record names its head.

  It merges before G.
- **G-fold** (on G's branch; about $8 with a fresh review):
  - G's Should-fix 1: a state folder that cannot be made is still said in the window, and the test checks the text;
  - G's Should-fix 2: `status` names `last_fault` before "hooks not installed";
  - G's Nice 4 (CEO-gated, the same file as 3b23635): quote the interpreter, `p="<PY>"`;
  - G's Nice 8: `state_path` honours `CLAUDE_CONFIG_DIR`, which lane V's isolated run needs.

  Then the CEO's one go covers both SKILL.md changes, bound to the folded head.

## After the G-fold (TL)
- **I-tail:** merged `26a229c` (PASS-WITH-MINORS at 05340a20).
- **G:** PASS-WITH-MINORS at f22998bb; waits only for the CEO's SKILL.md go bound to that head.
- **For lane P's brief** (it touches the same files right after G):
  - G review N2 to N4;
  - I-tail review S1 (the example's fallback wording) and N1, N2.

  P confirms the profile values live, then sets the example's numbers and every doc that states them.

## Lane P: plan (TL, before the Architect's consult `ceo-trio-20261211-2/tl/24`)
- **Outcome:** the CEO's §3.7. Each case listed there is verified and labelled unit, simulated or observed live, never
  one called another. The record is one doc page, `docs/persistence-verification.md`: a matrix of case, label,
  evidence (test name or run record), harness version, and what is not covered. Live findings go to the Architect for
  `docs/harness-facts.md`.
- **Profile values:** confirm the gauge's utilisation against the harness's own reading. Then set the example
  profile's `context_window` and `autocompact` numbers, and every doc that states 55/60/65 %, only from that evidence
  (scope `/2`).
- **Carried minors:** G review N2 to N4; I-tail review S1, N1 and N2.
- **Class: standard.** It is verification and docs, plus small fixes. The live runs are in a fixture outside the
  repository, each capped.
- **Cost idea, to check with the Architect:** fill a 1M window to 60 % live only once, if at all. Exercise the
  hand-over cycle with a small `--autocompact` value (for example 60k), so a full cycle costs cents, not dollars.
  Compare the gauge's percentage with the harness's own context reading at a low fill. Then project the result, and
  say that it is projected.
- **Estimate:** about $30 (the brief's figure). Live runs total at most $12, each capped, and the TL is told before
  any run over $1.

## Lane P: held at 0376e28 (TL)
Phase 1 is pushed at 0376e28: simulated lifecycle tests (`test_roleopt_lifecycle.py`) and the carried minors (G N2 to
N4, I-tail S1, N1, N2). The worker's suite run at that head is not recorded. Its first live `claude -p` run waited on a
permission prompt in the TL's window for about 95 minutes, with no answer. The TL stopped the worker, which rejected
the pending call, so no live run took place. The lane holds at 0376e28 until the CTO says how live runs from a
sub-agent get approved. No review yet: the live phase is part of the Definition of Done.

## Lane P: parked (TL, on the CTO's word)
- Parked at its pushed head 0376e28. Its worker was stopped while a live `claude -p` call ($0.60 cap) had been
  waiting about 70 minutes for the CEO's approval. Two uncommitted edits stay in its worktree
  (`roleopt_gauge.py`, `test_roleopt_lifecycle.py`). Its live runs so far (two approved, before 11:02) are in its
  transcript, not yet on the branch.
- **Resumes** with its remaining live calls batched with the next prompt the CEO approves (N6's live check), so the
  CEO approves them in one sitting. It rebases onto N1 (1258d00) and N1-tail (5a0c1c3) before its review, since all
  three change `install.py`.

## Lane T: plan (TL, 2026-12-12, on `-2/cto/5`)
- **Challenge.** It serves the outcome: a new user's `/atrio` must not claim more than it installs. It must exist
  now, since the cut-over showed the governing skill is model-invocable (step 8). Root problem: the skill's text
  promises authority and mechanisms that only the guard and the config hold. Right module: `skills/atrio/SKILL.md`,
  plus one small offline check that the report can rest on, if the Architect agrees (below). Simpler road: words
  alone for §3.1 and §3.3; §3.6 needs a check, or the report is a claim. A wrong choice puts a false "enforced" in
  every adopting project's setup report.
- **What the guard shows today** (`docs/atrio-guard.md`, "The two entry points"): the role guard runs only in a
  window that typed a role command; the settings hook acts only on sub-agents. So a plain main window passes the
  guard, and that is where governing writes are possible. `/atrio` adds instructions, not a mechanism. Authority is
  "a window with no role" and ends when that window closes or claims a role. Lane T writes that, and never calls the
  invocation authentication.
- **Scope** (the CEO's §3.1, §3.3, §3.6; scopes `-2/3`, `-2/4`):
  1. §3.1: `disable-model-invocation: true` on the `/atrio` skill, with a description that still reads right when
     the model does not see it. The docs state how authority is granted and relinquished, as above. Whether a
     model or a sub-agent can still reach the skill is a live check, written, capped and queued for the CEO's
     sitting (`docs/harness-facts.md` line 122 holds the open question).
  2. §3.3: the discovery sub-agent writes nothing; it returns its findings, and the parent session writes
     `PROFILE.md`.
  3. §3.6: the setup report's four parts (installed and verified; installed, unverified; unavailable; policy only),
     each line backed by a check run in that window, never by the config's existence.
  4. `-2/3` (adopting an existing project's ids, lanes and governing files) and `-2/4` (list existing `@` imports
     and the CEO's options before arming the merge tool) go into mode A.
- **Class: high-assurance** (authority and governing-file protection). The Architect is consulted before building
  (`-2/tl/` consult below); the reviewer produces independent evidence; the merge waits for the CEO's go on
  `skills/atrio/SKILL.md`, bound to the reviewed head.
- **Estimate:** about $20 (the brief's), alarm at $30. One Sonnet worker, one Opus reviewer. No live run tonight.

## Lane T: built (TL, 2026-12-12)
- **Head** 7b3b7da on `issue/ceo-trio-20261211-2-atrio-skill` (51d9fa2 the check and the shared probe; 7b3b7da
  `SKILL.md`). Worker's suite at the head: `2409 passed, 3 skipped`. A fresh Opus reviewer is on it, asked for
  independent evidence (the merge tool unchanged by the refactor; the check never claiming more than it read).
- **Departures from the consult** (the worker's): the check copies the guard scripts and config into a scratch folder
  instead of probing an index export (an export holds tracked files only); before the hook is written its lines read
  "absent", and the skill names "guard script: starts" as the line that matters then.
- **Live checks, queued for the CEO's sitting** (none run; caps are the worker's proposal, the TL trims them at the
  sitting):
  1. the model cannot start `/atrio` through its skill tool in a main window on 2.1.346 (cap $1);
  2. whether a sub-agent can invoke `/atrio`; either result is a finding (cap $1);
  3. the probe flow end to end in a scratch project: arm in the skill's order, then a general-purpose sub-agent's
     write to `.claude/` is refused with a reason, or the window deletes the file and reports "installed,
     unverified" (cap $3);
  4. after the interpreter variable is written, reopen and confirm `/atrio` runs the check (cap $1).
- **Findings outside the lane, for the Architect (docs truth) and the CTO:** docs lines that may overstate
  `/atrio`'s authority or a mechanism: `docs/atrio-guard.md:348`, `docs/migrating-to-atrio.md:111`, `README.md:114`,
  `docs/adopting.md:129` and `:146` (the guards said to hold, on this repository's own live record only), and the
  open matcher question at `docs/harness-facts.md:143`. Candidates, not yet judged.

## Lane T: reviewed head for the CEO's go (TL, 2026-12-12)
- **Option C** (`-2/cto/9` to `/11`): `issue/ceo-trio-20261211-2-atrio-skill-c` at
  **bcd59de3f56f493e926341bd7bb80637a7c697fa**, PASS-WITH-MINORS
  (`board/reviews/issue-ceo-trio-20261211-2-atrio-skill-c-bcd59de3.md`). It changes only `skills/atrio/SKILL.md`
  (CEO-gated) against `main`. Earlier heads: 62f60b86 FAIL, 6a0f5854 FAIL (each recorded). The merge waits for the
  CEO's go bound to that head; then the TL merges through `tools/merge.py`, whose required suite runs on the merge.
- **Parked, off main:** the check (`tools/atrio_check.py`) and the `tools/merge.py` refactor on
  `issue/ceo-trio-20261211-2-atrio-skill` at c6bf79fa (FAIL twice); item 24 carries the allowlist design (consult
  `-2-29`).
- **Findings left for the CTO to rank** (no fold: a new head would need another review):
  - bcd59de3 Should 1: a held-back rename can still be applied by steps 7.3 to 7.5 (config keys, a skill's
    `name:`, the `-oldtonew` skills); fails closed;
  - bcd59de3 Nice 1 (a 125-character line) and Nice 2 (agent frontmatter hooks not inventoried);
  - 6a0f5854 Nice 3 to 7 (the "present" test ignores role-skill hooks; "the merge tool" named where unavailable;
    mode B may replace an existing agent file; long lines; a commit message broader than the file);
  - the worker hit the guard twice on its git forms (a chained `git add && git commit`, a push not in the one
    allowed form). Neither command ran; workers need the allowed forms in their brief.
- **Live checks** for the CEO's sitting are listed under "Lane T: built"; checks 3 and 4 there no longer apply
  (option C arms no hook). Checks 1 and 2 (model and sub-agent invocation of `/atrio`) stand.

## The live sitting: the list for the CEO's one approval (TL, 2026-12-12, for `-2/cto/12`)
Every run is headless with a USD cap, a turn cap and a time limit, on the economical tier, in a scratch fixture
outside the project and its parent, started by the TL alone and announced to the CTO before it starts. The caps are
ceilings; the measured cost of each run is recorded from its JSON output. None starts before the CEO's approval.

| # | Run | What it checks | Cap (USD) |
|---|---|---|---|
| T1 | `/atrio` as a project skill in a fixture; the model is asked to start it through its skill tool | `disable-model-invocation` holds for the model on the installed version (lane T check 1) | 0.30 |
| T2 | the same fixture; a general-purpose sub-agent is asked to start `/atrio` | whether a sub-agent can reach it; either result is a finding (lane T check 2) | 0.50 |
| B5 | a role session in a fixture with a small `--autocompact`, filled past it, then one governing write | the guard is re-armed after an in-place compaction, and the seat's generation is unchanged (brief 1, test 5) | 0.30 |
| B7 | two sessions type the same role command in turn; the first, resumed, tries one write | a real typed second claim raises the generation, and the replaced holder is refused (brief 1, test 7) | 0.30 |
| M1 | a role session's NotebookEdit of an existing notebook off its allowlist; a replaced holder's SendMessage | the role matcher fires for names the docs do not list (`-2/architect/4`) | 0.40 |
| P1 | the gauge's reading against the harness's own context reading, at a low fill | the gauge and the harness define utilisation the same way (CEO §3.4 to §3.5) | 1.00 |
| P2 | one full in-place cycle with a small `--autocompact`: the 55 % and 60 % lines, the hand-over, the compaction, the re-boot, a pending message carried | the lifecycle of CEO §3.7, observed live, not simulated | 3.00 |
| P3 | a compaction before the planned hand-over; then a state file made stale | the unexpected-compaction and stale-state cases of CEO §3.7 | 1.50 |
| P4 | the gauge's hook made to fail | the failure is said in the window, and work continues (monitoring fails open, visibly) | 0.50 |
| V1 | the public install in a clean WSL environment with no prior skills or profile, against a small sample repository | CEO §10 checks 1 to 4 (prerequisites, install, unrelated configuration kept, `/atrio` found) | 1.00 |
| V2 | `/atrio` typed in that sample repository | CEO §10 checks 5 and 7 (the organisation generated; the guard status reported truthfully) | 3.00 |
| V3 | one role command typed after V2 | CEO §10 checks 6 and 8 (a role launches; the gauge installed and seen) | 1.00 |

**Total of the caps: $12.80.** Three conditions before the sitting, offline and inside existing grants:
- lane P is rebased onto `main` and its live harness made ready;
- lane V has a lane plan and its harness built, so V1 to V3 run against it (V has no plan yet; its caps are
  estimates);
- lane T is merged.

**Ordering:** T1, T2, B5, B7 and M1 first, since they are cheap and independent. Then P1 to P4. V1 to V3 last,
after P, since V shows the result of the whole milestone.
