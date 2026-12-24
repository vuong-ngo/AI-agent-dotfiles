# Code Smells: Signals and Cautions

A code smell is a surface signal that code may be harder to understand or change than it needs to be. It is not proof of a defect and not a mandate to refactor. Investigate the actual cost in this codebase before acting.

## How to use smells

- Confirm the smell hurts something real: change amplification, comprehension time, test difficulty, defect history, or onboarding cost.
- Add context: how often is this code changed, how critical is it, how well is it tested, and will it need to change soon?
- Refactor only what the requested work or ongoing maintenance justifies. Record the rest as follow-up instead of expanding scope.
- Some smells are deliberate: an adapter, facade, simple switch, or data-transfer object can be the clearest design.
- Prefer smells with mechanical, well-tested fixes first (local naming, extraction, duplication in one module). Coupling and boundary smells usually need characterization tests and more careful steps.
- Do not treat a static-analysis count as a verdict. False positives are common, and a clean metric is not the goal.

## Smell catalog

### Duplication

- **Signals:** the same logic, validation, query, or constant appears in several places; a fix must be repeated in multiple locations; similar branches differ slightly.
- **Why it hurts:** a change can miss one copy; behavior drifts between copies; tests duplicate setup.
- **Caution:** similar-looking code is not always the same rule. Do not merge coincidental similarity or force an abstraction before the shared rule is clear. Prefer consolidating the part that changes together; keep thin, readable helpers instead of parameter-heavy "generic" functions.

### Long function

- **Signals:** many locals or branches; several levels of abstraction in one body; comments marking sections; nested loops and conditionals; difficulty naming the function without "and".
- **Why it hurts:** hard to follow, test, and reuse; changes touch unrelated concerns.
- **Caution:** extraction into many tiny one-use helpers can scatter logic and hurt locality. Extract cohesive steps with meaningful names and verify the intermediate code is clearer, not just shorter.

### Large class / divergent change

- **Signals:** many fields and methods; methods cluster around unrelated feature areas; one class changes for many different reasons; many imports from unrelated layers.
- **Why it hurts:** merge conflicts, unclear ownership, tests need heavy setup, changes ripple unpredictably.
- **Caution:** splitting by file size alone can fragment cohesive behavior. Split along real axes of change or data ownership, keep invariants intact, and watch serialization, equality, and public surface.

### Shotgun surgery

- **Signals:** one logical change requires small edits in many files; a new type or enum value requires touching scattered conditionals; configuration and logic duplicate the same list of cases.
- **Why it hurts:** easy to miss a site; change is slow and error-prone.
- **Caution:** sometimes separation is intended (migrations, translations, deployment config, adapters). Check recent real changes before consolidating, and do not merge layers or boundaries just to reduce file count.

### Long parameter list / data clumps

- **Signals:** many parameters; groups of values always passed together; boolean flag parameters selecting behavior; several optional parameters; callers pass the same tuple everywhere.
- **Why it hurts:** call sites are unreadable and error-prone (especially same-typed values), and the group usually belongs to one concept.
- **Caution:** a parameter object can hide requiredness or invite invalid combinations, and changing public or serialized signatures is a behavior change. Keep validation and error timing identical, and avoid bundling unrelated optional flags.

### Feature envy

- **Signals:** a method calls many accessors on another object and few of its own; logic about another object's data lives outside it; formatting or calculation repeated across clients.
- **Why it hurts:** the data owner cannot change its representation without breaking distant code; behavior is scattered.
- **Caution:** layering and adapters intentionally translate another object's data. Check whether moving behavior would expose internals or increase coupling to a dependency; move only when the logic truly belongs with the data and tests cover it.

### Primitive obsession

- **Signals:** domain concepts represented as raw strings or numbers everywhere (money, IDs, units, dates, status codes); validation repeated at call sites; mixed units; booleans and magic strings for domain state.
- **Why it hurts:** invalid values propagate, units are confused, validation and formatting duplicate, signatures are easy to misread.
- **Caution:** wrapper types add parsing, serialization, equality, and interoperability work at boundaries. Do not over-model every local variable; introduce small value objects where invariants or repeated rules justify them, and preserve external formats.

