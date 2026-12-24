# Design review checklist

Use this checklist to self-review a design before building, or to review a
design document, RFC, or change. Scale the depth to the risk: a small internal
helper needs a quick pass, while a shared service or data migration needs
evidence for each relevant section.

Mark each item as pass, concern, or not applicable. Cite the specific section
of the design or the line of code for every concern. Separate blocking issues
(correctness, security, data loss, failure to meet a stated requirement) from
improvements and preferences.

## 1. Requirements fit

- [ ] The design names the problem and the users or callers it serves.
- [ ] The dominant quality attributes are explicit and prioritized (latency,
      throughput, availability, consistency, security, maintainability, cost).
- [ ] Constraints and assumptions are stated, including what is out of scope.
- [ ] Each significant element traces to a requirement. If it cannot, ask why
      it is there.
- [ ] Non-functional targets are measurable or testable, not just adjectives.

## 2. Boundaries and dependencies

- [ ] Modules or services are grouped by responsibility, change rate, and
      ownership; boundaries are not arbitrary layers or technical tiers alone.
- [ ] Dependencies point in a clear direction, with no cycles and no reach
      into another module's internals.
- [ ] Interfaces are narrow and stable; data crossing a boundary is explicit.
- [ ] The design reuses existing components or conventions where they fit
      (check with `match-patterns`) instead of duplicating or reinventing them.
- [ ] A boundary that spans teams or deployments has a reason and an owner.

## 3. Failure modes and reliability

- [ ] What happens when each external dependency fails, times out, or returns
      errors or partial results?
- [ ] Retries are limited to transient failures and safe (idempotent)
      operations, with backoff and jitter; there is a retry budget or limit.
- [ ] Timeouts, cancellation, backpressure, and bounded queues exist for I/O
      and concurrency. No unbounded in-memory growth on load spikes.
- [ ] Partial writes and multi-step operations have a recovery rule (retry,
      compensation, outbox, or reconciliation).
- [ ] Degraded behavior is defined: what is still available when a dependency
      is slow or down?
- [ ] The design does not weaken correctness to hide failures (for example,
      ignoring errors or returning success before commit).

## 4. Security and privacy

- [ ] Trust boundaries are drawn. Every input crossing one is authenticated
      and authorized, and validated for type, size, and allowed values.
- [ ] Authorization checks happen server-side at the resource being acted on,
      not only in the UI or client.
- [ ] Secrets come from a secret manager or environment, never from source or
      logs; the design says how they are rotated.
- [ ] Sensitive data is classified: what is stored, where, for how long, who
      can read it, and how it is deleted. Minimize collection and retention.
- [ ] Logs, errors, traces, and examples exclude secrets, tokens, and
      unnecessary personal data.
- [ ] Dependencies and generated artifacts are pinned or verified where the
      project supports it; new dependencies are justified.
- [ ] Abuse cases are considered: rate limits, replay, injection, insecure
      defaults, and privilege escalation through shared state.

## 5. Data

- [ ] One component owns each piece of data; other components access it via
      the owner's interface or a defined read model.
- [ ] Consistency requirements are explicit: where must reads be current,
      where is staleness acceptable and bounded?
- [ ] Schema or contract evolution is planned (additive changes, versioning,
      backward compatibility), and migrations have a rollback or forward-fix
      path.
- [ ] Caches have a stated invalidation rule and never become the only
      source of truth.
- [ ] Backups, retention, and deletion requirements are met. For schema work,
      use `database-design`.

## 6. Operability and cost

- [ ] Configuration is externalized and validated at startup; defaults are
      safe and documented.
- [ ] Logs, metrics, and traces let an on-call engineer answer "is it working,
      how slow, where did this request fail?" without redeploying.
- [ ] Alerts are tied to user-visible symptoms with thresholds, not every
      error line.
- [ ] Deployment and rollback are described: order of steps, feature flags
      or staged rollout, compatibility with the previous version.
- [ ] Capacity and cost are estimated for expected and peak load, including
      per-request, per-row, and per-tenant costs where relevant.
- [ ] A runbook or troubleshooting note exists for the most likely failures.

## 7. Testability and verification

- [ ] Core logic can be tested without the network, clock, filesystem, or
      third-party services (through seams or test doubles).
- [ ] External dependencies have contract or integration tests for the
      assumptions made about them.
- [ ] Each quality attribute has a verification method: benchmark, load test,
      fault injection, security test, or targeted unit test.
- [ ] Time, randomness, and concurrency are controllable in tests.
- [ ] Acceptance criteria are observable and match the original request.

## 8. Evolution and reversibility

- [ ] The design identifies which decisions are expensive to reverse and
      treats them with more care.
- [ ] Likely changes (more data, new client, new region, dependency swap,
      team split) stay local or have a described path.
- [ ] Extension points exist only where a real variation is already known or
      has occurred twice.
- [ ] Deprecation paths are defined for anything replaced, and temporary
      compatibility code has a removal trigger.

## 9. Over-engineering check

- [ ] The simplest adequate option was considered and the reason a more
      complex one wins is stated.
- [ ] Every pattern, abstraction, queue, cache, or extra service pays for
      itself against a named force (see [patterns](patterns.md)).
- [ ] There are no unused configuration switches, speculative interfaces, or
      generalized frameworks built for one use case.
- [ ] Build versus buy was considered where a maintained library or managed
      service fits.
- [ ] Code and diagram size match the problem; unnecessary layers and
      indirection are removed.

## 10. Decision record

- [ ] Material decisions have an ADR or equivalent record with alternatives
      and consequences (see [ADR template](adr-template.md)).
- [ ] Open questions have owners and a deadline or a stated assumption.
- [ ] Follow-ups (cleanup, monitoring, benchmarks, documentation) are listed
      and assigned.

## Reporting format

Summarize in this order:

1. Verdict: ready, ready with changes, or not ready.
2. Blocking issues, each with location, risk, and a concrete fix or question.
3. Non-blocking suggestions grouped by theme.
4. Open questions and assumptions that need confirmation.
5. What was not reviewed or could not be verified.
