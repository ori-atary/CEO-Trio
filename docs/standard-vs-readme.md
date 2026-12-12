# Where the standard and the README disagree

Backlog item 10, by the Architect, 2026-12-11. The README is the CEO's vision; the standard and the skills are the
rules (`board/decisions/2026-12-11-roadmap-and-vision.md`). Where they disagree, no role picks a side: each gap below
is the CEO's to decide. The recommendations are the Architect's advice and change nothing until the CEO rules.

**Compared:** `README.md` at commit `96ea1ee` (with "Getting started") against `skills/trio/STANDARD.md` v2.1 at
`861ccd6`, plus `skills/trio/SKILL.md` and `skills/compaction-roleopt/SKILL.md` for what "Getting started" describes.
Sections 1 to 8 below quote those versions.

**Compared a third time** when the standard became v2.2 (`6763a3f`), with the board contract as §13. The README is
silent on what §13 adds, so §13 opens no gap. Two lines of the README now name an old version: the badge at its
top and "Version 2.1 of the operating standard is the current baseline". Both are the CEO's text, and they go into
the README draft of brief `ceo-trio-20261211-2`.

**Compared again** after the CEO rewrote the README (`bf8661f`) and the standard gained one line (`bd057c9`). The
"Rulings" table holds the current state of each gap. The rewrite opened no new gap: its new sections on model
tiers, the worker's order of preference, governance, coordination and the context lifecycle agree with the standard.

**Compared a fifth time** on 2026-12-12, after the cut-over to ATRIO: the live README at `12ad74f` against the
standard v2.3 (the rename; no rule changed). The README's new text closes gaps 1 and 2, so no gap is open; the
"Rulings" table holds the detail. The file names quoted above are those of their day: `skills/trio/` is today's
`skills/atrio/`, and `/trio` is `/atrio`.

**The short answer.** The two agree on the purpose, the five principles, the roles, the two review stages, the
execution classes, the three layers and the hand-over cycle. "Getting started" matches what `/atrio` and
`/compaction-roleopt` do. Five gaps needed a decision. Three more are wording, where the standard is the stricter
text.

| # | Gap | Weight | The Architect's recommendation |
|---|---|---|---|
| 1 | Who owns product direction | a rule is at stake | the standard stands; one cell of the README's role table changes |
| 2 | What the CEO does at the end of the flow | a rule is at stake | the standard stands; the README's diagram names acceptance at milestones |
| 3 | A short summary against a full explanation | a rule is at stake | the standard gains one line: a consequential decision is not cut to fit the cap |
| 4 | What is measured | decide before the metrics tool is briefed | the standard's clock starts at the CEO's intent; the rest stays an interest |
| 5 | Who the CEO talks to | small | the standard stands; the README is a fair simplification |
| 6 | The path of review corrections | wording | the standard stands |
| 7 | What the Team lead may review | wording | the standard stands |
| 8 | The Team lead's first question | wording | nothing to change |

## Rulings

The CEO ruled on 2026-12-11 (`board/decisions/2026-12-11-vision-gaps-1-to-3.md`). A gap is closed here only once the
text that settles it is on `main`. State as of the README at `12ad74f` and the standard v2.3:

| # | Ruling | State |
|---|---|---|
| 1 | "Direction stays mine": the standard stands | **closed by the README.** The three places that gave the CTO direction no longer do: the opening list reads "Roadmap, priorities and delegation", the role table's cell begins "Roadmap, priorities, scope", and the organisation diagram reads "Roadmap and product". The CEO's row holds "intent, vision, strategy and governing authority". The diagram's "product" is the CTO's product acceptance; it is the one loose word left, and it gives the CTO no direction. |
| 2 | "I accept milestones": the standard stands | **closed by the README.** The flow diagram's last box reads "CEO: Strategic visibility", with "Acceptance at milestones" under it. |
| 3 | "Big decisions get room": the standard gains one line | **closed.** The line merged at `bd057c9`. |
| 4 | not ruled; no ruling is needed now | **closed by the README.** "What success looks like" now lists the standard's four starting measures, with lead time "from brief to accepted capability", and names the others as possible later. The Architect's advice to start the clock at the CEO's intent stands as advice only. |
| 5 | the standard's text stands | closed; nothing changes |
| 6 | the standard's text stands | closed; nothing changes |
| 7 | the standard's text stands | **closed by the README.** It now says the Team lead "does not implement or independently approve the implementation". |
| 8 | the standard's text stands | closed; nothing changes |

Gaps 1 and 2 were the CEO's own text, and the CEO's ATRIO README settled both. Sections 1 and 2 below keep the
wording they quoted when the gaps were found.

## 1. Who owns product direction

- **The README,** "The organisation", role table: the CTO's responsibility is "Product direction, priorities, roadmap,
  scope, budgets and product acceptance."
- **The README,** principle 1: "Product direction, strategic commitments and governing rules remain with the human."
- **The standard,** §2: "Direction, major commitments, new designs, policy, the governing rules" belong to the CEO.
  §3 gives the CTO "the roadmap and what is built next and why", and scope, order, budget and priorities.

The README's table disagrees with the standard and with the README's own first principle.

**In practice:** a CTO that reads the table alone could set direction and report it afterwards.

**Roads:**
- The table's cell drops "Product direction", or says the CTO carries the CEO's direction into a roadmap.
- Or the standard gives the CTO direction, which would undo principle 1.

**Recommendation:** the first road. The standard and the principle already say the same thing.

## 2. What the CEO does at the end of the flow

