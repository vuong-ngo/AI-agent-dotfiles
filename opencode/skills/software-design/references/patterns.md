# Patterns and anti-patterns

A design pattern names a recurring solution to a recurring force. The name is
useful shorthand only when the force is present. Using a pattern without the
force adds indirection, files, and indirection cost with no benefit.

## How to decide

1. Name the concrete problem in one sentence (for example: "callers need
   different pricing rules without editing the checkout flow").
2. Check whether a plain function, parameter, module, or data structure is
   enough. It often is.
3. Choose the smallest pattern that removes the named problem. Prefer
   function-based or language-native forms (first-class functions, closures,
   records, modules) over class-heavy versions.
4. Write down the variation point and what stays stable. If you cannot, you
   probably do not need the pattern.
5. Revisit when the second or third variation appears; do not pre-build for
   variations you merely imagine.

In the entries below, "Misuse" lists the warning signs that the pattern is
being applied without a real force.

## Creational

**Factory function or Factory Method** — Intent: centralize object
construction and hide which concrete type is chosen. Tradeoff: one more layer
between caller and object; overuse hides dependencies. Misuse: a factory for
a single class with one constructor call, or factories that switch on types
just to satisfy a framework.

**Abstract Factory** — Intent: create families of related objects that must
match. Tradeoff: adding a new product to a family touches every factory.
Misuse: families that are not actually required to match, or when ordinary
dependency injection with separate constructors would do.

**Builder** — Intent: construct complex objects step by step, especially with
many optional parts or validation rules. Tradeoff: verbose API and duplicated
shape if mirroring every field of a plain record. Misuse: builders for small
objects with two or three fields; builders that allow invalid states past
validation.

**Singleton** — Intent: ensure one instance exists and provide a global access
point. Tradeoff: global mutable state, hidden dependencies, difficult test
isolation and parallelism. Misuse: using it as a convenient global variable or
service locator. Prefer creating one instance at the composition root and
passing it in; keep a single instance only where the resource truly is
process-wide (configuration, connection pool).

**Prototype** — Intent: create new objects by copying a configured instance.
Tradeoff: shallow versus deep copy subtleties; shared mutable state if copy
semantics are unclear. Misuse: replacing normal construction without a real
copying or snapshot need.

**Dependency injection** (technique, not GoF) — Intent: pass collaborators in
rather than constructing them inside. Tradeoff: more wiring; container magic
can hide the dependency graph. Misuse: a DI container or interface for every
class in a small codebase; service-locator lookups.

## Structural

**Adapter** — Intent: make an existing or third-party interface usable by
your code without changing either side. Tradeoff: an extra mapping layer and
data conversion code. Misuse: an adapter around your own unstable modules
instead of fixing the interface; adapters for trivial one-method calls where
a direct call is clear.

**Facade** — Intent: provide a simple entry point to a complex subsystem.
Tradeoff: can accumulate every feature and become a god object. Misuse:
wrapping each class in its own facade, or hiding capabilities callers
genuinely need.

**Decorator** — Intent: add behavior to individual objects by wrapping them
in the same interface. Tradeoff: many small wrappers, debugger stacks, and
ordering sensitivity. Misuse: when a single conditional or strategy function
is clearer; deeply nested wrappers that obscure cost and control flow.

**Composite** — Intent: treat individual objects and compositions of them
uniformly (trees). Tradeoff: hard-to-predict recursion, invariants across
parent and child. Misuse: forcing tree semantics on flat data or needing
shared state across the tree.

**Proxy** — Intent: control access to an object for lazy loading, permissions,
caching, or remote calls. Tradeoff: hidden I/O, latency, and failure modes
behind a local-looking call. Misuse: a proxy whose behavior surprises callers
(blocking network calls that look local), or proxies covering for missing
architecture boundaries.

**Bridge** — Intent: separate an abstraction from its implementation so both
can vary independently. Tradeoff: two parallel hierarchies. Misuse: when
there is only one implementation axis, or the abstraction is already a simple
function.

**Flyweight** — Intent: share immutable state to reduce memory for many
similar objects. Tradeoff: lookup and complexity; easy to introduce shared
mutable state. Misuse: premature memory optimization before measuring; most
applications do not need it.

## Behavioral

**Strategy** — Intent: make interchangeable algorithms or policies
selectable at runtime. Tradeoff: callers must know which strategy to pick;
too many small classes. Misuse: a strategy for a single algorithm, or a
class hierarchy where a function parameter or higher-order function is
simpler.

**Observer / publish-subscribe** — Intent: notify interested parties when
state changes without the subject knowing them. Tradeoff: hidden control flow,
unpredictable ordering, leaks from unsubscribed listeners, cascading updates.
Misuse: subscribers that depend on undocumented ordering, synchronous
in-process events used as a substitute for explicit calls, or no failure
isolation between listeners.

**Command** — Intent: encapsulate a request as an object to queue it, log it,
undo it, or parameterize it. Tradeoff: one type per operation; debugging
indirection. Misuse: wrapping every method call for no queueing, undo, or
audit need.

**State** — Intent: let an object change behavior when its internal state
changes. Tradeoff: many small state types; transitions scattered across
them. Misuse: replacing a simple enum or status column plus switch with a
class hierarchy even though transitions are rare. A transition table is often
clearer.

**Template Method** — Intent: define a fixed algorithm skeleton with
overridable steps. Tradeoff: fragile base classes; ordering constraints and
inheritance coupling. Misuse: algorithms that vary in several dimensions;
prefer composition or higher-order functions (strategy) when inheritance is
not natural.

**Chain of Responsibility / middleware** — Intent: pass a request along a
chain of handlers until one handles it or all have processed it. Tradeoff:
implicit flow, hard-to-predict which handler acted, ordering dependencies.
Misuse: chains where every handler always runs and order is accidental;
hiding core business rules inside middleware.

**Iterator** — Intent: traverse a collection without exposing its internals.
Tradeoff: little in most cases; custom stateful iterators add edge cases.
Misuse: writing custom iterators when the language's standard iteration
facilities already cover the need.

**Visitor** — Intent: add operations over a stable object structure without
changing its classes. Tradeoff: adding a new element type requires updating
every visitor; double dispatch is opaque. Misuse: unstable hierarchies with
frequent new element types, or simple sealed unions where pattern matching
suffices.

**Mediator** — Intent: reduce direct coupling among many peers by routing
interactions through one object. Tradeoff: the mediator can become a god
object with complex rules. Misuse: using it when direct calls are already
simple or when it merely relocates complexity.

**Memento** — Intent: capture and restore an object's state without exposing
its internals. Tradeoff: memory, lifecycle, and storage of snapshots.
Misuse: ad hoc undo features without clear ownership of snapshot history.

**Interpreter** — Intent: represent a small language as a class hierarchy and
evaluate it. Tradeoff: class explosion; poor fit for complex or
performance-sensitive grammars. Misuse: hand-rolling a grammar or expression
engine when a parser library, rule engine, or simpler data-driven lookup
would work.

## Anti-patterns

- **God object / god service**: one module knows and does everything. Split by
  reason to change; move rules next to the data they govern.
- **Distributed monolith**: microservices that must be deployed together and
  share databases or synchronous call chains. Fix boundaries or consolidate.
- **Anemic domain model** (when domain logic is rich): data holders plus
  services holding all rules, so invariants live everywhere except the data.
  A CRUD system can legitimately be anemic; a rules-heavy domain usually
  should not be.
- **Service locator**: components pull dependencies from a global registry.
  Dependencies are invisible; prefer explicit injection.
- **Leaky abstraction**: callers must know the internals of a library or
  layer (for example, exception types, SQL details, connection handling).
- **Golden hammer**: applying a familiar tool or pattern to every problem.
- **Cargo cult**: copying structure from another codebase or tutorial
  without the forces that justified it. Includes four-layer stacks for
  one-table apps and event sourcing without replays.
- **Premature abstraction**: generalizing before the second concrete case.
  The wrong abstraction costs more than duplication.
- **Boolean parameter flags**: a growing list of booleans that switches
  behavior inside one function. Split the functions or pass an explicit
  policy.
- **Magic values and stringly typed data**: unnamed constants and raw strings
  where a small enum or value type would prevent invalid states.
- **Swallowed errors**: empty catch blocks, ignored results, or catch-all
  handlers that log and continue with corrupt state.
- **Shotgun surgery / divergent change**: one change requires edits in many
  unrelated files, or one file changes for many unrelated reasons. Both point
  to a misplaced boundary.
- **Hidden temporal coupling**: callers must call init X before Y, with no
  type or API feedback. Make the ordering explicit or enforce it internally.
- **Shared mutable global state**: makes tests order-dependent and
  concurrency unsafe. Pass state explicitly; scope lifetimes to requests or
  jobs.
- **Copy-paste drift**: near-duplicate logic that diverges subtly over time.
  Extract once the shared rule is stable (see DRY in [principles](principles.md)).
