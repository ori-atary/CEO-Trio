# CEO Trio

### An operating model for persistent agentic engineering organisations.

**Build an engineering organisation, not just an agent.**

Created by [Ori Atary](https://github.com/ori-atary) · Apache 2.0

---

## The vision

AI coding agents have changed how we write software.

CEO Trio explores how they can change the way we run engineering organisations.

What if, instead of repeatedly prompting, supervising and coordinating individual AI agents, you could establish a persistent engineering organisation that understands your product, owns its responsibilities, learns from its mistakes and continuously delivers value?

An organisation that operates across tasks, milestones and context windows.

An organisation in which you remain the CEO.

CEO Trio is an operating model for building such an organisation — combining persistent agent roles, delegated authority, engineering discipline, institutional memory and human strategic ownership.

## The problem

As AI agents become increasingly capable, writing code is no longer the only bottleneck.

Managing the agents becomes one.

- Who owns the product direction?
- Who decides whether a feature should exist?
- Who protects architectural integrity?
- Who independently verifies the implementation?
- What happens when an agent loses its context?
- How do multiple agents work without conflicting responsibilities?
- How do we control spending without compromising quality?
- How does the human remain in control without supervising every operation?

These are not merely prompting problems.

**They are organisational problems.**

CEO Trio approaches them accordingly.

## The organisation

One human CEO. Three persistent leadership agents. An on-demand execution workforce.

```mermaid
flowchart TD
    CEO["CEO — Human"]
    CTO["CTO — Strategy & Product"]
    ARCH["Architect — Technical Integrity"]
    TL["Team Lead — Engineering Execution"]
    W1["Worker"]
    W2["Worker"]
    W3["Worker"]
    R["Independent Reviewer"]

    CEO <-->|Intent & decisions| CTO
    CTO <-->|Briefs & outcomes| TL
    CTO <-.->|Direction & fit| ARCH
    ARCH <-.->|Technical advice| TL

    TL --> W1
    TL --> W2
    TL --> W3
    TL --> R

    W1 -.->|Deliverables| TL
    W2 -.->|Deliverables| TL
    W3 -.->|Deliverables| TL
    R -.->|Verification| TL
```

| Role | Responsibility |
|---|---|
| **CEO** | Human intent, vision, strategy, governing authority and major decisions. |
| **CTO** | Product direction, roadmap, priorities, budgets and product acceptance. |
| **Architect** | Architectural coherence, technical knowledge and engineering guidance. |
| **Team Lead** | Planning, delegation, coordination, integration and engineering acceptance. |
| **Worker** | Implementation, testing and delivery within an assigned scope. |
| **Reviewer** | Independent scrutiny of value, placement, correctness and risk. |

The CTO, Architect and Team Lead form the persistent leadership trio.

Workers and reviewers are instantiated as needed.

Each role has defined authority, explicit responsibilities and clear boundaries.

For code changes, the author, reviewer and merger are separate roles.

## Four fundamental principles

### 01 — Autonomous in execution, never in intent

Agents should act independently within their delegated authority.

They should not independently redefine the product vision, governing rules or strategic commitments.

The human remains the ultimate decision-maker.

### 02 — The organisation is persistent; the process is proportional

The leadership trio remains established across tasks and milestones, accumulating knowledge of the product, its architecture and its history.

A small request should cost a short brief, not a ceremony.

Complex or high-risk changes receive the additional scrutiny they deserve.

### 03 — A policy is not a guarantee

Instructions guide agent behaviour.

Mechanisms enforce invariants.

CEO Trio distinguishes between behavioural policies, mechanical enforcement, drift prevention and genuine security boundaries.

It does not claim guarantees that the underlying harness cannot provide.

### 04 — Reality wins

Conversations are temporary. The organisation must survive them.

When an agent loses context, compacts its conversation or is replaced, it reconstructs its operational state from durable evidence: repository history, pull requests, CI results, decisions and project records.

Memory supports reality. It does not replace it.

## How it works

```mermaid
flowchart TD
    A["CEO — Intent"] --> B["CTO — Outcome & Brief"]
    B --> C["TL — Challenge & Plan"]
    C <-->|When warranted| X["Architect — Consultation"]
    C --> D["Worker — Implement & Test"]
    D --> E["Reviewer — Stage 1: Value & Placement"]
    E -->|Pass| F["Reviewer — Stage 2: Engineering Quality"]
    E -->|Fail| C
    F -->|Corrections| D
    F -->|Accepted| G["TL — CI, Merge & Engineering Acceptance"]
    G --> H["CTO — Product Acceptance"]
    H --> I["CEO — Strategic Visibility"]
```

### 1. Define the outcome

The CTO translates the CEO's intent into an actionable brief with a defined outcome, scope, budget and Definition of Done.

### 2. Challenge before building

Before implementation begins, the Team Lead asks:

- Does this need to exist?
- Does it need to exist now?
- Are we solving the root problem?
- Is this the right architectural boundary?
- Can existing functionality solve it?
- Is there a simpler approach?

The Architect is consulted when the decision warrants deeper technical reasoning.

### 3. Execute

Workers implement the approved direction in isolated worktrees, following the project's engineering conventions, requirements and testing policies.

### 4. Independently review

A fresh reviewer challenges the implementation in two stages.

**Stage 1 — Value and placement**

Should this change exist at all? Does it serve the intended outcome? Does it belong where it was implemented?

**Stage 2 — Engineering quality**

Is it correct, safe, sustainable under expected load, tested, fast and lean?

A technically correct implementation of the wrong solution is still the wrong solution.

### 5. Integrate and accept

The Team Lead owns engineering acceptance and integration.

The CTO owns product acceptance.

The CEO retains strategic authority.

A merged pull request is evidence of engineering progress. It is not, by itself, evidence of product value.

## Engineering philosophy

CEO Trio evaluates engineering decisions in the following order:

**Correct → Safe → Holds under load → Tested → Fast → Lean**

The organisation favours existing functionality over duplication, necessary simplicity over speculative flexibility, and root-cause fixes over local workarounds.

It challenges unnecessary requirements before implementation, rather than celebrating unnecessary code afterwards.

Minimalism never justifies compromising security, correctness, accessibility, data integrity or explicit product requirements.

The objective is not to produce more code.

The objective is to produce more value.

## Persistence and institutional memory

Most individual agent sessions have a finite context.

An engineering organisation should not.

CEO Trio is designed around controlled handovers, persistent role state, version-controlled decisions, explicit ownership and recovery from interrupted execution.

The organisation accumulates three forms of capital:

| Capital | What accumulates |
|---|---|
| **Contextual** | Understanding of the product, its architecture, history and current challenges. |
| **Institutional** | Engineering conventions, decisions, lessons and operating procedures. |
| **Operational** | Tooling, enforcement mechanisms, verification processes and recovery capabilities. |

Individual sessions may be temporary.

The organisation persists through its knowledge, responsibilities and durable state.

## Proportional execution

Not every task deserves the same amount of process.

| Execution class | Intended use |
|---|---|
| **Fast** | Small, well-understood, low-risk changes. |
| **Standard** | Ordinary features, bug fixes and engineering improvements. |
| **High assurance** | Security, sensitive data, critical interfaces, concurrency, destructive operations and other consequential changes. |

The organisation remains the same.

The depth of planning, verification and assurance changes according to risk.

Mandatory project requirements remain the minimum in every execution class.

## Governance by design

CEO Trio aims to establish explicit, auditable boundaries around:

- Strategic and engineering authority.
- Implementation, review and integration.
- Scope and budget delegation.
- Production releases and irreversible operations.
- Independent verification.
- Task ownership and recovery.
- Changes to the organisation's own governing rules.

Agents may improve their delegated operating procedures.

They may not independently relax the rules that govern their authority.

The objective is to evolve from an organisation that follows instructions into an organisation that operates within enforced invariants.

## CEO Trio vs. task-oriented agent workflows

| Task-oriented workflow | CEO Trio |
|---|---|
| Organised around a task | Organised around a product |
| Agents instantiated to solve a problem | Persistent leadership with on-demand execution |
| Context primarily serves immediate work | Institutional knowledge survives individual tasks |
| Human coordinates execution | Human directs strategy |
| Success measured by task completion | Success measured by accepted product value |
| Agent-level optimisation | Organisation-level optimisation |

CEO Trio is not intended to replace coding agents, orchestration frameworks or development environments.

It provides an organisational model in which those capabilities can operate.

## Measuring success

The central objective of CEO Trio is:

> Maximise sustained product value per unit of human attention, time and money, without compromising correctness, security or long-term maintainability.

The organisation should be evaluated through outcomes such as:

- Cost per accepted deliverable.
- Lead time from intent to delivered capability.
- Engineering rework.
- Defects discovered after integration.
- Operational human intervention.
- Coordination overhead.

Not lines of code. Not the number of running agents. Not the number of tokens consumed.

If managing more sophisticated products progressively requires less operational human intervention, the organisation is moving in the right direction.

## Who is this for?

CEO Trio is designed for:

- Solo founders building multiple products.
- Engineers working with autonomous coding agents.
- Technical leaders exploring agentic engineering.
- Software teams experimenting with delegated AI execution.
- Researchers and builders interested in persistent multi-agent systems.

It is particularly relevant to long-lived software projects where continuity, architecture, ownership and maintainability matter as much as immediate execution speed.

## Project status

**Early development — experimental.**

CEO Trio originated from practical experimentation with persistent AI-driven software development.

The operating standard and its first reference implementation, built around Claude Code, are being refined and prepared for public distribution.

The methodology is intended to be transferable across agent environments, while individual enforcement and persistence capabilities depend on the underlying harness.

This repository is the beginning of that public effort.

CEO Trio does not currently claim formally verified security isolation, uninterrupted autonomous operation or independently validated productivity improvements.

## Roadmap

- [ ] Publish the canonical CEO Trio operating standard.
- [ ] Publish the Claude Code reference implementation.
- [ ] Provide role definitions and project setup tooling.
- [ ] Document persistence, compaction and handover mechanisms.
- [ ] Document enforcement capabilities and known limitations.
- [ ] Provide a reproducible example project.
- [ ] Publish real-world case studies and operational measurements.
- [ ] Enable independent adoption and community contributions.
- [ ] Explore portability across additional agent environments.

## Contributing

CEO Trio is an invitation to explore a different way of organising AI-driven engineering.

Contributions, experiments, criticism and alternative approaches are welcome.

Particularly valuable contributions include:

- Real-world adoption experiences.
- Failure scenarios and recovery strategies.
- Improvements to governance and verification.
- Reductions in coordination overhead.
- Reproducible performance and cost measurements.
- Simpler mechanisms that achieve stronger guarantees.

Every proposed improvement should answer the same question that CEO Trio asks of its own engineering work:

**Does it genuinely need to exist?**

## Author

**Ori Atary**

Creator and maintainer of CEO Trio.

This project is driven by an interest in software engineering, organisational leadership, autonomous systems and the future of human-led AI organisations.

[GitHub](https://github.com/ori-atary)

## License

Licensed under the [Apache License, Version 2.0](LICENSE).

---

*The future of software engineering may not be defined solely by how capable individual AI agents become, but by how effectively we organise them.*

**Human-led. Agent-executed. Engineering-driven.**

**CEO Trio.**
