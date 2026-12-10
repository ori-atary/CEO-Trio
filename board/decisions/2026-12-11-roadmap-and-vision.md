---
date: 2026-12-11
kind: direction
---
# Roadmap to adoption, and the README as the vision

**The CEO's words:** "i do want to run eventually to "/trio" here, test correctness and verify success, and then
with the updated standard and skills, implement that in mayassist and taffine projects, and updating the CEO-Trio,
which should serve as standard - make sure to have the repo readme (which i personally written) as a vision document
to be aware of. while the skills should function as standard."

**What the CTO takes from it:**
- **Two homes, two jobs.** `README.md` is the CEO's vision: why the organisation exists and what it should feel like.
  Every role reads it and weighs work against it. The CEO writes it, and no role edits its text. The standard
  (`skills/trio/STANDARD.md`) and the skills are normative: they say what roles do. Where the two disagree, no role
  picks a side. The gap goes to the CEO as a decision.
- **This repository is the source.** Other projects adopt the standard from here, through `/trio`, and lessons found
  there come back here as backlog items. They never become local forks of the rules.
- **Milestones, in order:**
  - M1, proven at home: brief `ceo-trio-20261211-1` accepted, then the CEO opens `/trio` in this repository. It
    applies the arming patch and audits this repository's trio against the standard. Success is a clean audit and
    the guards' live tests passing in place.
  - M2, the first adopting project: `/trio` mode A, audit and then migrate, with its live roles kept running.
  - M3, the second adopting project, the same way, with what M2 taught folded back here first.
