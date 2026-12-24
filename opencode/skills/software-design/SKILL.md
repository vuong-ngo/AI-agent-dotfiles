---
name: software-design
description: Make proportionate software design decisions before and while coding, evaluate tradeoffs, and record decisions in ADRs.
---

# Software design

Use this skill before writing non-trivial code, when a design is hard to
change, or when reviewing a proposed structure. The goal is a design that is
adequate for today's requirements, easy to evolve, and honest about its
tradeoffs.

Skip it for trivial, local changes. A renamed variable, a small bug fix, or a
one-file helper does not need an architecture discussion or an ADR. Scale the
effort to the blast radius: a one-day feature needs a few explicit choices,
while a shared component, a public contract, or a one-way-door decision needs
written alternatives and recorded consequences.

## 1. Clarify requirements and quality attributes

- State the user-visible outcome, the actors, and the constraints (deadline,
  budget, team skills, existing systems, compliance). Mark unknowns as
  assumptions to verify.
- Rank the quality attributes that actually shape the design: performance,
  reliability, security, maintainability, cost. Pick the two or three that
  drive decisions and say how you will recognize them (latency target,
  recovery expectation, threat model, change frequency, budget ceiling).
- Separate functional requirements from quality attributes. A design that
  satisfies the features but ignores the dominant attribute has failed.
- Look for existing conventions and prior art first; see `match-patterns`.

## 2. Identify boundaries, dependencies, and data flow

- Break the problem into modules by responsibility, rate of change, and
  ownership: cohesive inside, narrow and stable interfaces across.
- Draw the dependency direction: who calls whom, and what knows about what.
  Prefer dependencies that point toward stable, policy-rich code; remove
  cycles.
- Sketch the data flow end to end: inputs, ownership, transformations,
  persistence, outputs, and trust boundaries where data crosses privilege
  levels.
- Check whether a boundary is also an ownership boundary. A boundary that
  forces two teams to release together is not a real boundary.

Use [design principles](references/principles.md) for coupling, cohesion,
SOLID/KISS/DRY/YAGNI as heuristics, composition, error handling, and
observability.

## 3. Choose the simplest architecture or style that fits

- Choose from forces, not fashion. For each candidate style, ask what it buys
  here and what it costs to build, operate, and change.
- Default to the simplest shape that meets the requirements: usually a modular
  monolith over microservices, direct calls over messaging, a single writer
  over distributed coordination, and a familiar database over a custom store.
- Record the rejected alternative a reasonable reviewer would expect, and why
  it loses under the dominant quality attributes.

See [architecture styles](references/architecture-styles.md) for shape, fit,
costs, and when not to use each style.

## 4. Identify patterns only when they remove real duplication or instability

- Reach for a pattern only when you can name the concrete force it resolves:
  repeated construction logic, interchangeable algorithms, an external system
  that changes independently, or a variation point already observed twice.
- Prefer a plain function, module, data structure, or direct call when it is
  sufficient. A pattern that adds indirection without removing a named problem
  makes the code worse.
- Apply patterns locally. Do not let a pattern dictate the whole architecture
  or turn every value into a class hierarchy.

See [patterns and anti-patterns](references/patterns.md) for intent, tradeoffs,
and misuse warnings.

## 5. Document decisions with an ADR

- Write an ADR for material decisions: anything that fixes a public contract,
  chooses a dependency or data store, constrains future work, or will make a
  reviewer ask "why this way?".
- Keep one decision per ADR: context, drivers, at least two real options, the
  decision, consequences including costs, and follow-up. Do not rewrite
  history later; supersede the ADR with a new one.
- Store ADRs where the repository keeps design records (for example
  `docs/adr/` or `docs/decisions/`). Keep secrets, credentials, and personal
  data out of them.

Use this [ADR template](references/adr-template.md) for structure and a
worked example.

## 6. Review risks and evolution before building

- Walk the design against the [design review checklist](references/review-checklist.md):
  requirements fit, boundaries, failure modes, security, data, operability,
  testability, evolution, and over-engineering.
- Ask how the design changes under the most likely future change (ten times
  the data, a new client, a new region, a new team, a dependency outage), and
  whether that change stays local or becomes structural.
- Prefer reversible decisions. For irreversible or expensive-to-reverse
  choices, spend more effort now, validate with a small spike, and record the
  assumptions that would invalidate the choice.
- Decide what to measure or test to learn whether the design held up, and add
  follow-up items for what you deliberately defer.

## Output

Report the recommended design, the key tradeoffs and alternatives considered,
unresolved questions, the checks that will validate it, and any ADRs created
or proposed. Keep the summary short; put detail in the ADR and references.

## Boundaries and handoffs

- For library or version-specific facts, use `docs-research`; do not guess
  APIs, defaults, or behavior.
- For task sequencing, use `implementation-plan`; for schema work, use
  `database-design`; for reviewing existing changes, use `read-only-review`.
- Design notes and ADRs are proposals unless the user asked for
  implementation. Do not change production systems, data, or dependencies
  without approval.