### Inappropriate intimacy

- **Signals:** classes reach into each other's private or internal state; bidirectional references with coordinated updates; one class knows the other's data layout; tests need friends to access internals.
- **Why it hurts:** changes break multiple classes; invariants are enforced in several places; hard to test in isolation.
- **Caution:** separating tangled objects requires moving behavior together with the data and pinning invariants first. Do not just add getters or split fields while leaving coupled update logic behind.

### Message chains

- **Signals:** long navigation such as `a.getB().getC().getD()`; repeated chains walking object graphs; callers depending on nested structure.
- **Why it hurts:** brittle to layout changes; violates tell-don't-ask style; duplicates navigation logic.
- **Caution:** hiding chains behind many delegating methods can create middle men. Decide whether the object is an owned data structure or a collaborator with behavior; do not remove a useful boundary to make a chain shorter.

### Middle man

- **Signals:** a class or function mostly forwards calls; most methods are one-line delegations; wrapper adds no policy, translation, or narrowing.
- **Why it hurts:** extra indirection to read through; every change touches more layers.
- **Caution:** facades, adapters, and interfaces exist for boundaries and testing and are often worth their cost. Remove middle men only where they add no isolation, translation, or ownership value.

### Speculative generality

- **Signals:** unused parameters, hooks, subclassing points, flags, or factories; abstractions with one caller and no near-term second use; comments like "in case we need..."
- **Why it hurts:** unused code must still be read, tested, and maintained; wrong guesses add constraints.
- **Caution:** check for external consumers, library users, or documented extension points before deleting. Public interfaces and persisted configuration cannot be removed as casually as internal dead code.

### Temporary field

- **Signals:** fields used only in some operations or paths; objects that are valid only after a setup call; nullable fields meaningful in only one branch; many `None` checks.
- **Why it hurts:** invalid states are representable; tests set hidden preconditions; logic is harder to follow.
- **Caution:** fields may exist to accommodate serialization, ORM mapping, or framework injection. Extract a smaller object or use explicit parameters where possible without breaking mapping or public API.

### Repeated type switches

- **Signals:** the same tag or type test appears in several methods; adding a variant means editing many switches; behavior scattered across conditionals on the same type code.
- **Why it hurts:** shotgun surgery and missed cases; inconsistent behavior between operations.
- **Caution:** a single simple conditional is often clearer than a class hierarchy. Use polymorphism only when behavior varies by type and switches repeat; preserve unknown-value errors and construction from persisted or external data.

### Comments as deodorant

- **Signals:** comments explaining what a complicated block does step by step; commented-out code; comments contradicting the code; tickets instead of names.
- **Why it hurts:** unclear code with explanatory comments is still hard to change; stale comments mislead.
- **Caution:** comments explaining *why*, invariants, or external constraints are valuable. Keep those and improve the code's names or structure for the *what*; do not delete comments without understanding their reason.

### Refused bequest

- **Signals:** a subclass throws or ignores inherited methods; overrides become no-ops; subclasses use only part of a parent's contract; base-class methods check concrete type.
- **Why it hurts:** callers cannot rely on the base contract; surprising runtime failures.
- **Caution:** inheritance may exist to satisfy an external framework or polymorphic interface. Replace with composition or a narrower interface only in small steps, keeping consumers and serialization stable.

### Boolean flag parameters

- **Signals:** calls like `render(true, false)`; a parameter selects between two behavior paths inside the function; readers must look up the definition to understand a call.
- **Why it hurts:** unclear call sites and functions that do more than one job.
- **Caution:** not every boolean is a smell; internal helpers with named locals can be clearer left alone. If splitting, keep both paths' side effects and return behavior identical.

## Prioritizing candidates

- Rank by payoff: blocked work, frequent changes, repeated defects, difficult tests, and unclear high-risk logic.
- A high-churn hotspot with a small, mechanical smell usually beats a large, rarely touched class with several smells.
- If a smell cannot be tied to a concrete cost or upcoming change, leave it and record a follow-up.
- If fixing a smell requires changing observable behavior, stop: it is a feature, bug fix, or redesign, not this refactor.
