# Architecture styles

Architecture is the set of decisions that are expensive to change later:
component boundaries, dependency rules, data ownership, and communication
style. Pick the style from requirements and constraints, not from a catalog.
Most systems are a blend; name the primary style and where the exceptions are.

## Quick comparison

| Style | Primary benefit | Main cost | Reach for it when |
| --- | --- | --- | --- |
| Modular monolith | Simplicity, in-process speed, easy refactoring | One deploy unit; boundaries need discipline | Default for a new product or small team |
| Layered | Clear separation of presentation, logic, data | Layers can become pass-through boilerplate | Simple CRUD or conventional enterprise apps |
| Hexagonal | Core logic isolated from external detail | More interfaces and mapping code | Multiple I/O edges, heavy testing of core logic |
| Event-driven | Decoupling producers from consumers, asynchronous scale | Harder debugging, ordering, and delivery semantics | Fan-out notifications, async workflows, streams |
| Microservices | Independent deployment and scaling per service | Network, data, and operations complexity | Multiple teams needing independent release cadence |
| Serverless | Minimal server operations, pay-per-use | Cold starts, vendor limits, local testing friction | Spiky or event-triggered workloads, glue services |
| CQRS / event sourcing | Separate read/write models, full audit history | Eventual consistency, projection and versioning work | High read/write mismatch, audit or temporal queries |
| Pipeline | Clear stages, parallelizable, resumable batches | Partial-failure and reprocessing complexity | ETL, media processing, data transformation flows |

## Modular monolith

- **Shape**: one deployable, divided into modules or packages with explicit
  public interfaces and no reach into each other's internals.
- **Good fit**: starting a product, small-to-medium teams, unclear domain
  boundaries, low operational budget, transactions that must stay simple.
- **Costs**: one process and one release cadence; weak boundaries rot unless
  enforced (import rules, architecture tests, code review).
- **When not to use**: when independent scaling or deployment across teams is
  already a proven, measurable need. Split out modules only when a module has
  a clear boundary, its own scaling or release pressure, and an owner.

## Layered architecture

- **Shape**: horizontal layers such as presentation, application, domain, and
  infrastructure, each depending on the layer below.
- **Good fit**: conventional business applications, teams familiar with the
  pattern, mostly CRUD work where simple rules are clear.
- **Costs**: business logic tends to leak into controllers or persistence;
  pass-through layers add ceremony; changes often ripple through all layers.
- **When not to use**: rich domain logic or multiple delivery mechanisms that
  would be better served by a core isolated from layer ordering. Avoid
  "layers for layers' sake" when there is only one thin path.

## Hexagonal (ports and adapters)

- **Shape**: an application core defines ports (interfaces) for what it needs
  and exposes; adapters implement inbound (HTTP, CLI, queue) and outbound
  (database, payment API, email) edges. Onion and clean architecture are
  close relatives emphasizing dependency direction.
- **Good fit**: core logic worth testing without infrastructure, several
  interfaces to the same use case, volatile or multiple external providers.
- **Costs**: interfaces and data mapping at each port; more files to trace;
  risk of designing ports around a single adapter instead of real needs.
- **When not to use**: simple CRUD services with one input and one output, or
  when the core is mostly data passing. Do not invent a port for every table
  or framework call.

## Event-driven architecture

- **Shape**: components communicate by producing and consuming events
  (notifications or state changes) through a broker or log; topology is
  choreographed or orchestrated.
- **Good fit**: asynchronous workflows, fan-out to several consumers, spike
  absorption, audit or integration streams, decoupling teams by data.
- **Costs**: eventual consistency, duplicate and out-of-order delivery,
  consumer groups and schema versioning, harder debugging and tracing,
  broker operations. Choreography hides the workflow in many consumers;
  orchestration centralizes it at the cost of a coordinator.
- **When not to use**: when a synchronous call with clear failure semantics
  is enough; when the team lacks broker operation and schema-governance
  capacity; when callers need an immediate, consistent answer.

## Microservices

- **Shape**: independently deployable services around business capabilities,
  each owning its data, communicating via APIs or events.
- **Good fit**: several teams that must release independently, components
  with genuinely different scaling or availability needs, a domain whose
  boundaries are already understood.
- **Costs**: network partitions and latency, distributed transactions,
  versioned contracts, per-service observability, deployment and on-call
  load, duplicated infrastructure, local development friction.
- **When not to use**: as a default for new systems, for small teams, or to
  compensate for weak module boundaries in code. A distributed monolith is
  worse than a monolith: prefer a modular monolith until pressure is real.

## Serverless

- **Shape**: functions or managed containers triggered by HTTP, events, or
  schedules, using managed databases, queues, and storage.
- **Good fit**: bursty or low-traffic workloads, event glue between managed
  services, small endpoints with loose latency budgets, prototypes.
- **Costs**: cold-start latency, execution time and payload limits, limited
  local emulation, event-driven complexity, per-invocation pricing at high
  steady volume, provider lock-in.
- **When not to use**: long-running, CPU-heavy, or connection-heavy workloads
  (for example many connections to a relational database), steady high volume
  where fixed capacity is cheaper, or when local testing and portability
  dominate.

## CQRS and event sourcing

- **Shape**: CQRS separates write model commands from read models or queries;
  event sourcing stores state changes as an append-only event log and derives
  state via projections. Either can be used without the other.
- **Good fit**: write and read workloads with very different shapes and
  scaling, complex audit requirements, temporal queries, collaborative or
  event-driven domains with clear aggregate boundaries.
- **Costs**: eventual consistency between write and read models, projection
  rebuilds, event schema evolution and upcasting, idempotent consumers,
  snapshots, debugging across projections. Event sourcing is a large
  commitment: never use it just to get an audit log.
- **When not to use**: ordinary CRUD applications, teams without operational
  experience for projections and replays, or when a single relational schema
  with history or audit tables satisfies the need. Prefer CQRS on the read
  side only before considering event sourcing.

## Pipeline (pipes and filters)

- **Shape**: data passes through a sequence of stages that transform, enrich,
  or validate it; stages may run in parallel or in batches.
- **Good fit**: ETL and reporting jobs, media or document processing, data
  validation and enrichment, reproducible batch transformations.
- **Costs**: handled partial failures, checkpointing and resumability,
  schema drift between stages, idempotent reprocessing, observability per
  stage.
- **When not to use**: interactive request paths with strict latency and
  consistency needs; simple one-step transformations that do not benefit
  from staging.

## Choosing and combining

1. List the dominant forces: team size and autonomy, expected load and its
   shape, consistency needs, deployment environment, operational capacity,
   timeline.
2. Start with the least distributed style that meets them. Move complexity
   into modules and interfaces before moving it into the network.
3. Add a style for a specific reason, for one part of the system, and write
   down the reason. For example: a modular monolith plus an asynchronous
   worker for slow jobs, or a pipeline feeding a read model.
4. Define how you will know the choice was wrong (for example, release
   contention, scaling cost, change failure rate) and what the migration path
   would be.
5. Record the decision and the rejected alternatives in an ADR (see
   [ADR template](adr-template.md)). Verify framework and infrastructure
   specifics with `docs-research`; do not assume current defaults.
