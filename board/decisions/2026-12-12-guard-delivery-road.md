---
date: 2026-12-12
kind: design
item: 24
---
# How the guard and the merge tool reach an adopting project

**The CEO's words**, answering the CTO's three decisions on the status page, the second of which was this road: "i
accept all decisions."

**The decision** (the Architect's recommendation, finding A12 in `docs/architect-findings.md`, the three-road table):
- **The plugin is the carrier, not the home.** The installer, and later a plugin (backlog item 20), delivers the
  files to a machine.
- **A tracked copy in each project is the home.** `/atrio`, in a window the CEO opens in that project, copies the
  scripts into a governing-class place, records the upstream commit they came from, and writes the tracked hook that
  names the copy. The guard stays fail-closed and changes only by a governing act in that project.
- **The check before arming** is option B of consult `docs/consults/ceo-trio-20261211-2-29.md`: hooks must equal the
  canonical text `/atrio` writes, and the gate is an exit code.

**Follows from it.** Backlog item 24 is briefed on this road before milestone M2. The README's claims about guards
for a new project (the "Establish your first Trio" sentence and the "Available" tick) change to match, in a wording
the CTO brings to the CEO for approval, since the README is the CEO's text.
