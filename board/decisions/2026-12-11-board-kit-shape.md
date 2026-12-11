---
date: 2026-12-11
kind: direction
brief: ceo-trio-20261211-3
---
# The board kit: its shape, and what every task's assessment holds

The CEO asked for the board to be designed fully: its upkeep, how it updates as work moves, task ids, and an
assessment for every task. The reason, in the CEO's words: "building a standard, will also help me in the future
design taffine agentic-project with the standard here as fundamental basis." Two decisions, each choosing between the
CTO's options:

1. **Shape.** The CEO's words: "Front door + linked records". `BOARD.md` is the CEO's page and the board's entry
   point, written only by the CTO (rule 6 of the board section). It links to the backlog (the CTO's), the lane files
   (the TL's) and the decision records, each with one writer. The kit documents every record:
   - its fields;
   - who updates what, and at which event;
   - size caps and the check that holds them;
   - archiving;
   - when the CEO's page is refreshed.
2. **Assessment.** The CEO's words: "Also estimate time and tokens". When the CTO ranks a task it records:
   - an id;
   - a size (S, M or L);
   - the risk class (fast, standard or high-assurance, STANDARD §4);
   - a cost range in dollars;
   - a token estimate;
   - a time estimate.

   When the task closes, the measured cost, tokens and lead time are recorded beside the estimates, which gives the
   estimate ratio used to calibrate later estimates.

   The CTO's recommendation was to measure time rather than estimate it, given estimates observed 1.5 to 2.4 times
   low. The CEO chose to estimate it as well. The estimate ratio will show whether the time estimate earns its keep.

   **The CEO's reason**, given the same day: "time assessment as addition is key for entire company to optimize it's
   forcast and projection, therefore i want it there, so we can always conduct retro's (learning cycle) but that will
   be from taffine's prespective". The estimates and measured values are the data a forecast and a retrospective read.
   The retrospective practice itself is a later item, framed from that future project's needs.

None of this changes the standard. The seven rules say what must hold; the kit is their default implementation.

   **And for this repository:** "but for CEO-Trio as standard - everything approved holds." The fields and rules above
   stand for the standard as decided. Only the retrospective practice is framed from that future project.

**Refined the same day**, on an adopting project's input (its CTO's read-only note, kept in that project and not
copied here). Two CEO decisions, each choosing between the CTO's options:
- **Estimates.** The CEO's words: "Tokens + time as ranges, $ derived". Each task estimates tokens and time as a
  likely and a pessimistic value (P50 and P90). Dollars are computed from tokens times the profile's prices. The first
  estimate is kept beside every re-estimate, with who estimated and when.
- **Small tasks.** The CEO's words: "Every task, light for S". An S task carries size, risk class, and one-number
  token and time guesses. M and L tasks carry full ranges. Every task feeds the retrospectives.
