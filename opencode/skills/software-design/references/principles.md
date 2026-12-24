# Design principles

Principles are heuristics, not laws. For each one, name the force it balances
and the cost of applying it too literally. A principle that cannot be tied to
a concrete requirement or observed pain is decoration.

## Coupling and cohesion

- **Cohesion** is how strongly the parts of one module belong together. Aim
  for a module with one clear purpose and one reason to change.
- **Coupling** is how much changing one module forces changes in another.
  Prefer few, narrow, explicit, and stable interfaces.
- Coupling is not binary. Roughly, from looser to tighter:
  - data coupling: passing only the values needed;
  - stamp coupling: passing a whole record when only part is needed;
  - control coupling: passing flags that steer another module's internals;
  - temporal coupling: callers must invoke things in a hidden order;
  - implementation coupling: callers depend on internals or concrete types.
- Useful test: "If I change this detail, what else must change, and how many
  places must know?" If the answer is "many", the boundary is in the wrong
  place.
- Group things that change together and separate things that change at
  different rates or for different reasons.

## Boundaries and dependency direction

- A boundary is a decision about what stays hidden. Draw it where
  responsibilities, rates of change, or ownership differ.
- Make the policy-rich, stable core independent of volatile details such as
  UI, transport, storage, and third-party SDKs. Volatile details depend on
  the core, not the reverse.
- **Dependency inversion**: a module defines the interface it needs; adapters
  implement it at the edge. This keeps test seams and replacement options.
- Keep dependencies acyclic at module and package level. A cycle between
  modules means they are really one module, or a piece is misplaced. Check
  with import graphs or architecture tests when available.
- Do not invert everything. A stable, well-understood dependency (standard
  library, core language types, a boring utility) usually does not need an
  interface in front of it.
- Every boundary adds a translation layer. Cross a boundary only where
  isolation pays for the mapping code.

## SOLID as heuristics

| Principle | Practice | Pitfall when over-applied |
| --- | --- | --- |
| Single responsibility | One reason to change per module or class; high cohesion. | Splitting into tiny classes where every change touches five files. |
| Open/closed | Add behavior through new implementations or data instead of editing stable code. | Speculative extension points for changes that never come. |
| Liskov substitution | Subtypes honor the same contract, invariants, and error behavior. | Inheritance that strengthens preconditions or throws unexpectedly. |
| Interface segregation | Small role interfaces tailored to their clients. | One interface per class, or interfaces that merely mirror implementations. |
| Dependency inversion | Depend on stable abstractions at the boundaries that vary. | An interface for every concrete class, even when there is one stable implementation. |

- SRP is about people and reasons to change, not "one function per class" or
  "one class per file".
- OCP is a result of good boundaries, not a goal by itself. Adding an
  interface at the moment a second variation appears is usually better than
  predicting the variation in advance.
- DIP pays off when the dependency is volatile, external, or hard to test.
  For a pure in-process helper, direct use is simpler.

## KISS, DRY, and YAGNI

- **KISS**: choose the simplest design that meets current requirements and
  known near-term constraints. Simple is not the same as naive: a simple
  design still handles errors, concurrency, and recovery when those are real
  requirements.
- **DRY**: every piece of knowledge should have one authoritative place.
  DRY is about duplicated knowledge and rules, not identical-looking lines.
  Two blocks that look alike today but change for different reasons are
  coincidental duplication; merging them creates a wrong abstraction.
- When in doubt, a little duplication is cheaper than the wrong abstraction:
  wait for the third occurrence with the same reason to change, then extract.
- **YAGNI**: do not build for speculative requirements. This does not excuse
  ignoring known constraints such as compliance, data loss, or migration
  cost; those are current requirements even if their deadline is later.
- Avoid configurable everything. Every option doubles the paths to test.

## Composition over inheritance

- Inheritance is for a true "is-a" relationship with a stable base contract
  and substitutable subclasses. Favor composition, delegation, and plain
  functions otherwise.
- Deep or multi-level hierarchies are fragile: a change in the base class
  silently changes every descendant. Prefer shallow hierarchies and narrow
  base classes.
- Reuse behavior by holding a collaborator or passing a function, not by
  inheriting from a utility. Mixins and traits help only while precedence and
  state rules stay simple.
- Use sealed or final classes by default where the language allows, and open
  them deliberately when extension is part of the contract.

## Error handling

- Distinguish expected failures (invalid input, not found, conflict, a
  timeout) from bugs and invariant violations. Expected failures are part of
  the API and should be represented explicitly; bugs should fail fast with
  enough context to diagnose.
- Fail fast on broken invariants inside a module; recover at the edges (UI,
  request handler, worker loop) where there is enough context to decide.
- Do not swallow errors or return silent defaults. Preserve the cause when
  wrapping an error, add what was being attempted, and avoid leaking secrets
  or personal data into messages.
- Handle errors where you can act on them. Centralize reporting, not
  recovery.
- Retry only transient failures, only for idempotent operations, with bounded
  attempts, backoff, and jitter. Never retry validation or authorization
  failures.
- Define a small error taxonomy per module (for example invalid input,
  conflict, not found, unavailable, internal) and map it consistently to
  transport errors at the boundary.
- Clean up resources on every path (finally, defer, context managers, try with
  resources). Partial failure should not leave shared state half-updated.

## Observability

- Design for diagnosability from the start: when this fails in production,
  what will you look at? If nothing distinguishes causes, add signals now.
- Logs: structured key-value records at boundaries and state transitions.
  Include a correlation or request ID, the operation, and the outcome. Never
  log passwords, tokens, secrets, or unnecessary personal data.
- Metrics: count requests, errors, and duration (the RED pattern for
  services), and utilization, saturation, and errors for resources (USE).
  Keep labels low-cardinality; high-cardinality values belong in logs or
  traces.
- Traces: propagate context across service and queue boundaries so one
  request can be followed end to end.
- Health and readiness signals should reflect what callers actually need, not
  just that the process is running.
- Measure first when tuning. A change without a baseline cannot be shown to
  help.

## Decision hygiene

- Prefer reversible decisions and postpone irreversible ones until you have
  more information, unless delay itself has a cost.
- Record assumptions with their consequences. An assumption that would
  invalidate the design should be written down and, where possible, tested.
- Optimize for change cost and clarity first; performance is a requirement
  only where you can name the target and measure it.
- When two options are close, choose the simpler, more conventional one and
  move on. Design time is not free.
