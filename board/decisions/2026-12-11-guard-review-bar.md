---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-1
---
# The bar a guard is reviewed against

**The CEO's words**, choosing between recording the bar and keeping the strict bar: "Record the bar".

**The bar.** STANDARD §2 says the guards "stop drift and accidents, not a determined agent", and that a guard is never
called a security boundary. Reviewers judge a guard against the names, paths and commands an agent could plausibly
produce by mistake.
- A bypass that needs a deliberately crafted input is not a Must-fix against a guard. It is filed as a named limit:
  in the guard's docs, and in the backlog for the CTO to rank.
- A fix that closes a whole class cheaply, such as refusing inputs outside a plain character set, is still welcome.

**Why.** Three review rounds on the guards' path module each found a new class of crafted name. Against the strict bar,
the reviews would not converge, and the standard never asked for that bar. This ruling changes no text in the standard.

**Scope.** It covers the guards (STANDARD §2, I1 to I4, I6 and I8). For the merge tool, an input outside the plain set
counts as code and needs review, so a crafted name can never merge unreviewed through it.