- **The README,** "How work flows", the diagram's last box: "CEO: Strategic visibility".
- **The standard,** §2: direction and major commitments are the CEO's "(strategic acceptance)". §4 step 8: "The CEO's
  strategic acceptance comes at milestones."

Visibility means the CEO is told. Acceptance means a milestone is not closed until the CEO says so.

**In practice:** under the README's picture, work ends at the CTO's product acceptance. Under the standard, each
brief ends there, and each milestone also needs the CEO.

**Roads:**
- The diagram's box reads "Strategic visibility, and acceptance at milestones".
- Or the standard drops the CEO's acceptance and keeps only the report.

**Recommendation:** the first road. It fits principle 5: the CEO keeps a real decision at the points that matter, and
only there.

## 3. A short summary against a full explanation

- **The README,** principle 5: the CTO "should explain the underlying reasoning, alternatives, trade-offs and
  uncertainties. I should understand enough to challenge it".
- **The standard,** §3 CTO, "With the CEO": "at most 2 pages and 3 decisions, each with a recommendation". The same
  list now also holds the README's sentence, since the CEO's addition of 2026-12-11.

The standard holds both rules and does not say which wins when a consequential decision needs more than the cap.

**In practice:** a CTO that obeys the cap can cut the explanation the vision asks for, and still be within the rules.

**Roads:**
- One line in the standard: the cap is for the routine summary; a consequential decision gets the room it needs.
- Or the cap wins, and a longer explanation is something the CEO asks for.

**Recommendation:** the first road. The cap exists to protect the CEO's attention, and principle 5 says where that
attention should go.

## 4. What is measured

- **The README,** "What success looks like", lists six interests:
  - cost per accepted deliverable;
  - time from intent to delivered capability;
  - engineering rework and review rounds;
  - defects discovered after integration;
  - operational human intervention;
  - coordination overhead.
- **The standard,** §10, starts with four measures:
  - lead time from brief to accepted capability;
  - review rounds per merged PR;
  - cost per accepted deliverable;
  - the CEO's operational interventions per week.

  Escaped defects come later, and the list grows "only when a decision needs it".

**The differences:**
- **The clock.** The README starts it at the CEO's intent; the standard starts it at the brief. The time between the
  CEO's first words and the brief is not measured.
- **Coordination overhead** has no measure in the standard.
- **Rework** is counted only as review rounds.
- **Defects after integration** are deferred.

**In practice:** backlog item 7, the metrics tool, will build the standard's list. Whatever is not in §10 by then is
not measured.

**Roads:**
- The standard's lead time starts at the CEO's intent, which the CTO records in the brief. The other three
  differences stay as the README's interests until a decision needs them.
- Or the standard adopts the README's whole list now.
- Or nothing changes, and the README's list is read as interest, not as a promise. Its own words are "I am interested
  in measuring".

**Recommendation:** the first road. The wait the CEO feels begins at the intent, and one date in the brief measures
it. The standard's rule against adding metrics without a decision is worth keeping for the rest.

## 5. Who the CEO talks to

- **The README,** "Getting started": "your primary interface with the organisation is the CTO". The organisation
  diagram joins the CEO to the CTO only.
- **The standard,** §1: the CEO talks to the CTO. The Architect talks to "the CEO when asked for a deep view". §3: a
  disagreement between the Architect and the CTO "goes to the CEO as one page". §10 counts a prompt typed into any
  other window as an operational intervention, apart from launches and deep views the CEO asked for.

The standard has a narrow line between the CEO and the Architect that the README's picture does not draw. The README's
"primary" leaves room for talking to the Team lead; the standard counts that as an intervention, and does not forbid
it.

**Recommendation:** the standard stands. The README is a fair simplification; a dotted line to the Architect would
make the picture complete.

## 6 to 8. Wording, where the standard is the stricter text

- **6. The path of review corrections.** The README's flow diagram sends "Corrections" from the reviewer straight to
  the worker. In the standard, the reviewer and the worker each talk to the Team lead only (§1). The Team lead
  records each verdict and stops a lane after two failed rounds (§6). That stop works only if every round passes
  through the Team lead.
- **7. What the Team lead may review.** The README: the Team lead "does not implement or review its own work". The
  standard, §3: it never "writes code or reviews a PR itself". The README's words would allow it to review someone
  else's work.
- **8. The Team lead's first question.** The standard's challenge list (§4 step 2) opens with "Does it serve the
  outcome?". The README's list of seven does not have it, though its review stage 1 does. The standard holds more
  here, and nothing needs to change.

Also cosmetic: the README writes "Team Lead", "High assurance" and "handover"; the standard writes "Team lead",
"High-assurance" and "hand-over".

## Not a disagreement: what the README leaves out

The README is silent on seats and generations, message ids, the invariants table, spend grants, path classes and the
merge conditions. Those are mechanisms, and a vision does not need them.

## What the README now covers of install, status and layout

Backlog item 9 asked for these three, and `docs/adopting.md` was written for them. Since the rewrite at `bf8661f`
the README covers them too: install steps, a repository structure, known limitations, and a list of what is
available. `docs/adopting.md` stays as the page with the detail, and its status table is the one kept true after
each merge.

Two things were noted for the README's redraft. As of `12ad74f`:
- its repository structure now shows `docs/` as a folder and lists no file under it, so nothing there is incomplete;
- its commands were not run in a clean environment yet. The README says so itself, under "Next"; brief
  `ceo-trio-20261211-2` requires the run.
