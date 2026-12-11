<!-- DRAFT of the README as ATRIO, for the CEO's approval (brief ceo-trio-20261211-4, lane N4). It is written
     to replace README.md at the repository root, so its links are relative to the root. Every change that is
     more than a name is listed in docs/consults/ceo-trio-20261211-4-n4.md. Remove this comment when the text
     is adopted, and delete this file. -->
<p align="center">
  <img src="https://github.com/user-attachments/assets/ea3526a0-48f6-416a-98f3-2a1ca159e996" width="180" alt="ATRIO">
</p>

<h1 align="center">ATRIO</h1>

<p align="center">
  <strong>The Agentic Trio</strong>
</p>

<p align="center">
  An operating model for persistent agentic engineering organisations.
</p>

<p align="center">
  <a href="skills/atrio/STANDARD.md"><img src="https://img.shields.io/badge/Standard-v2.3-blue" alt="Standard"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-green" alt="License"></a>
  <img src="https://img.shields.io/badge/Reference-Claude%20Code-orange" alt="Claude Code">
  <img src="https://img.shields.io/badge/Status-Experimental-yellow" alt="Experimental">
</p>

<p align="center">
  <a href="#getting-started">Getting Started</a> |
  <a href="#the-organisation">Architecture</a> |
  <a href="skills/atrio/STANDARD.md">The Standard</a> |
  <a href="#persistence-and-context-management">Persistence</a> |
  <a href="#known-limitations">Limitations</a>
</p>

---

## What is ATRIO?

ATRIO stands for Agentic Trio. It establishes a persistent AI engineering organisation
within your software project, led by you.

Rather than manually coordinating individual coding agents,
you work with three persistent leadership roles:

- **CTO:** Roadmap, priorities and delegation.
- **Architect:** Technical integrity and architectural judgment.
- **Team Lead:** Engineering execution, independent review and integration.

Workers and reviewers are instantiated as needed, while the
leadership roles retain their responsibilities and accumulated
project knowledge across tasks and context compactions.

You remain responsible for the vision, direction and consequential
decisions. The organisation handles the execution.

ATRIO provides a canonical operating standard and a
Claude Code reference implementation that can establish,
audit and maintain this organisation within an existing
software project.

This repository is itself being developed using ATRIO.

