# Legacy Modernization and Strangler Fig

Use this reference when replacing, splitting, or migrating a large or untested system: a legacy module, framework upgrade, library replacement, monolith extraction, or rewrite pressure. The goal is to change the system incrementally while it keeps working.

## Why not a big-bang rewrite

- Legacy behavior includes undocumented quirks, data shapes, integrations, and edge cases. A rewrite tends to discover requirements only after the old path is gone.
- Dual maintenance usually lasts longer than planned, and the new system lags behind concurrent changes to the old one.
- A freeze delays all business changes and increases pressure to cut corners.
- Rollback is all-or-nothing, and regressions are hard to attribute across a large cutover.
- Rewriting is sometimes justified for a small isolated component, but even then prefer an incremental, reversible path with a clear contract.

## Seams first

Before introducing any new architecture, create observation points.

- **Find existing seams:** HTTP endpoints, CLI commands, message handlers, batch jobs, exported module functions, database views, or adapter classes where behavior can be invoked and checked.
- **Introduce narrow seams:** wrap an external client, inject a clock/ID generator, add a facade around a module, or route a capability through one boundary.
- **Pin behavior at the seam:** use characterization tests, golden masters, and approval tests (see [testing-and-characterization.md](testing-and-characterization.md)) on representative cases and edge cases before moving logic.
- Keep seams small and purposeful. Do not scatter `if use_new` checks through business logic; put the branch at one composition or routing point.

## Strangler fig pattern

Gradually route a capability from the old implementation to a new one behind a stable facade or router until the old implementation is unused and can be removed.

1. Place a facade/router/proxy in front of the capability without changing external behavior.
2. Choose one thin vertical slice with a clear contract and observable behavior.
3. Pin current behavior with tests/golden output.
4. Implement the slice in the new code, but keep the old path as default.
5. Verify equivalence (tests, golden master, shadow comparison where safe).
6. Route a small, authorized portion of calls to the new path (an internal caller, a feature flag/cohort, or a canary if deployment is authorized). Monitor errors, latency, and business metrics; have a rollback switch and criteria ready.
7. Expand slice by slice. When old code no longer serves any caller, remove it and its routing branch.

Preconditions and cautions:

- The capability needs a viable routing boundary. If the old and new code share a transaction or database and cannot be separated cleanly, first define ownership or use branch by abstraction inside the process.
- Keep the facade thin; business rules belong in the implementations, not duplicated in routing conditionals.
- Each slice must be independently shippable and reversible. Avoid routing many unrelated capabilities at once.
- Watch shared state: writes from both paths, cache consistency, event ordering, and idempotency.
- Do not route real user traffic or enable flags in production without explicit authorization and rollback criteria.

## Branch by abstraction

Use when replacing an internal module or library that has many callers but no network boundary.

1. Introduce a thin abstraction (interface, facade, or adapter) that callers use; wire it to the current implementation with no behavior change.
2. Add the new implementation behind the same abstraction alongside the old one.
3. Switch callers or a composition root to the new implementation using a flag or single setting, verifying behavior slice by slice.
4. Once stable and no callers use the old path, delete the old implementation and, if it no longer adds value, collapse or keep the abstraction as appropriate.

Cautions:

- Avoid an abstraction that leaks every detail of both implementations; that couples callers to both and defeats replacement.
- Keep the old and new implementations from drifting. If behavior must stay shared, centralize it or migrate slices quickly.
- Prefer flags/settings with an owner, purpose, and removal condition. Delete flags and dead branches after rollout; flag debt is a common migration failure.
- Do not keep long-lived VCS branches for the two implementations; integrate behind the abstraction on the mainline so small steps remain testable and shippable.

## Parallel run and shadow comparison

