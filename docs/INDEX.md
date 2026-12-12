# The Architect's index

Where the architecture's knowledge lives in this repository, one line per place. Kept by the Architect and read at
its boot; open to the CTO and the Team lead, who can ask the Architect about any decision, past or future, and get
the page it rests on. The CEO's decisions are not here: they are in `board/decisions/`, one dated file each, and the
rules are in `skills/atrio/STANDARD.md`.

**Two kinds of page.** An active page says what is true now and is corrected after every merge. A record says what
was found or advised on its day; it gains dated lines at its end and is never rewritten.

## Start from a question

| The question | Read |
|---|---|
| What is built, what is armed, and how far has each been seen to hold? | `adopting.md`, "Status" and "Enforcement, said plainly" |
| What may a role, a worker or a reviewer do, and what does the guard not stop? | `atrio-guard.md`, "What each rule is" and "Named limits" |
| Every tool call in the project is refused. What now? | `atrio-guard.md`, "Locked out" |
| Why did the merge tool refuse, and how is a verdict, a waiver or a go written? | `merge-tool.md`, "Every refusal" and "Record formats" |
| Is this path governing, CEO-gated, code or docs? | `path-classes.md`; the lists are in `.claude/atrio.json` |
| Who holds a seat, and how does a seat change hands? | `seat-files.md` |
| Why is the gauge silent, or its percentage not the status line's? | `gauge-failures.md` |
| Does Claude Code really behave the way a design assumes? | `harness-facts.md`: the facts table, then the open questions |
| How does a machine or a project move from the old names? | `migrating-to-atrio.md` |
| Does the standard say what the README says? | `standard-vs-readme.md` |
| What has the Architect found wrong, and what happened to it? | `architect-findings.md` |
| Why was it designed this way? | `consults/`, below |

## Active pages

| Page | Holds |
|---|---|
| `adopting.md` | install, the status of every part, the test count, platforms, the repository's layout |
| `atrio-guard.md` | the guards: each rule and its strength, the named limits, the lock-out roads, the live-test record |
| `merge-tool.md` | the merge tool: its conditions, every refusal, the record formats, what its real runs showed |
| `path-classes.md` | how a path gets its class, and the named limits |
| `seat-files.md` | the seat file: format, claim, lock, limits |
| `gauge-failures.md` | the gauge: where its capacity comes from, and how a failure shows |
| `harness-facts.md` | each Claude Code behaviour the standard rests on, with its source and version, and what is still open |
| `migrating-to-atrio.md` | the rename to ATRIO: what changed, how to move over and back, what ran here |

## Records

| Record | Holds |
|---|---|
| `architect-findings.md` | the findings, A8 onward (A1 to A7 are in the backlog), each with what followed |
| `standard-vs-readme.md` | the gaps between the standard and the README, and the CEO's rulings; none is open |
| `atrio-cutover-runbook.md` | the runbook the cut-over of 2026-12-12 followed, with the lock-out drill |

**Findings, and where each stands:**

| Finding | In one line | Stands |
|---|---|---|
| A8 | an idle compaction comes with no hand-over | backlog item 16; one full in-place cycle seen so far |
| A9 | an armed guard can lock the whole project | done: the "Locked out" page and the merge tool's guard probe |
| A10 | role names are tied to one machine's folder name | backlog item 19, for the standard's next revision |
| A11 | every merge runs the whole suite, and needs `main` still while it does | backlog item 22, P1 |
| A12 | nothing carries the guard or the merge tool into another project | backlog item 24, P0; three roads, the CEO's decision |

**Consults,** in `consults/`, named by the message that asked:

| File | The question | What became of it |
|---|---|---|
| `ceo-trio-20261211-1-3` | seat files, the guard's hook command, where tests run, the merge records | built; one algorithm corrected forward (a merge commit bypassed it) |
| `ceo-trio-20261211-1-6` | where the worktree prefix is stripped from a path | rested on a false premise about worktrees, which cost a review round |
| `ceo-trio-20261211-1-20` | is the path design complete? | the ways a path, or a file's text, can pass a review as something it is not; the config and the merge tool close them |
| `ceo-trio-20261211-2-2` | the installation profile, context capacity, gauge failures, the installer | built in brief 2's lanes G and I |
| `ceo-trio-20261211-2-24` | how to verify persistence end to end | lane P is parked; its live runs are owed |
| `ceo-trio-20261211-2-25` | what `/atrio`'s setup report rests on, and what its authority is | adopted; the skill landed without the check |
| `ceo-trio-20261211-2-29` | the setup check after two failed reviews: an allowlist | the design for backlog item 24's brief |
| `ceo-trio-20261211-3-2` | an independent view of the board contract | the contract is STANDARD §13 |
| `ceo-trio-20261211-4-1` | the design of the rename to ATRIO | adopted whole; the cut-over ran on 2026-12-12 |
| `ceo-trio-20261211-4-n4` | the plan for the docs through the rename | done |

## What is not here

- The Architect's working state is `board/state/architect.md`: what is in flight, messages, lessons, procedures.
- A view across several projects on one machine belongs in the private installation folder, never in a public
  repository. None is kept yet (backlog item 31).
- Machine facts (the interpreter, model ids, measured prices) are in the private installation profile.

## Keeping it

A new page, finding or consult gets its line here in the commit that adds it. A finding's or a consult's last
column changes when its state does. If a question in the first table has no page, that is a gap to fill or a
finding to record.