Created by [Ori Atary](https://github.com/ori-atary).

ATRIO was formerly named CEO-Trio. If you installed it under that name, see
[Moving from CEO Trio to ATRIO](docs/migrating-to-atrio.md).

## Why I built this

I find this period in software engineering incredibly exciting. The ability to take an idea and turn it into a working product, sometimes within hours, is remarkable.

I believe we need to embrace AI, learn how to work with it and adapt the way we engineer software. But I also have some concerns about where we are heading.

I feel that, in many cases, we as humans are gradually losing our grip on the steering wheel of our own software projects. We delegate not only implementation, but also reasoning, problem-solving and technical decisions, sometimes without even noticing it.

We find ourselves approving implementations we do not fully understand, accepting architectural decisions we never really made, and building features simply because an agent suggested them.

I worry about what this means for our critical thinking, our ability to understand complex concepts and our development as engineers.

AI gives us an incredible capacity to create, but that same capacity can produce unnecessary complexity, technical debt, expensive development cycles and products that deliver very little actual value. The fact that we can build something quickly does not mean it is worth building.

I do not think the answer is to use AI less. I think we need to learn how to use it better.

To me, what matters is building valuable things that reflect our real intentions, judgment and influence. I want to benefit from the full power of AI while remaining connected to what I am creating, understanding the important decisions behind it and being able to challenge them.

This is what led me to develop ATRIO.

## The idea

Instead of constantly prompting, supervising and coordinating individual AI agents, I wanted to establish an engineering organisation that I could lead.

I wanted to be able to approach my CTO with a product idea, a concern, a small feature request or even an incomplete thought, knowing that there was already an engineering organisation in place to take it forward.

The CTO knows the product and its priorities. The Architect knows its structure, conventions and technical history. The Team Lead knows what is being worked on and how to manage its execution.

They do not need to be assembled and introduced to the project every time I have a request.

For example, I might ask the CTO:

> I think our onboarding process is too complicated. Can we reduce the number of steps without losing any essential information?

I expect the CTO to understand the intended outcome, challenge the idea where necessary and delegate the work to the Team Lead. The Team Lead manages the implementation, review and integration.

I should not have to open worker sessions, manually transfer context between them or supervise every pull request.

If instead I want to reconsider a fundamental aspect of the product, I expect the CTO to engage with me, consult the Architect and help me understand the alternatives before committing to a direction.

In both cases, the same organisation is already there.

## Getting started

The Claude Code reference implementation is built around two skills.

| Skill                                                       | Responsibility                                                                    |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------- |
| [`/atrio`](skills/atrio/SKILL.md)                             | Establish, audit and govern a project's engineering organisation.                 |
| [`/compaction-roleopt`](skills/compaction-roleopt/SKILL.md) | Configure context monitoring, controlled handovers and in-place session recovery. |

You normally start with `/atrio`. It configures the organisation and invokes `/compaction-roleopt` as part of the setup.

### 1. Prerequisites

The reference environment is Windows 11 with Git for Windows. The installer and its tests also pass on Linux in WSL, but no role has been run there yet.

You will need:

- Claude Code 2.1.340 or later, with access to the required models and agent capabilities.
- Git.
- Python 3.13 or later for the context gauge, the tools and the installer. They use the standard library only. pytest is needed only to run the tests.
- On Windows, Git Bash for the reference hook configuration.
- A Git repository to which you want to introduce ATRIO.
- An installation profile describing your local environment. The installer creates a first version for you.

ATRIO relies on specific Claude Code capabilities, particularly persistent sessions, sub-agents, hooks, context compaction and communication between sessions.

See [Harness facts](docs/harness-facts.md) for verified behaviours, version dependencies and open technical questions, and [Adopting ATRIO](docs/adopting.md) for the installation details and the current status of each part.

### 2. Install ATRIO

Clone the repository:

```powershell
git clone https://github.com/ori-atary/atrio.git
cd atrio
```

Run the installer with the Python interpreter you want the tools to use:

```powershell
<python> install.py
```

On Windows, `.\install.ps1 -Python <python>` does the same. The installer checks your environment first, prints its plan and only then acts. Add `--dry-run` to see the plan without changing anything.

The installer links the two skills into your personal Claude Code skills directory:

```text
~/.claude/skills/
    atrio/
    compaction-roleopt/
```

On Windows, these are directory junctions pointing to the cloned ATRIO repository. On Linux, they are symbolic links.

If something else already sits where a link belongs, the installer refuses and changes nothing. With `--replace`, it moves what is in the way to a backup folder first, so nothing is silently overwritten.

`<python> install.py --uninstall` removes the links again.

Keep this installation checkout on the `main` branch. Since the installed skills link to it directly, changing its checked-out branch changes the skill versions available to your projects.

### 3. Configure your installation profile

The current implementation expects a private installation profile at:

```text
~/.claude/atrio/LOCAL.md
```

This file describes your local environment, including:

- Available model identifiers and their assigned roles.
- The Python interpreter path.
- Claude Code launch commands.
- Context capacity and compaction configuration.
- Machine-specific rules and verified harness capabilities.

The installer creates this file from an [example](skills/atrio/LOCAL.example.md) when you do not have one, with your Python interpreter filled in. It never edits a profile that already exists. Completing the profile is still a manual step: replace the remaining placeholders before you launch your first role.

The required configuration is described in the example, the [standard](skills/atrio/STANDARD.md) and the two skill definitions.

Keep personal paths, credentials and private configuration out of public repositories.

### 4. Establish your first Trio

Open a terminal in the root of the project you want to work on:

```powershell
cd <your-project>
claude
```

Inside Claude Code, run:

```text
/atrio
```

If the project does not already have a Trio, the skill studies its:

- Architecture and technology stack.
- Existing code and development conventions.
- Dependencies, tests and CI.
- Documentation and project management structure.
- Release process and security requirements.

It then generates an organisation fitted to that specific project.

The generated configuration includes the three leadership roles, their context handover skills, worker and reviewer definitions, persistent role state, and applicable guard and context monitoring configuration.

A fresh reviewer checks the result against the canonical standard.

At the end, `/atrio` reports what was configured, which mechanisms have been verified, and the three commands needed to launch your leadership sessions.

### 5. Launch the organisation

Open three terminal windows and use the launch commands provided by `/atrio`.

Each window runs its respective project-specific role:

| Session   | Role command           |
| --------- | ---------------------- |
| CTO       | `/<project>-cto`       |
| Architect | `/<project>-architect` |
| Team Lead | `/<project>-tl`        |

The project-specific launch commands include the appropriate model and context configuration.

Once the three roles are established, your CTO becomes your primary interface with the organisation.

### 6. Give your CTO a first request

Start with something small and well understood.

For example:

> I want to improve the error messages shown when a user enters invalid input. Understand the existing behaviour, propose a simple improvement and take it through the normal development process.

The CTO establishes the intended outcome and delegates the work. The Team Lead coordinates implementation, verification and integration.

You remain available for meaningful decisions, rather than managing each operational step.

### 7. Audit an existing organisation

Running `/atrio` again in a project with an existing Trio initiates an audit.

The skill identifies deviations from the canonical standard, prepares a report and waits for the CEO's approval before applying corrections.

This provides an upgrade path for existing organisations as the standard evolves.

## The organisation

ATRIO consists of one human CEO, three persistent leadership agents, and workers and reviewers instantiated as needed.

```mermaid
flowchart TD
    CEO["CEO (Human)"]
    CTO["CTO<br/>Roadmap and product"]
    ARCH["Architect<br/>Technical integrity"]
    TL["Team Lead<br/>Engineering execution"]

    CEO <--> CTO
    CTO <--> TL
    CTO <-->|Consultation| ARCH
    ARCH <-->|Consultation| TL

    subgraph Execution["On-demand execution"]
        W1["Worker"]
        W2["Worker"]
        W3["Worker"]
        R["Independent reviewer"]
    end

    TL <--> W1
    TL <--> W2
    TL <--> W3
    TL <--> R

    classDef human fill:#b78b42,stroke:#dfb76d,color:#fff
    classDef leader fill:#173c59,stroke:#529ac3,color:#fff
    classDef agent fill:#263747,stroke:#758fa3,color:#fff

    class CEO human
    class CTO,ARCH,TL leader
    class W1,W2,W3,R agent
```

| Role          | Responsibility                                                                                    |
| ------------- | ------------------------------------------------------------------------------------------------- |
| **CEO**       | Human intent, vision, strategy and governing authority.                                           |
| **CTO**       | Roadmap, priorities, scope, budgets and product acceptance.                                       |
| **Architect** | Architectural integrity, technical knowledge, conventions and engineering consultation.           |
| **Team Lead** | Planning, delegation, engineering decisions, coordination and integration.                        |
| **Worker**    | Implementation and testing within an assigned scope.                                              |
| **Reviewer**  | Independent evaluation of the necessity, placement, quality and correctness of an implementation. |

The CTO, Architect and Team Lead form the trio.

These are persistent roles. Each has its own context, responsibilities, authority and accumulated understanding of the project.

The workers and reviewers are instantiated according to the work required.

The CTO does not write code. The Architect advises rather than manages. The Team Lead owns engineering execution but does not implement or independently approve the implementation.

For code changes, the author, reviewer and merger are separate roles.

### Intelligence allocation

Not every responsibility requires the same model.

The standard allocates models according to the nature of each role's work.

| Role      | Model tier                                    | Reference model |
| --------- | --------------------------------------------- | --------------- |
| CTO       | Strong strategic reasoning                    | Opus            |
| Architect | Deep technical reasoning                      | Fable           |
| Team Lead | Strong engineering and coordination reasoning | Opus            |
| Worker    | Economical implementation                     | Sonnet          |
| Reviewer  | Strong critical reasoning                     | Opus            |

The worker is responsible for most of the implementation volume, so its default model is selected with economics in mind.

For more consequential work or repeated implementation failures, the Team Lead may escalate a worker to a stronger model within its delegated authority.

The relevant economic metric is the cost of an accepted deliverable, rather than the price of an individual model call.

Exact model identifiers and measured costs belong in the installation profile.

## The five principles

### 1. Autonomous in execution, never in intent

The organisation should act independently within its delegated authority.

Product direction, strategic commitments and governing rules remain with the human. Agents may question these decisions and propose alternatives, but they cannot independently redefine them.

Delegating implementation does not mean delegating ownership.

### 2. The organisation is persistent; the process is proportional

A small feature request should not require an elaborate planning process simply because multiple roles exist.

The CTO and Team Lead already understand the project. Sometimes a short brief is all that is needed. More complex or consequential work deserves deeper planning, architectural consultation and verification.

The organisation stays the same. The amount of process changes according to the work.

### 3. A rule in a skill is a policy; only a mechanism is a guarantee

Telling an agent not to do something is different from preventing it from doing it.

Where practical, important restrictions should be enforced through permissions, repository protections and deterministic mechanisms.

Where the underlying environment cannot enforce a restriction, that limitation should be acknowledged. A guard that prevents common mistakes is useful, but it should not be mistaken for a security boundary.

### 4. Reality wins

Agent sessions have limited context. They can compact their conversations, lose information or terminate unexpectedly.

The organisation must be able to recover from these events without depending solely on what an agent remembers.

Decisions, responsibilities, work in progress and important knowledge should survive individual sessions.

When memory contradicts the actual code, repository history, CI results or other durable evidence, reality wins.

### 5. Human involvement should become more meaningful, not merely smaller

Reducing human intervention is not the same as improving human involvement.

I want to spend less time coordinating agents and correcting their operational mistakes, and more time thinking about the product, understanding important technical concepts and making meaningful decisions.

The organisation should preserve the human's ability to understand, challenge and influence consequential product and engineering decisions.

When the CTO presents an important recommendation, it should explain the underlying reasoning, alternatives, trade-offs and uncertainties. I should understand enough to challenge it, and I expect it to challenge me when my assumptions are questionable.

Having the authority to approve a decision is not enough if we no longer understand what we are approving.

## How work flows

```mermaid
flowchart TD
    A["CEO: Intent"]
    B["CTO: Outcome and brief"]
    C["Team Lead: Challenge and plan"]
    X["Architect: Consultation"]
    D["Worker: Implementation and testing"]
    E["Reviewer: Stage 1<br/>Value and placement"]
    F["Reviewer: Stage 2<br/>Engineering quality"]
    G["Team Lead: CI and integration"]
    H["CTO: Product acceptance"]
    I["CEO: Strategic visibility<br/>Acceptance at milestones"]

    A --> B --> C
    C <-->|When needed| X
    C --> D --> E
    E -->|Pass| F
    E -->|Fail| C
    F -->|Corrections| D
    F -->|Accepted| G
    G --> H
    H -->|Outcome not met| B
    H -->|Accepted| I

    classDef human fill:#b78b42,stroke:#dfb76d,color:#fff
    classDef review fill:#225744,stroke:#65ac91,color:#fff
    classDef leader fill:#173c59,stroke:#529ac3,color:#fff

    class A,I human
    class E,F review
    class B,C,X,G,H leader
```

The CTO translates the requested outcome into a brief, defining what needs to be achieved, the scope, the budget and the Definition of Done.

Before assigning the implementation, the Team Lead challenges the proposed work:

- Does it actually need to exist?
- Does it need to exist now?
- Are we solving the root problem?
- Is this the right place in the architecture?
- Can we extend something that already exists?
- Is there a simpler way to achieve the same outcome?
- What would choosing the wrong approach cost us?

The Architect is consulted when deeper technical judgment is needed.

Workers implement the work in isolated Git worktrees, test their changes and submit pull requests. A fresh reviewer independently evaluates each implementation.

The Team Lead owns engineering acceptance and integration. The CTO owns product acceptance. Production releases are subject to separately defined authority and requirements.

A successfully merged pull request does not necessarily mean that we have delivered something valuable.

## Independent review

One of the things I find particularly important is that a review should not begin by examining the implementation line by line.

A reviewer can spend a significant amount of time improving an implementation that should never have existed in the first place.

For that reason, ATRIO divides the review into two stages.

### Stage 1: Value and placement

Does the implementation serve the intended outcome? Is it necessary? Does it belong in this module? Was there a better approach?

If the implementation fails this stage, the review stops.

This is also why the Team Lead is expected to apply the same reasoning before implementation begins. Discovering that we are building the wrong thing is considerably cheaper before we build it.

### Stage 2: Engineering quality

The implementation is evaluated in the following order:

| Priority | Quality          | Question                                                     |
| -------- | ---------------- | ------------------------------------------------------------ |
| 1        | Correct          | Does it behave correctly, including edge cases?              |
| 2        | Safe             | Does it protect users, data and the system?                  |
| 3        | Holds under load | Does it remain reliable under expected operating conditions? |
| 4        | Tested           | Is there meaningful evidence that it works?                  |
| 5        | Fast             | Does it meet the actual performance requirements?            |
| 6        | Lean             | Is there unnecessary code, duplication or complexity?        |

For high-assurance work, the reviewer must also produce evidence independent of the implementation itself, such as tests derived directly from requirements, negative tests or independently reproduced results.

Using different models can provide useful diversity in reasoning, but two models agreeing with each other does not establish that either is correct.

Review results are tied to the commits they examined. Blocking findings must be resolved or individually waived by the appropriate authority before integration, where the standard permits such waivers.

## Engineering philosophy

AI makes generating code incredibly easy. Unfortunately, this also makes generating unnecessary code incredibly easy.

I want the organisation to favour existing functionality, simple solutions, root-cause fixes and clear architectural boundaries.

When implementing a change, the worker follows a simple order of preference:

1. Determine whether the functionality actually needs to exist.
2. Reuse what is already in the codebase.
3. Use the standard library or the underlying platform.
4. Use an existing dependency where appropriate.
5. Otherwise, write the least amount of new code that fully solves the problem.

I want agents to question requirements when they do not understand the value behind them, rather than introducing abstractions, dependencies and additional capabilities just because they can.

At the same time, simplicity must never come at the expense of correctness, security, data integrity, accessibility or actual product requirements.

Sometimes the right engineering decision is to write more code. Sometimes it is to delete code. Sometimes it is to build nothing at all.

## Persistence and context management

Persistence is one of the central ideas behind ATRIO.

The more a role works with a project, the more it learns about its architecture, decisions, limitations and history. That accumulated understanding is valuable, but it cannot depend entirely on a conversation window.

Individual agent sessions have finite context. The organisation should be able to continue operating beyond those limits.

### The context lifecycle

The [`/compaction-roleopt`](skills/compaction-roleopt/SKILL.md) skill configures a controlled handover and recovery mechanism for the three persistent leadership roles.

The objective is to preserve continuity without requiring the CEO to repeatedly close windows, reconstruct context or initialise replacement sessions.

```mermaid
flowchart TD
    A["Role active<br/>Context accumulates"]
    B["55% context utilisation<br/>Avoid starting another long operation"]
    C["60% context utilisation<br/>Prepare controlled handover"]
    D["~65% context utilisation<br/>Automatic compaction"]
    E["Reboot the same role<br/>Within the existing session"]
    F["Reconcile state with project reality"]
    G["Check in and resume responsibilities"]

    A --> B --> C --> D --> E --> F --> G
    G --> A

    S[("Durable role state<br/>Decisions, tasks, messages, lessons")]
    R[("Project reality<br/>Git, PRs, CI, board")]

    C -->|Preserve| S
    S -->|Restore| F
    R -->|Verify| F

    classDef active fill:#173c59,stroke:#529ac3,color:#fff
    classDef warning fill:#775a26,stroke:#d5af62,color:#fff
    classDef compact fill:#713b42,stroke:#d17d82,color:#fff
    classDef durable fill:#225744,stroke:#65ac91,color:#fff

    class A,E,G active
    class B,C warning
    class D compact
    class S,R,F durable
```

### Context resets. Organisational knowledge persists.

Each leadership role periodically preserves its operational
state, undergoes context compaction, reconstructs its
understanding and resumes work within the same session.


<img width="1800" height="900" alt="ATRIO context lifecycle" src="https://github.com/user-attachments/assets/e3a34467-54de-418e-9e86-cc82d8419aae" />


The illustration is conceptual, not recorded telemetry.
Thresholds and recovery behaviour depend on the validated
harness configuration.
### What survives a handover?

Each persistent role maintains its own durable state file, including relevant:

- Decisions and their recorded locations.
- Work in progress and assigned agents.
- Pending communications and acknowledgements.
- Responsibilities and unresolved issues.
- Lessons and local operating procedures.
- Recovery information.

Runtime session ownership is maintained separately from institutional knowledge.

This distinction allows a role's accumulated knowledge to survive even when its underlying session needs to be replaced.

The surrounding harness is responsible for supporting the actual persistence behaviour. ATRIO does not assume that every agent environment provides the same guarantees.

See [Harness facts](docs/harness-facts.md) and [Seat files](docs/seat-files.md) for the technical details.

## Coordination and recovery

A persistent agentic organisation is, in practice, a distributed system whose participants are probabilistic reasoning engines.

Sessions can disappear. Messages can be delayed or duplicated. Reviews can become outdated. Multiple agents can operate on shared resources.

ATRIO treats these as engineering problems rather than problems that can always be solved by writing better prompts.

The standard defines mechanisms for:

| Concern                  | Approach                                              |
| ------------------------ | ----------------------------------------------------- |
| Role ownership           | Explicit session identity and seat generations.       |
| Concurrent state updates | Separate, single-writer role state files.             |
| Lost messages            | Durable records and acknowledgement mechanisms.       |
| Duplicate instructions   | Unique message identities and deduplication.          |
| Stale sessions           | Session-aware guards where available.                 |
| Interrupted work         | Recovery through actual repository and project state. |
| Outdated reviews         | Commit-bound review evidence and integration checks.  |
| Institutional learning   | Controlled updates to local procedures and lessons.   |

These mechanisms have different levels of enforcement depending on the installation and project configuration.

Lessons from previous work can improve local operating procedures. However, agents cannot independently relax the governing rules under which they operate.

The intention is for the organisation to become more capable over time without becoming increasingly complicated.

## Different work requires different assurance

Not every task deserves the same amount of process.

|              | Fast                             | Standard                        | High assurance                                                             |
| ------------ | -------------------------------- | ------------------------------- | -------------------------------------------------------------------------- |
| Typical work | Small, low-risk changes          | Features and ordinary bug fixes | Security, sensitive data, critical interfaces and consequential operations |
| Planning     | Short brief and challenge        | Normal TL planning              | Explicit risk and failure analysis                                         |
| Architecture | No consultation unless justified | Consult when required           | Consult before building                                                    |
| Verification | Targeted tests and required CI   | Normal project verification     | Additional independent evidence                                            |
| Review       | Short independent review         | Full two-stage review           | Stronger scrutiny and risk evaluation                                      |

Each class uses the same organisational structure.

The difference is the amount of planning, consultation, testing and independent verification required.

Mandatory project requirements apply to every class.

## Governance and authority

The organisation separates product authority, engineering authority and implementation responsibility.

| Decision                                       | Owner                                 |
| ---------------------------------------------- | ------------------------------------- |
| Strategic direction and governing rules        | CEO                                   |
| Roadmap, priorities and delegated budgets      | CTO                                   |
| Product acceptance                             | CTO                                   |
| Architectural consultation                     | Architect                             |
| Engineering decisions within an approved brief | Team Lead                             |
| Implementation                                 | Worker                                |
| Independent verification                       | Reviewer                              |
| Code integration                               | Team Lead                             |
| Production release                             | CEO or explicitly delegated authority |

The objective is to establish clear boundaries that do not depend entirely on an agent's willingness to follow instructions.

Where the harness supports it, restrictions are reinforced through tool-call guards, repository protections, path classification and integration controls.

The standard also establishes limits on autonomous learning. Agents can improve how they operate within their authority, but they cannot redefine that authority.

## The standard and its implementation

The canonical [ATRIO Standard](skills/atrio/STANDARD.md) defines the organisation, its authority, engineering process, governance and recovery mechanisms.

It separates three layers.

| Layer                | Responsibility                                                                                |
| -------------------- | --------------------------------------------------------------------------------------------- |
| Standard             | The organisation and its operating rules.                                                     |
| Installation profile | Available models, machine configuration and verified harness capabilities.                    |
| Project profile      | Architecture, technology stack, tests, CI, release process and project-specific requirements. |

This separation allows the same organisational methodology to be applied to different software projects without duplicating or redefining its governing rules.

Claude Code is the first reference implementation.

The methodology itself is not intended to depend on a particular model or provider. However, a compatible agent environment must provide the necessary capabilities, including:

- Persistent sessions and context compaction.
- Lifecycle hooks and tool-call controls.
- Identifiable sessions and sub-agents.
- Explicit model and tool selection.
- Communication between sessions, including the ability to wake idle receivers.

Different environments may provide different levels of enforcement and reliability. These differences should be documented rather than hidden behind a common interface.

## Repository structure

```text
atrio/
├── README.md
├── LICENSE
├── NOTICE
├── CLAUDE.md
├── install.py
├── install.ps1
│
├── skills/
│   ├── atrio/
│   │   ├── SKILL.md
│   │   ├── STANDARD.md
│   │   └── LOCAL.example.md
│   │
│   └── compaction-roleopt/
│       ├── SKILL.md
│       ├── roleopt_gauge.py
│       └── test_*.py
│
├── tools/
├── docs/
├── .claude/
└── board/
```

The standard defines how the organisation should operate.

The two skills establish and maintain it.

The supporting implementation provides the practical mechanisms: the context gauge beside its skill, and the guards and their path rules under `tools/`. The tests and the technical documentation under `docs/` help establish what can actually be relied upon.

The `.claude` and `board` directories also reflect the organisation used to develop ATRIO itself.

## What success looks like

My objective with ATRIO is to maximise sustained product value per unit of human attention, time and money, without compromising correctness, security or maintainability.

The standard begins with a small set of operational measurements:

- Cost per accepted deliverable.
- Lead time from brief to accepted capability.
- Review rounds per merged pull request.
- Operational CEO interventions.

As the project develops, additional measurements may include engineering rework, escaped defects and coordination overhead.

I am not particularly interested in how many agents are running, how many lines of code they generate or how many pull requests they open.

I also do not consider every human interaction to be overhead. Time spent understanding a technical concept, exploring a new idea or challenging an important decision can be some of the most valuable time spent on a project.

The objective is not to remove the human from software engineering. It is to make human involvement more meaningful.

## ATRIO is built with ATRIO

This repository is itself being developed using the ATRIO methodology.

Its CTO, Architect, Team Lead, workers and reviewers operate according to the same standard that the project offers to others.

This allows the project to serve as a practical testing ground for its own ideas, including persistent leadership, delegated execution, independent verification, controlled handovers and institutional learning.

When the organisation encounters a problem while developing ATRIO, that experience can inform future improvements.

I believe this is important. An operating model for engineering organisations should be challenged through actual engineering work, not only through theoretical discussion.

## Known limitations

ATRIO is an experimental engineering project.

There are several important limitations to understand before adopting it.

### Security boundaries

The reference implementation's guards are intended to prevent unwanted agent behaviour and operational mistakes.

They are not a sandbox or a security boundary against a determined agent.

Depending on the environment, agents may share an operating-system identity, Git credentials and access to powerful shell commands.

Do not treat role separation alone as security isolation. Sensitive environments require appropriate independent security controls.

### Persistence

The organisation is designed to survive context compaction and recover from interruptions, but this does not establish guaranteed uninterrupted operation.

Successful recovery depends on the harness, installed hooks, durable state and the circumstances of an interruption.

### Spending

The standard defines delegated budgets, spending measurements, escalation and stopping conditions.

The current interactive reference environment does not provide a mechanically enforced spending ceiling.

A budget policy should not be mistaken for a hard financial limit.

### Model and harness compatibility

The reference implementation relies on particular Claude Code behaviours.

These behaviours can change between versions. Compatibility assumptions must be revalidated after relevant upgrades.

Verified observations and unresolved questions are maintained in [Harness facts](docs/harness-facts.md).

### Installation and platform support

The installer runs on Windows and on Linux. Windows 11 is the only platform with full tests and real use. On Linux in WSL, the installer and its tests pass, but no role has been run there. macOS is untested.

The installation profile is created from an example and still has to be completed by hand. A fully guided first-time installation and broader platform support remain areas for improvement.

Other operating systems and agent environments should not be considered supported until their installation and runtime behaviours have been verified.

### Empirical validation

ATRIO originated from practical experimentation, but its effectiveness, economics and reliability require further measurement and independent validation.

I do not currently claim that it is universally faster, cheaper or more reliable than alternative agentic development approaches.

## Project status and roadmap

Version 2.3 of the operating standard is the current baseline.

The organisational philosophy is established. My intention is to evolve it based on practical experience and observed failures rather than continuously adding rules for hypothetical problems.

### Available

- [x] Canonical ATRIO operating standard.
- [x] `/atrio` organisation setup and audit skill.
- [x] `/compaction-roleopt` lifecycle management skill.
- [x] Context gauge implementation and tests.
- [x] Tool-call guards for roles and sub-agents, with their tests.
- [x] Installer for Windows and Linux: links the skills, creates the installation profile and uninstalls.
- [x] Migration from a CEO-Trio installation.
- [x] Harness behaviour documentation.
- [x] Session ownership and seat documentation.
- [x] Adoption, migration and architecture documentation.

### Next

- [ ] Simplify first-time installation and profile configuration.
- [ ] Validate the complete installation process in a clean environment.
- [ ] Strengthen and verify applicable enforcement mechanisms.
- [ ] Expand end-to-end persistence and recovery testing.
- [ ] Provide a reproducible demonstration project.
- [ ] Publish operational measurements and real-world case studies.
- [ ] Learn from independent adoption and community feedback.
- [ ] Evaluate additional operating systems and agent environments.

The presence of an implementation or test suite does not mean every relevant capability has been independently verified.

## Contributing

I would genuinely like to hear from people who are experimenting with similar approaches, facing similar problems or have an entirely different perspective.

I am particularly interested in experiences from long-lived software projects, where the challenges of architectural integrity, continuity, ownership and maintainability become increasingly apparent.

Areas where contributions would be particularly valuable include:

- Installation and adoption experience.
- Reliability and recovery.
- Agent coordination failure scenarios.
- Independent verification.
- Governance and enforcement.
- Model allocation and economics.
- Reducing unnecessary process.
- Measurable results from real software projects.

Criticism is welcome. I would rather discover a fundamental problem with the model than continue developing it around a flawed assumption.

If you try ATRIO, I would love to hear what worked, what failed and what you would do differently.

You can open an [issue](https://github.com/ori-atary/atrio/issues) or submit a pull request.

## A final thought

We have been given a technology that significantly expands what an individual can achieve. I believe it is our responsibility to figure out how to use that power wisely.

I want to build things that matter to me, understand the important decisions behind them, influence their development and remain accountable for what I create.

ATRIO is my attempt to do that at a scale that would have been difficult to imagine only a few years ago.

## Author

[Ori Atary](https://github.com/ori-atary)

Creator and maintainer of ATRIO.

## License

ATRIO is licensed under the [Apache License 2.0](LICENSE).

See [NOTICE](NOTICE) for third-party attribution.
