<img width="200" height="200" alt="CEO-Trio_LOGO" src="https://github.com/user-attachments/assets/ea3526a0-48f6-416a-98f3-2a1ca159e996" />

# CEO Trio

An operating model for persistent agentic engineering organisations.

Created by [Ori Atary](https://github.com/ori-atary).

## Why I built this

I find this period in software engineering incredibly exciting. The ability to take an idea and turn it into a working product, sometimes within hours, is remarkable.

I believe we need to embrace AI, learn how to work with it and adapt the way we engineer software. But I also have some concerns about where we are heading.

I feel that, in many cases, we as humans are gradually losing our grip on the steering wheel of our own software projects. We delegate not only implementation, but also reasoning, problem-solving and technical decisions, sometimes without even noticing it.

We find ourselves approving implementations we do not fully understand, accepting architectural decisions we never really made, and building features simply because an agent suggested them.

I worry about what this means for our critical thinking, our ability to understand complex concepts and our development as engineers.

AI gives us an incredible capacity to create, but that same capacity can produce unnecessary complexity, technical debt, expensive development cycles and products that deliver very little actual value. The fact that we can build something quickly does not mean it is worth building.

I do not think the answer is to use AI less. I think we need to learn how to use it better.

To me, what matters is building valuable things that reflect our real intentions, judgment and influence. I want to benefit from the full power of AI while remaining connected to what I am creating, understanding the important decisions behind it and being able to challenge them.

This is what led me to develop CEO Trio.

## The idea

Instead of constantly prompting, supervising and coordinating individual AI agents, I wanted to establish an engineering organisation that I could lead.

I wanted to be able to approach my CTO with a product idea, a concern, a small feature request or even an incomplete thought, knowing that there was already an engineering organisation in place to take it forward.

The CTO knows the product and its priorities. The Architect knows its structure, conventions and technical history. The Team Lead knows what is being worked on and how to manage its execution.

They do not need to be assembled and introduced to the project every time I have a request.

For example, if I want to change a small aspect of the product's interface, I should be able to tell the CTO about it and continue with whatever else I am doing. The CTO can pass a short brief to the Team Lead, which manages the implementation, verification and integration.

If instead I want to reconsider a fundamental aspect of the product, I expect the CTO to engage with me, challenge my assumptions, consult the Architect and help me understand the alternatives before committing to a direction.

In both cases, the same organisation is already there.

## The organisation

CEO Trio consists of one human CEO, three persistent leadership agents, and workers and reviewers instantiated as needed.

```mermaid
flowchart TD
    CEO["CEO (Human)"]
    CTO["CTO"]
    ARCH["Architect"]
    TL["Team Lead"]
    W1["Worker"]
    W2["Worker"]
    R["Reviewer"]

    CEO <--> CTO
    CTO <--> TL
    CTO <-->|Consultation| ARCH
    ARCH <-->|Consultation| TL

    TL <--> W1
    TL <--> W2
    TL <--> R
```

| Role | Responsibility |
| --- | --- |
| CEO | Human intent, vision, strategy and governing authority. |
| CTO | Product direction, priorities, roadmap, scope, budgets and product acceptance. |
| Architect | Architectural integrity, technical knowledge, conventions and engineering consultation. |
| Team Lead | Planning, delegation, engineering decisions, coordination and integration. |
| Worker | Implementation and testing within an assigned scope. |
| Reviewer | Independent evaluation of the necessity, placement, quality and correctness of an implementation. |

The CTO, Architect and Team Lead form the trio.

These are persistent roles. Each has its own context, responsibilities, authority and accumulated understanding of the project. Workers and reviewers are instantiated according to the work required.

The CTO does not write code. The Architect advises rather than manages. The Team Lead owns engineering execution but does not implement or review its own work.

For code changes, the author, reviewer and merger are separate roles.

The distinction between persistent leadership and temporary execution is central to CEO Trio. I am not trying to assemble a new team every time I have a task. I want a team that already knows the product.

## Getting started

The Claude Code reference implementation is built around two skills.

| Skill | Purpose |
| --- | --- |
| `/trio` | Establish, audit and maintain a project's engineering organisation according to the CEO Trio standard. |
| `/compaction-roleopt` | Configure the in-place context handover and recovery cycle of its persistent leadership roles. |

### Establishing an organisation

Once CEO Trio is installed and configured, open Claude Code from the root of the project you want to work on and run:

```
/trio
```

If the project does not have an existing Trio, the skill studies its architecture, technology stack, development conventions, tests, CI and release process.

It then generates a project-specific organisation, including:

- CTO, Architect and Team Lead skills.
- Context handover skills for each persistent role.
- Worker and reviewer sub-agent definitions.
- Role permissions and guard configuration.
- Persistent role state files.
- Context monitoring and compaction configuration.

The generated configuration is independently reviewed against the canonical standard.

At the end of the setup, you receive three launch commands, one for each persistent leadership role, together with a report of which governance mechanisms have been installed and verified.

### Working with the organisation

Open the three leadership sessions and initialise their respective roles.

From that point, your primary interface with the organisation is the CTO.

You can discuss product ideas, request features, challenge architectural decisions, review progress and establish priorities without manually coordinating the underlying workers.

The CTO delegates execution to the Team Lead, which manages implementation, independent review and integration.

The Architect provides technical consultation when needed.

### Keeping the organisation alive

Individual AI sessions have finite context windows. Long-lived engineering projects do not.

The `/compaction-roleopt` skill configures a controlled handover cycle for the three leadership roles.

In the reference configuration:

- At 55% context utilisation, the role is advised not to begin another long operation.
- At 60%, it prepares an in-place handover, preserving decisions, responsibilities, pending work and lessons.
- Near 65%, Claude Code compacts its context.
- The role then reconstructs its operational state from durable project records and resumes its responsibilities in the same session.

These thresholds depend on the model and harness configuration. The underlying runtime behaviour must be verified against the installed Claude Code version.

The intention is to preserve the organisation across context compactions without requiring the CEO to manually manage its sessions.

### Auditing an existing organisation

Running `/trio` again on an existing Trio initiates an audit.

The skill identifies deviations from the current standard, presents its findings and waits for the CEO's approval before applying corrections.

This provides an upgrade path for existing organisations as the standard evolves.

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

Decisions, responsibilities, work in progress and important knowledge should survive individual sessions. When memory contradicts the actual code, repository history, CI results or other durable evidence, reality wins.

### 5. Human involvement should become more meaningful, not merely smaller

Reducing human intervention is not the same as improving human involvement.

I want to spend less time coordinating agents and correcting their operational mistakes, and more time thinking about the product, understanding important technical concepts and making meaningful decisions.

The organisation should preserve the human's ability to understand, challenge and influence consequential product and engineering decisions.

When the CTO presents an important recommendation, it should explain the underlying reasoning, alternatives, trade-offs and uncertainties. I should understand enough to challenge it, and I expect it to challenge me when my assumptions are questionable.

Having the authority to approve a decision is not enough if we no longer understand what we are approving.

## How work flows

```mermaid
flowchart TD
    A["CEO: Intent"] --> B["CTO: Outcome and brief"]
    B --> C["Team Lead: Challenge and plan"]
    C <-->|When needed| X["Architect: Consultation"]
    C --> D["Worker: Implementation and testing"]
    D --> E["Reviewer: Value and placement"]
    E -->|Pass| F["Reviewer: Engineering quality"]
    E -->|Fail| C
    F -->|Corrections| D
    F -->|Accepted| G["Team Lead: CI and integration"]
    G --> H["CTO: Product acceptance"]
    H --> I["CEO: Strategic visibility"]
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

Workers implement the work in isolated worktrees, test their changes and submit pull requests. A fresh reviewer independently evaluates each implementation.

The Team Lead owns engineering acceptance and integration. The CTO owns product acceptance. Production releases are subject to separately defined authority and requirements.

A successfully merged pull request does not necessarily mean that we have delivered something valuable.

## Independent review

One of the things I find particularly important is that a review should not begin by examining the implementation line by line.

A reviewer can spend a significant amount of time improving an implementation that should never have existed in the first place.

For that reason, CEO Trio divides the review into two stages.

### Stage 1: Value and placement

Does the implementation serve the intended outcome? Is it necessary? Does it belong in this module? Was there a better approach?

If the implementation fails this stage, there is little value in reviewing its individual lines of code.

This is also why the Team Lead is expected to apply the same reasoning before implementation begins. Discovering that we are building the wrong thing is considerably cheaper before we build it.

### Stage 2: Engineering quality

The implementation is evaluated in the following order:

1. Correct
2. Safe
3. Holds under load
4. Tested
5. Fast
6. Lean

For high-assurance work, the reviewer must also produce evidence independent of the implementation itself, such as tests derived directly from requirements, negative tests or independently reproduced results.

Using different models can provide useful diversity in reasoning, but two models agreeing with each other does not establish that either is correct.

Review results are tied to the commits they examined. Blocking findings must be resolved or individually accepted by the appropriate risk owner before integration.

## Engineering philosophy

AI makes generating code incredibly easy. Unfortunately, this also makes generating unnecessary code incredibly easy.

I want the organisation to favour existing functionality, simple solutions, root-cause fixes and clear architectural boundaries. I want agents to question requirements when they do not understand the value behind them, rather than introducing abstractions, dependencies and additional capabilities just because they can.

At the same time, simplicity must never come at the expense of correctness, security, data integrity, accessibility or actual product requirements.

Sometimes the right engineering decision is to write more code. Sometimes it is to delete code. Sometimes it is to build nothing at all.

## Persistence, recovery and learning

The more a role works with a project, the more it learns about its architecture, decisions, limitations and history.

That accumulated understanding is valuable, but it cannot depend entirely on a conversation window.

CEO Trio is designed around structured handovers, durable role state and version-controlled knowledge. When a role approaches its context limit, it preserves the information needed to continue its work, compacts its context and reconstructs its understanding of the project.

The organisation also accounts for practical problems that arise when multiple persistent agents work together:

- Interrupted sessions and work in progress.
- Role replacement and ownership.
- Lost or duplicated messages.
- Concurrent work and shared resources.
- Outdated reviews and integration conflicts.

These are treated as engineering problems, rather than problems that can always be solved by writing better prompts.

Lessons from previous work can improve local operating procedures. However, agents cannot independently relax the governing rules under which they operate.

The intention is for the organisation to become more capable over time without becoming increasingly complicated.

## Different work requires different assurance

| Execution class | Intended use |
| --- | --- |
| Fast | Small, well-understood and low-risk changes. |
| Standard | Ordinary features, bug fixes and engineering improvements. |
| High assurance | Security, sensitive data, critical interfaces, concurrency, destructive operations and other consequential changes. |

Each class uses the same organisational structure.

The difference is the amount of planning, consultation, testing and independent verification required.

Mandatory project requirements apply to every class.

## The standard and its implementation

The CEO Trio standard defines the organisation, its authority, engineering process, governance and recovery mechanisms.

It separates three layers:

| Layer | Responsibility |
| --- | --- |
| Standard | The organisation and its operating rules. |
| Installation profile | Available models, machine configuration and verified harness capabilities. |
| Project profile | Architecture, technology stack, tests, CI, release process and project-specific requirements. |

Claude Code is the first reference implementation.

The methodology itself is not intended to depend on a particular model or provider. However, a compatible agent environment must provide the necessary capabilities, including persistent sessions, context compaction, identifiable agents, tool-call controls, sub-agents and communication between sessions.

Different environments may provide different levels of enforcement and reliability. These differences should be documented rather than hidden behind a common interface.

## What success looks like

My objective with CEO Trio is to maximise sustained product value per unit of human attention, time and money, without compromising correctness, security or maintainability.

I am interested in measuring:

- Cost per accepted deliverable.
- Time from intent to delivered capability.
- Engineering rework and review rounds.
- Defects discovered after integration.
- Operational human intervention.
- Coordination overhead.

I am not particularly interested in how many agents are running, how many lines of code they generate or how many pull requests they open.

I also do not consider every human interaction to be overhead. Time spent understanding a technical concept, exploring a new idea or challenging an important decision can be some of the most valuable time spent on a project.

The objective is not to remove the human from software engineering. It is to make human involvement more meaningful.

## Project status

CEO Trio originated from my own experience developing software with persistent AI agents.

Version 2.1 of the operating standard is the current baseline. I intend to evolve it based on practical experience and observed failures rather than continuously adding rules for hypothetical problems.

The project is experimental. Its effectiveness, economics and reliability require further measurement and independent validation.

The governance mechanisms are designed to reduce operational mistakes and unwanted agent behaviour. They do not constitute formally verified security isolation.

I am publishing this project to share the methodology, learn from other engineers and explore how far this approach can be taken.

## Roadmap

- [ ] Publish the canonical CEO Trio standard.
- [ ] Publish the Claude Code reference implementation.
- [ ] Provide project setup tooling and role definitions.
- [ ] Document harness requirements, persistence and governance mechanisms.
- [ ] Provide a reproducible example project.
- [ ] Publish operational measurements and real-world case studies.
- [ ] Learn from independent adoption and community feedback.
- [ ] Explore compatibility with other agent environments.

## Contributing

I would genuinely like to hear from people who are experimenting with similar approaches, facing similar problems or have an entirely different perspective.

I am particularly interested in experiences from long-lived software projects, where the challenges of architectural integrity, continuity, ownership and maintainability become increasingly apparent.

Criticism is welcome. I would rather discover a fundamental problem with the model than continue developing it around a flawed assumption.

If you try CEO Trio, I would love to hear what worked, what failed and what you would do differently.

## A final thought

We have been given a technology that significantly expands what an individual can achieve. I believe it is our responsibility to figure out how to use that power wisely.

I want to build things that matter to me, understand the important decisions behind them, influence their development and remain accountable for what I create.

CEO Trio is my attempt to do that at a scale that would have been difficult to imagine only a few years ago.

## Author

[Ori Atary](https://github.com/ori-atary)

Creator and maintainer of CEO Trio.

## License

[Apache License 2.0](LICENSE)