- Run the new path on the same inputs in a safe environment and compare outputs with the old path. Good for read-only or recomputable work: report generation, pricing/quote calculation, authorization decisions, search results.
- Prevent duplicate side effects: shadow calls must not send emails, charge cards, create orders, publish events, or write production state. Use dry-run modes or read-only fixtures.
- Redact or avoid sensitive data in captured logs/diffs, and respect privacy/retention policies.
- Define what counts as a mismatch and how to investigate it; small acceptable differences (formatting, timestamps) must be normalized explicitly.
- Canary rollout is a production action: require permission, monitoring, traffic limits, and a rollback switch.

## Incremental migration loop

1. **Pick a vertical slice** with clear value, a testable boundary, and manageable risk. Avoid starting with the most entangled core.
2. **Pin the contract** with characterization tests/golden masters at the seam; include error and edge cases.
3. **Introduce or reuse a seam** (facade, adapter, routing point) without behavior change; verify green.
4. **Build the new implementation** behind the abstraction or in the new path, keeping the old path default.
5. **Verify equivalence** through tests and, where safe, shadow/parallel comparison.
6. **Switch gradually** only when authorized: internal users, a small cohort, or a canary with explicit rollback criteria. Monitor errors, latency, and user-facing outcomes.
7. **Remove the old path** for that slice after a burn-in period with no callers and a clear rollback window. Delete dead flags and obsolete code.
8. **Repeat** with the next slice. Re-profile architecture after each slice instead of designing the entire end state upfront.

## Data and state migration

- **Expand/contract schema changes:** add the new column/table alongside the old; dual-write or derive; backfill in bounded idempotent batches; verify counts/checksums or sampled comparisons; switch reads after validation; keep the old structure until the rollback window passes; then contract in a separate step.
- **Backfills:** make them resumable and idempotent, rate-limit to avoid production impact, monitor progress, and require permission before writing to production or shared data.
- **Dual writes are not atomic:** define which side is authoritative, how failures are retried, and how drift is detected and repaired. Prefer a single write plus derived projection when possible, or transactional outbox patterns if already used in the system.
- Avoid destructive deletes or irreversible migrations until all readers/writers are migrated and backups/retention requirements are satisfied.

## Testing legacy systems

- Test at boundaries first: HTTP/CLI, message handling, exports, reports. Avoid trying to unit-test every legacy internal up front.
- Use golden masters/approval tests for rich output and record/replay fakes for external dependencies where possible.
- Keep tests for the old implementation until it is removed; then remove only the tests that exclusively served the deleted path while keeping contract tests for the new path.
- Add regression tests for any mismatch found during migration before fixing it.

## Risks and stop signs

- **Changing requirements:** freeze new development per slice or direct changes to one side; do not maintain two diverging implementations of the same rule indefinitely.
- **Stalled migration:** each slice should deliver value or remove a clear dependency; avoid a multi-month branch that cannot ship.
- **Hidden consumers:** audit logs, database readers, exports, partner scripts, cron jobs, dashboards, and internal tools that depend on old behavior or names.
- **Shared transactions:** splitting across process/network boundaries changes failure and consistency semantics; model them explicitly and test failure paths.
- **Performance regressions:** compare old vs new latency, throughput, and resource use under representative load before shifting traffic.
- **Flag debt:** track every migration flag and remove it once the old path is gone.
- **Compliance and privacy:** shadow comparisons and captured production data need anonymization/authorization.
- **No rollback window:** do not remove the old path, old schema, or rollback switch before the agreed burn-in and verification are complete.

## Anti-patterns

- Big-bang rewrite or cutover with no reversible path.
- Copying code into a new repository without pinning behavior first; the copies immediately diverge.
- Conditionals for old/new everywhere instead of one routing/composition seam.
- "Temporary" adapters and dual-write paths with no reconciliation or removal plan.
- Migrating several slices at once, making failures hard to attribute and roll back.
- Deleting old code, data, or flags before monitoring shows the new path is stable.
- Assuming production data can be cloned or used for tests without explicit permission and privacy review.
