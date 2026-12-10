# CEO Trio

An operating model for persistent agentic engineering organisations.

Created by [Ori Atary](https://github.com/ori-atary).

## Why I built this

Over the past few years, I have become increasingly fascinated by what AI allows us to achieve in software engineering. The ability to take an idea and turn it into a working product, sometimes within hours, is remarkable.

I believe we need to embrace this technology, learn how to work with it and adapt the way we engineer software.

But I also have some concerns about where we are heading.

I feel that, in many cases, we as humans are gradually losing our grip on the steering wheel of our own software projects. We delegate not only implementation, but also reasoning, problem-solving and technical decisions, sometimes without even noticing it.

We find ourselves approving implementations we do not fully understand, accepting architectural decisions we never really made, and building features simply because an agent suggested them.

I worry about what this means for our critical thinking, our ability to understand complex concepts and our development as engineers.

The fact that we can build something quickly does not mean it is worth building. AI gives us an incredible capacity to create, but that same capacity can produce unnecessary complexity, technical debt, expensive development cycles and products that deliver very little actual value.

I do not think the answer is to use AI less. I think we need to learn how to use it better.

To me, what matters is building valuable things that reflect our real intentions, judgment and influence. I want to be able to use the full power of AI without losing ownership of what I am creating.

This is what led me to develop CEO Trio.

## The idea

Instead of treating AI agents as individual tools that I constantly need to prompt, supervise and coordinate, I wanted to establish an engineering organisation that I could lead.

An organisation with clear responsibilities, accumulated knowledge, independent technical judgment and the ability to execute work without requiring my involvement in every operational detail.

I wanted to be able to approach my CTO with a product idea, a concern, a small feature request or even an incomplete thought, and have an engineering organisation already in place to take it forward.

I should remain responsible for the direction, the intentions and the meaningful decisions behind the product.

The organisation should be capable of handling the execution.

That is the idea behind CEO Trio.

## The organisation

CEO Trio consists of one human CEO, three persistent leadership agents, and workers and reviewers instantiated according to the work required.

```mermaid
flowchart TD
    CEO["CEO (Human)"]
    CTO["CTO"]
    ARCH["Architect"]
    TL["Team Lead"]
    W1["Worker"]
    W2["Worker"]
    W3["Worker"]
    R["Reviewer"]

    CEO <--> CTO
    CTO <--> TL
    CTO <-.-> ARCH
    ARCH <-.-> TL

    TL <--> W1
    TL <--> W2
    TL <--> W3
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

These are persistent roles. They remain established throughout the life of the project, rather than being created for every individual task.

Each role has its own context, responsibilities, authority and accumulated understanding of the project.

The workers and reviewers, on the other hand, are instantiated as needed.

The distinction is important. I am not trying to assemble a new team every time I have a request. I want to have a team that already knows the product and is ready to work.

## What guides the organisation

### Autonomous in execution, never in intent

The organisation should be capable of making decisions and executing work independently within its delegated authority.

However, the product's direction, strategic commitments and governing rules remain with the human.

Delegating implementation does not mean delegating ownership.

### The organisation is persistent; the process is proportional

A small feature request should not require an elaborate planning process just because multiple roles exist.

The CTO and Team Lead already understand the project. Sometimes a short brief is all that is needed.

More complex or consequential work deserves deeper planning, architectural consultation and verification.

The organisation stays the same. The amount of process changes according to the work.

### A policy is not a guarantee

Telling an agent not to do something is different from preventing it from doing it.

Where possible, important restrictions should be enforced through the surrounding development environment, permissions, repository protections and deterministic mechanisms.

Where they cannot be enforced, we should acknowledge that limitation.

### Reality wins

Agent sessions have limited context. They can lose information, compact their conversations or terminate unexpectedly.

The organisation should be able to recover from these events.

Decisions, responsibilities, work in progress and important knowledge must survive individual sessions.

When memory contradicts the actual code, repository history, CI results or other durable evidence, reality wins.

## How work flows

```mermaid
flowchart TD
    A["CEO: Intent"] --> B["CTO: Outcome and brief"]
    B --> C["Team Lead: Challenge and plan"]
    C <-.-> X["Architect: Consultation"]
    C --> D["Worker: Implementation and testing"]
    D --> E["Reviewer: Value and placement"]
    E -->|Pass| F["Reviewer: Engineering quality"]
    E -->|Fail| C
    F -->|Corrections| D
    F -->|Accepted| G["Team Lead: Integration"]
    G --> H["CTO: Product acceptance"]
    H --> I["CEO: Strategic visibility"]
```

The CTO translates the requested outcome into a brief, defining what needs to be achieved, the scope, the budget and the Definition of Done.

Before assigning the implementation, the Team Lead challenges the proposed work.

- Does it actually need to exist?
- Does it need to exist now?
- Are we solving the root problem?
- Is this the right place in the architecture?
- Can we extend something that already exists?
- Is there a simpler way to achieve the same outcome?

The Architect is consulted when deeper technical judgment is needed.

Workers then implement the work in isolated worktrees, test their changes and submit pull requests.

A fresh reviewer independently evaluates each implementation.

The Team Lead owns engineering acceptance and integration. The CTO owns product acceptance.

## Independent review

One of the things I find particularly important is that a review should not begin with the code itself.

A reviewer can spend a significant amount of time improving an implementation that should never have existed in the first place.

For that reason, CEO Trio divides the review into two stages.

### Stage 1: Value and placement

Does the implementation serve the intended outcome? Is it necessary? Does it belong in this module? Was there a better approach?

If the implementation fails this stage, there is little value in reviewing its individual lines of code.

### Stage 2: Engineering quality

The implementation is evaluated in the following order:

1. Correct
2. Safe
3. Holds under load
4. Tested
5. Fast
6. Lean

The author, reviewer and merger of a code change are separate roles.

For consequential work, verification should include evidence that is independent of the implementation itself, such as tests derived directly from requirements or independently reproduced results.

A review is not valuable simply because another AI model agreed with the first one.

## Engineering philosophy

AI makes generating code incredibly easy. Unfortunately, this also makes generating unnecessary code incredibly easy.

I want the organisation to favour existing functionality, simple solutions, root-cause fixes and clear architectural boundaries.

I want agents to question requirements when they do not understand the value behind them.

I do not want them to introduce abstractions, dependencies, options and additional capabilities just because they can.

At the same time, simplicity must never come at the expense of correctness, security, data integrity, accessibility or actual product requirements.

Sometimes the right engineering decision is to write more code. Sometimes it is to delete code. Sometimes it is to build nothing at all.

What matters is the outcome.

## Persistence and learning

Persistence is one of the central ideas behind CEO Trio.

The more a role works with a project, the more it learns about its architecture, decisions, limitations, conventions and history.

That accumulated understanding is valuable, but it cannot depend entirely on a conversation window.

CEO Trio uses structured handovers, durable role state, version-controlled knowledge and reconciliation against the actual state of the project.

When a role approaches its context limit, it preserves what matters, compacts its context and reconstructs its operational understanding.

Lessons from previous work can improve future operating procedures. However, agents are not authorised to independently change the governing rules under which they operate.

The intention is for the organisation to become more capable over time, without becoming increasingly complicated.

## Different work requires different assurance

| Execution class | Intended use |
| --- | --- |
| Fast | Small, well-understood and low-risk changes. |
| Standard | Ordinary features, bug fixes and engineering improvements. |
| High assurance | Security, sensitive data, critical interfaces, concurrency, destructive operations and other consequential changes. |

Each class uses the same organisational structure.

The difference is the amount of planning, consultation, testing and independent verification required.

Mandatory project requirements apply to every class.

## What success looks like

My objective with CEO Trio is to maximise sustained product value per unit of human attention, time and money, without compromising correctness, security or maintainability.

I am interested in measuring things such as:

- Cost per accepted deliverable.
- Time from intent to delivered capability.
- Engineering rework.
- Defects discovered after integration.
- Human time spent resolving operational issues.
- Coordination overhead.

I am not particularly interested in how many agents are running, how many lines of code they generate or how many pull requests they open.

I also do not consider every human interaction to be overhead.

Time spent thinking about a product, understanding an important technical concept, challenging a decision or exploring a new idea is valuable.

Time spent constantly correcting agents, relaying messages between them and managing their operational failures is what I want to reduce.

The objective is not to remove the human from software engineering. It is to make human involvement more meaningful.

## Project status

CEO Trio originated from my own experience developing software with persistent AI agents.

The operating model is evolving through practical use, and its first reference implementation is built around Claude Code.

I am publishing this project to share the methodology, learn from other engineers and explore how far this approach can be taken.

It is an experimental project. Its effectiveness, economics and reliability require further measurement and independent validation.

It is not a formally verified security framework, and I do not claim that its governance mechanisms can prevent every possible agent failure.

## Roadmap

- [ ] Publish the canonical CEO Trio standard.
- [ ] Publish the Claude Code reference implementation.
- [ ] Provide project setup tooling and role definitions.
- [ ] Document persistence and context handover mechanisms.
- [ ] Document governance mechanisms and their limitations.
- [ ] Provide a reproducible example project.
- [ ] Publish operational measurements and real-world case studies.
- [ ] Learn from independent adoption and community feedback.
- [ ] Explore other agent environments.

## Contributing

I would genuinely like to hear from people who are experimenting with similar approaches, facing similar problems or have an entirely different perspective.

I am particularly interested in experiences from long-lived software projects, where the challenges of architectural integrity, continuity, ownership and maintainability become increasingly apparent.

Criticism is welcome. I would rather discover a fundamental problem with the model than continue developing it around a flawed assumption.

If you try CEO Trio, I would love to hear what worked, what failed and what you would do differently.

## A final thought

I find this period in software engineering incredibly exciting.

We have been given a technology that significantly expands what an individual can achieve. I believe it is our responsibility to figure out how to use that power wisely.

I want to build things that matter to me, understand the important decisions behind them, and remain accountable for what I create.

CEO Trio is my attempt to do that at a scale that would have been difficult to imagine only a few years ago.

## Author

[Ori Atary](https://github.com/ori-atary)

Creator and maintainer of CEO Trio.

## License

[Apache License 2.0](LICENSE)
