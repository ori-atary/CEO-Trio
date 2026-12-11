# Milestone: Public Adoption Readiness

The CEO's brief to the CTO, 2026-12-11, verbatim.

## Mission

CEO Trio has reached a sufficiently mature organisational design, and the canonical standard is now frozen.

Our next objective is to make CEO Trio a professional, accessible and independently adoptable open-source project.

I want an engineer who has never spoken to me, knows nothing about my machine or personal environment, and has never used CEO Trio before to be able to discover our GitHub repository, understand the idea, install it and establish a working Trio organisation within their own software project.

Use our own CEO Trio methodology to deliver this milestone.

As CTO, you own the outcome. Delegate the engineering work to the TL, consult the Architect where necessary, and obtain independent verification through our existing workflow.

Do not turn yourself into the implementation agent.

## 1. Preserve what we have established

The canonical standard and its five fundamental principles remain our foundation.

Do not reopen the organisational design, introduce additional permanent roles or expand the standard simply because we are preparing for public distribution.

Our current priorities are accessibility, reliability, portability, documentation and the actual adoption experience.

Apply the pre-implementation Stage 1 mindset to every proposed addition.

Prefer a small solution that works over an elaborate framework.

Where an actual contradiction or defect in the governing standard is discovered, bring it to me with a recommendation rather than modifying the standard independently.

## 2. Understand the existing repository

Begin by establishing the actual state of the repository, including:

- The current README.
- The canonical STANDARD.md.
- The `/trio` skill.
- The `/compaction-roleopt` skill.
- The context gauge and its tests.
- Role guards and enforcement mechanisms.
- The merge tool.
- Installation profiles.
- Existing setup mechanisms.
- Documentation and verified harness facts.
- Licence and third-party attribution.

Determine what is already implemented, what is partially implemented and what exists only as a documented intention.

Do not duplicate functionality that already exists.

Do not assume that a capability works simply because the standard or a skill describes it.

## 3. Review and correct the two entry-point skills

Our public reference implementation has two primary entry points:

- `/trio`: Establishing, auditing and governing a project's engineering organisation.
- `/compaction-roleopt`: Configuring the persistence and context handover lifecycle of its leadership roles.

Preserve this separation.

Investigate the following findings from an external review.

### 3.1. Authority of /trio

The `/trio` skill is the administrative entry point for establishing organisations and modifying governing files.

Its current description allows invocation through natural-language triggers.

Evaluate the use of `disable-model-invocation: true` or an equivalent mechanism supported by the installed Claude Code version.

Ordinary agents must not acquire governing authority merely by invoking an administrative skill.

Explicit skill invocation is a useful control, but it must not be misrepresented as authenticated human authorisation or a genuine security boundary.

Verify how governing authority is actually granted and how it is relinquished.

Preserve the CEO's authority over governing changes.

### 3.2. Installation profile

Both skills currently depend on a machine-specific LOCAL.md.

Ensure that a new user can establish their installation profile without knowing anything about my environment.

Provide a clean example or generated profile containing the required configuration, including:

- Supported model identifiers or model tiers.
- Python interpreter configuration.
- Context-window settings.
- Compaction thresholds.
- Launch commands.
- Harness capability requirements.
- Relevant platform-specific configuration.

Private values, machine paths and personal information must not become public defaults.

Avoid requiring users to understand every implementation detail before they can get started.

### 3.3. Read-only project discovery

The project-discovery sub-agent is described as read-only while also being instructed to write PROFILE.md.

Resolve the contradiction.

Either allow the single explicitly authorised profile output or have the parent session persist the discovery agent's result.

Preserve the intention that project discovery does not modify the project's implementation.

### 3.4. Gauge observability and failure handling

The existing gauge hook suppresses stderr and allows execution to continue when a hook command fails.

Determine whether failures are observable and whether a user could mistakenly believe that persistence or role protection is operational when it is not.

Preserve the development environment's ability to continue through noncritical hook failures where appropriate.

However, failures must be discoverable and accurately reported.

Do not introduce a logging framework unless one is genuinely required.

Distinguish between failures of context monitoring and failures of mechanisms that enforce authority.

### 3.5. Context configuration

Investigate the hardcoded usable-token count and assumptions about context capacity.

Values such as 967000 usable tokens and the reference autocompaction threshold must not silently become universal assumptions across models and environments.

Preserve the validated reference configuration:

- 55%: prepare to avoid starting another long operation.
- 60%: initiate the controlled handover.
- Approximately 65%: expected automatic compaction.

Derive or configure the relevant values from verified installation facts.

Ensure the gauge and actual harness use consistent definitions of context utilisation.

Do not claim compatibility with a model or context-window size that has not been validated.

### 3.6. Governance installation

Verify that `/trio` installs the actual mechanisms needed to support the generated configuration.

A configuration file describing a guard does not establish that the guard is active.

The same applies to merge protection, reviewer restrictions, governing-file protection, session identity and seat ownership.

The final setup report must distinguish:

