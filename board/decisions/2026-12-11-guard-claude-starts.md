---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-4
---
# The guard decides who may start a Claude session

**The CEO's words**, asked how to stop an agent from starting a Claude session outside the project's guards:
"Guard blocks it".

**Why.** A `claude -p` started outside the project runs with none of its hooks (lock-out runs 2 and 4). Whether the
harness asks the CEO before such a start depends on each machine's own settings, which the project cannot rely on. A
hook's refusal holds in every permission mode.

**The ruling.**
- Workers and reviewers may not start `claude` in any form.
- The TL may start it only in the capped live-test form: `--max-budget-usd` set, with the working folder inside a
  scratch fixture, never the project or its parent.
- It is built in the guard's code and tests under the CEO's guard bar, and armed with the other guards at the
  cut-over. About $10, on brief 4.
- Until it is armed: a live run happens only after the TL announces it to the CTO, who tells the CEO. No worker or
  reviewer starts one on its own.
- The CEO's own machine settings are unchanged.
