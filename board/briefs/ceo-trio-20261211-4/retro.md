# Retrospective: brief ceo-trio-20261211-4, the ATRIO rename

Written by the CTO on 2026-12-12 at the brief's acceptance (backlog item 23's first record). Numbers are read from
git and the session transcripts; dollars are call counts times the per-call price, so approximate.

## The numbers

| Measure | Value | Source |
|---|---|---|
| First estimate | $120 | the brief's header |
| Measured cost | about $500 (4.2x) | the measuring script over both TL windows, sub-agents apportioned |
| Grant steps | $120, $220, $350, $460, $500, $520 | `board/decisions/` grant records |
| Lead time | about 21.5 hours, briefed 07:42 to accepted 05:20 | git |
| Merged branches | 16 | merge commits naming the brief |
| Review records | 30, about 1.9 per merge | `board/reviews/` |
| Self-reported spend | ran about 40% low on 2026-12-11, and about $15 low at 04:40 on 2026-12-12 | the TL's figures against the measure |
| Stalled agents | three, idle between 100 minutes and 2 hours (2026-12-11) | the TL's state; backlog item 17 |
| Live runs at the cut-over | six, $0.89, all as expected | `cutover-record.md` |
| Cut-over result | passed first time, no undo | the two cut-over records |

## What worked

- **Six rehearsals before one cut-over.** The cut-over passed every check on its first run. The rehearsal harness
  found what the runbook missed each time; its cost was a fraction of a failed cut-over on the live machine.
- **Freezes with an exact head.** Main frozen at 57f7def, the rename pinned at 12ad74f5, the patch pinned at 9436e34a:
  each go bound to a head, so nothing moved between the CEO's go and the act.
- **Files as the record, messages as pointers.** Every ruling went into a file first; tonight's handovers across
  seven windows lost nothing.
- **A FAIL is fixed, never argued.** The runbook branch's FAIL (the name check, M1) was folded and re-reviewed under a
  stop rule set in advance.

## What did not

- **The estimate was four times low.** It priced the rename as text work. It became the rename plus the guards'
  arming, a merge tool hardening, an installer migration and a rehearsal harness, each reviewed at a high bar.
- **Review depth ran above risk for a while.** The one-time rename script was reviewed at security level (about $63),
  and lane A1 took three FAIL rounds on crafted names until the CEO set the guard review bar.
- **Self-reported spend is unreliable.** Twice the TL's own figure ran low; only the measure is used now.
- **A window closed without its record.** The stage 2 window ended before writing what it did; the CTO rebuilt the
  record from evidence (`cutover-record-stage2.md`), and three of its checks could no longer be read.
- **A shell command passed `-` to the interpreter** (the CTO, 04:15 on 2026-12-12), the same miss the TL had
  recorded the day before: about 353 MB of output in two minutes, stopped, nothing harmed.

## Lessons, each decided (STANDARD §9)

| Lesson | Decision |
|---|---|
| Price a brief by its parts, including the review bar each part needs, and raise the alarm at 1.5x (STANDARD §10 already says so) | applied: a local procedure in the CTO's state; future briefs list parts with their review bar |
| Measure spend before every review or fold; never take an agent's figure | applied, already in the CTO's local procedures |
| Set a stop rule before a retry round, not after | applied: used for the runbook record (`fbfd8a2`) |
| A window the CEO opens for a governing step writes its own record before it closes | **governing** (it changes what the CEO's windows must do): to the CEO in the next summary, with the recommendation to add it to the runbook template and to `/atrio`'s instructions |
| Never pass `-` to the interpreter on a command line, and never run a placeholder command | applied: in the CTO's state; it is already in the TL's briefs to workers |
| Review depth matches risk (the guard review bar) | applied since 2026-12-11 (`2026-12-11-guard-review-bar.md`) |

## Carried forward

- The full rehearsal in WSL: brief 2's lane V, before any Linux claim (gate G6).
- The runbook review's Nice-to-haves and the TL's findings in `lanes.md` at 762005d: listed in the backlog for ranking.
- Tokens per model and the three-way lead time are not measured yet: backlog items 7 and 23.

Correction (the CTO, 2026-12-12, 07:20): the acceptance was committed at 05:12 (ee8e41c), not 05:20; the lead time stays
about 21.5 hours.