- Installed and verified mechanisms.
- Installed but unverified mechanisms.
- Unavailable mechanisms.
- Behavioural policies without mechanical enforcement.

Preserve the standard's distinction between drift guards and security boundaries.

### 3.7. End-to-end persistence verification

Verify the entire in-place handover lifecycle rather than merely checking that individual hooks are installed.

Where practical, test:

- Context utilisation monitoring.
- Threshold warnings.
- Role-state preservation.
- PreCompact behaviour.
- Post-compaction boot.
- Recovery of responsibilities.
- Reconciliation against actual project state.
- Continuation of work already in progress.
- Pending messages and acknowledgements.
- Unexpected compaction before a planned handover.
- Missing, stale or invalid state.
- Hook failures.
- Role replacement and stale sessions.

Verify the assumptions about surviving sub-agents and automatic session continuation in the actual supported harness version.

Distinguish automated unit tests, simulated lifecycle tests and observed live behaviour.

Do not represent one as another.

## 4. Design the first-time installation experience

This is one of the most important parts of the milestone.

A new user should not need to inspect the source code, manually reconstruct my local configuration or understand the full organisational standard before installing CEO Trio.

Aim for a workflow approximately like:

1. Clone or obtain CEO Trio.
2. Run a simple, documented installation procedure.
3. Open Claude Code inside the target project.
4. Run `/trio`.
5. Review the generated organisation and setup report.
6. Open the three leadership sessions using the supplied launch commands.
7. Begin working with the CTO.

This is the intended user experience, not a prescription for particular installation commands.

Choose the simplest installation mechanism that fits the actual repository and Claude Code capabilities.

Consider a lightweight installer if it materially improves adoption. Prefer existing platform capabilities over building our own installation framework.

### Installation requirements

The installation process should:

- Clearly state its prerequisites.
- Validate dependencies before modifying configuration.
- Install the two entry-point skills and their required supporting files.
- Prepare or guide the creation of the installation profile.
- Preserve existing Claude Code settings, skills and hooks.
- Avoid silently overwriting conflicting installations.
- Be safe to run again.
- Report exactly what it changed.
- Explain how to update or remove CEO Trio.
- Keep machine-specific configuration outside version-controlled public files.

Document which operating systems and environments are actually supported.

Do not claim cross-platform compatibility based solely on theoretical portability.

If supporting Windows, Linux and macOS immediately introduces disproportionate complexity, establish a clear initial support boundary and document it.

## 5. Improve the repository's Getting Started experience

Update the README with a concise Getting Started section near the beginning of the document.

The README should serve two types of visitors:

- Engineers interested in our philosophy and organisational model.
- Engineers who want to install CEO Trio and try it immediately.

The second group should not need to read the entire philosophical introduction to find installation instructions.

Include a small navigation area near the top, with appropriate links to the actual repository files and sections.

Suggested navigation:

Getting Started | The Standard | Architecture | Persistence | Known Limitations

Use the actual paths in the repository.

The Getting Started section should explain:

- Prerequisites.
- Installation.
- Establishing a Trio in an existing project.
- Launching the three leadership sessions.
- Giving the CTO a first request.
- Auditing an existing organisation.
- Where to find troubleshooting and limitations.

Include real, verified, copyable commands.

Do not invent commands that the repository does not yet support.

Keep the main README concise. Move detailed platform-specific installation instructions and troubleshooting into dedicated documentation where appropriate.

## 6. Make the two entry points prominent

Introduce the two skills clearly in the README.

| Skill | Purpose |
| --- | --- |
| `/trio` | Establish, audit and maintain a project's engineering organisation. |
| `/compaction-roleopt` | Configure context monitoring, controlled handovers and in-place recovery. |

Explain that `/trio` normally configures `/compaction-roleopt` during setup.

A first-time user should understand that these are not simply two prompts to copy into a conversation.

They are the entry points to the reference implementation of a persistent engineering organisation.

Explain what `/trio` generates for a project, including the three leadership roles, their handover skills, worker and reviewer definitions, role state, and the applicable governance and context mechanisms.

Show what a normal interaction looks like after setup.

For example:

The human tells the CTO about a small feature request. The CTO establishes the intended outcome and delegates it to the TL. The TL coordinates implementation, review and integration. The CTO reports the accepted outcome to the human.

The important distinction is that the organisation is already established and familiar with the project.

## 7. Explain persistence visually

Persistence is one of CEO Trio's central differentiators.

The README currently explains the organisational hierarchy and the development workflow, but it should also explain how the organisation survives context exhaustion.

Add a dedicated section describing the context lifecycle.

A reader should understand that context compaction does not need to mean the end of an organisational role.

Use the following reference lifecycle:

```mermaid
flowchart TD
    A["Role active in its existing session"]
    B["55%: Prepare for handover"]
    C["60%: Preserve role state"]
    D["~65%: Context compaction"]
    E["Reboot the same role"]
    F["Reconcile state with project reality"]
    G["Check in and resume responsibilities"]

    A --> B --> C --> D --> E --> F --> G
    G --> A

    S[("Durable role state")]
    R[("Git, PRs, CI and project records")]

    C -->|Write| S
    S -->|Read| F
    R -->|Verify| F
```

