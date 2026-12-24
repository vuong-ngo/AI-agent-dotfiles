# ADR template

An Architecture Decision Record (ADR) captures one significant decision, the
forces behind it, the options considered, and the consequences. It is a
decision log, not a design document or a tutorial. MADR-style sections are
used below; keep the structure and drop sections that add no value.

## When to write one

Write an ADR when a decision:

- fixes a public contract, API, event schema, or data format;
- chooses or replaces a framework, library, database, broker, or hosting
  model;
- establishes a boundary, ownership rule, or cross-cutting convention;
- constrains future work or is expensive to reverse;
- will make a future maintainer ask "why is it done this way?".

Skip ADRs for naming, formatting, local refactors, and decisions already
recorded in a repository standards document. Link to that document instead.

## File conventions

- Name files `NNNN-kebab-case-title.md` with a zero-padded sequence number
  (`0001-choose-postgresql.md`). Date-based names are fine if the repository
  already uses them.
- Store them in one directory such as `docs/adr/` or `docs/decisions/`, and
  follow the existing convention if one exists.
- Accepted ADRs are immutable. To change a decision, write a new ADR that
  supersedes the old one and update only the old record's status and link.
- Status values: `proposed`, `accepted`, `rejected`, `deprecated`,
  `superseded by ADR-NNNN`. Rejected proposals stay on file with their
  reasoning.
- One decision per ADR. If you cannot state the decision as a single sentence
  starting with "We will ...", split the record.
- Keep it short, usually one to two pages. Put secrets, credentials, personal
  data, and confidential customer details out of ADRs.

## Template

```markdown
# ADR-NNNN: <short decision title in present tense or imperative>

- Status: proposed | accepted | rejected | deprecated | superseded by ADR-NNNN
- Date: YYYY-MM-DD
- Deciders: <names or roles>
- Consulted: <optional>

## Context and problem statement

What situation forces a decision? Describe the current state, the constraints
(technical, organizational, legal, time), and the problem in two to five
sentences. Link evidence: issues, benchmarks, incidents, requirement docs.

## Decision drivers

- <driver 1, ranked or clearly prioritized>
- <driver 2>
- <constraint that rules options out>

## Considered options

1. <option A>
2. <option B>
3. <option C>

## Decision outcome

Chosen option: **<option X>**, because <main reasons tied to the drivers>.

### Consequences

- Positive: <what becomes easier, cheaper, or safer>
- Negative: <costs accepted: complexity, operational load, latency, lock-in>
- Neutral / follow-up: <what must be revisited or built next>

### Confirmation

How will compliance or success be verified? Name the test, metric, review
step, or check that confirms the decision is working as intended.

## Pros and cons of the options

### <option A>

- Good, because <reason>
- Bad, because <reason>
- Cost or effort: <rough size>

### <option B>

- Good, because <reason>
- Bad, because <reason>

## More information

- <links to prototypes, benchmarks, issues, related ADRs>
- <when to revisit this decision and what would trigger it>
```

For small decisions, a compact form is acceptable as long as context, options,
decision, and consequences remain explicit:

```markdown
# ADR-NNNN: <title>
Status: accepted (YYYY-MM-DD).
Context: <two or three sentences>.
Decision: We will <decision>.
Alternatives: <option> (rejected because ...).
Consequences: <gains and accepted costs>.
```

## Filled example

```markdown
# ADR-0007: Publish order events through a transactional outbox

- Status: accepted
- Date: 2026-03-14
- Deciders: Payments team, Platform team

## Context and problem statement

Order state is stored in the orders database, and billing and notification
services must learn about confirmed, cancelled, and refunded orders. Writing
to the database and then publishing to the broker in the same request can
lose events when the publish fails or duplicate them when the request is
retried. The team wants at-least-once delivery without changing the write
path's availability.

## Decision drivers

- No lost order events; duplicate delivery is acceptable if consumers are
  idempotent.
- Order writes must not depend on the broker being available.
- Operable by a four-person team without new infrastructure.

## Considered options

1. Publish directly to the broker inside the request handler.
2. Transactional outbox table plus a relay worker.
3. Change data capture from the database log.

## Decision outcome

Chosen option: **2. Transactional outbox plus relay**, because it keeps the
order write and the event record in one local transaction, tolerates broker
outages, and needs no new infrastructure beyond a scheduled worker.

### Consequences

- Positive: no dual-write window; events can be inspected and replayed;
  broker outages only delay delivery.
- Negative: consumers must deduplicate by event ID; events arrive with extra
  latency (poll interval); the outbox table needs cleanup and monitoring.
- Follow-up: document consumer idempotency requirements; alert when the
  oldest unpublished outbox row is older than five minutes.

### Confirmation

Integration tests that fail the broker during an order confirmation and then
verify delivery after recovery; a metric for outbox lag; a review checklist
item for new consumers to deduplicate on event ID.

## Pros and cons of the options

### Publish directly in the request

- Good: no new table or worker, lowest latency.
- Bad: a publish failure either loses the event or fails an already-committed
  order; retries cause duplicates at the client boundary.

### Transactional outbox

- Good: atomic with the business write; simple failure model.
- Bad: eventual delivery; relay must handle ordering and cleanup.

### Change data capture

- Good: no application-side outbox code; covers all writes.
- Bad: adds a connector and operational ownership; row changes are not the
  same as domain events; filtering and schema coupling.

## More information

- Prototype: outbox relay with polling interval under one second.
- Revisit if the relay becomes a bottleneck for throughput or if the
  platform team adopts a managed CDC pipeline.
```

## Review checklist for an ADR

- [ ] One decision, stated plainly, with a status and date.
- [ ] Context explains the forces and constraints, not just the preference.
- [ ] At least two genuine options, with the rejected one's costs named.
- [ ] Consequences include negative ones and who bears them.
- [ ] Confirmation describes how the decision will be verified.
- [ ] Revisit conditions or follow-ups are recorded where they matter.
- [ ] No secrets, credentials, or personal data.