You may improve this diagram for readability, but preserve its technical meaning.

I would also like a small conceptual graph showing repeated cycles of context accumulation and compaction over time, with the organisation's persistent state surviving those cycles.

If Mermaid provides a sufficiently clear result, use it. Otherwise, consider a lightweight SVG or another GitHub-compatible representation.

Do not introduce a graphical dependency or unnecessary tooling merely to render a diagram.

The visual must explicitly distinguish:

- Temporary conversational context.
- Durable organisational knowledge.
- Context handover.
- Compaction.
- Recovery in the same session.

Label the reference thresholds as configurable and dependent on the validated harness environment.

The graph is a conceptual illustration, not operational telemetry.

Do not imply that every compaction is guaranteed to complete successfully.

## 8. Preserve my voice in the README

The current README communicates my personal motivation for building CEO Trio. Preserve that.

I am concerned that humans are gradually losing ownership of their software projects, along with their critical thinking, engineering judgment and understanding of complex systems.

At the same time, I believe AI is a remarkable technology that we should embrace and learn to use effectively.

My objective is to build valuable things that reflect our intentions and influence, without spending unnecessary time and money on low-value work.

The README must continue to reflect that philosophy.

Writing requirements:

- Natural, direct English.
- First-person language where appropriate.
- No em dashes.
- Avoid generic AI-generated marketing language.
- Avoid excessive repetition, dramatic slogans and unnecessary rhetorical contrasts.
- Avoid unsupported claims about innovation, productivity or reliability.
- Be technically accurate without making the README a duplicate of STANDARD.md.
- Preserve the five fundamental principles.
- Preserve my authorship.

The reader should feel that this is an open-source project created by an engineer who genuinely cares about how humans and AI work together.

## 9. Prepare the public repository

Inspect the repository from the perspective of an external contributor.

Ensure that the necessary public materials exist and are coherent:

- README.
- Canonical standard.
- Entry-point skills.
- Supporting implementation.
- Installation configuration or examples.
- Tests.
- Verified harness capabilities and limitations.
- Licence.
- Required third-party attribution.
- Appropriate contribution guidance.

Verify the attribution obligations for material adapted from Ponytail or other third-party sources.

Ensure that the repository does not contain personal machine configuration, credentials, sensitive information, unrelated project data or private operational transcripts.

Inspect tracked files and relevant Git history for accidental disclosure. Escalate any consequential remediation rather than rewriting public history without approval.

Preserve the Apache 2.0 licence unless a genuine compatibility issue requires my decision.

Do not publish private material or perform an external release without the relevant authority.

## 10. Validate through a clean adoption scenario

The milestone is not complete when the documentation looks good.

It is complete when someone can follow it.

Establish a clean, isolated test environment that does not depend on my existing global skills, local installation profile or previously configured projects.

Use a small representative Git repository as the target project.

Attempt to follow the public instructions from beginning to end.

Verify that:

1. The prerequisites are understandable.
2. The installation procedure works.
3. Existing unrelated configuration is preserved.
4. `/trio` is discoverable.
5. The project-specific organisation is generated.
6. The three leadership roles can be launched.
7. The actual guard status is correctly reported.
8. The context gauge is installed and verified.
9. A representative low-risk request can progress through the normal workflow.
10. The documentation explains how to diagnose failures.

Where live model calls or harness requirements make complete validation unavailable, document exactly what was verified and what remains unverified.

Do not simulate success and report it as a real end-to-end result.

The independent reviewer should assess the adoption experience from the perspective of a new user, without relying on undocumented knowledge from the implementation agents.

## 11. Execution and reporting

Use the existing CEO Trio operating model.

The CTO owns the milestone and product acceptance. The TL owns engineering execution. The Architect is consulted on consequential design choices. Workers implement and fresh reviewers independently verify.

Before implementation, give me:

- Your verdict on the current repository's readiness.
- The proposed milestone outcome.
- A prioritised breakdown of the work.
- Estimated cost and major risks.
- Any decisions genuinely requiring my authority.

Proceed with work that is within delegated authority.

Bring governing changes, external publication decisions and other CEO-gated actions to me as defined by the standard.

Do not ask me to coordinate the roles, relay messages or perform routine QA.

At the end, give me a concise acceptance report covering:

- What a new user can now do.
- What was implemented.
- What was verified independently.
- Which environments are supported.
- Known limitations.
- Remaining blockers.
- The recommended publication decision.

## Definition of Done

A new engineer can discover CEO Trio, understand its purpose, install the supported reference implementation and establish a working persistent engineering organisation using documented instructions.

The repository accurately represents what is implemented, what is enforced and what remains experimental.

The README is personal, professional, technically credible and easy to navigate.

The persistence lifecycle is explained clearly through an appropriate visual.

The installation experience has been independently challenged and tested.

The canonical organisational philosophy remains intact.

The objective is not to make CEO Trio look mature.

The objective is to make it genuinely usable by someone other than its creator.
