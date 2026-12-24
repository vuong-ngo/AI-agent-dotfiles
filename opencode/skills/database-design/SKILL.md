---
name: database-design
description: Design and review relational database schemas, indexes, constraints, and migrations from access patterns and concurrency needs.
---

# Database design

Use this skill when creating or changing a relational schema, choosing keys
and indexes, planning a migration, or reviewing queries for correctness and
performance. Design from entities, access patterns, and constraints first,
then verify against query plans and tests.

Skip it for trivial read-only queries or throwaway local scripts. For any
production data or schema change, never run destructive migrations, backfills,
or lock-heavy DDL without explicit approval and a verified backup or restore
path. Keep real credentials and personal data out of examples, logs, and
diagrams.

## 1. Gather inputs before modeling

- Entities and relationships: what things exist, what they own, how they
  relate, and which identifiers users already recognize.
- Access patterns: the main reads and writes, their filters, sort orders,
  joins, frequencies, and latency budgets. Note expected volume and growth for
  each (rows today, rows per month, peak rate).
- Integrity and lifecycle rules: where duplicates or stale reads are
  unacceptable, what is audited or retained, and what deletion means.
- Environment: database engine and version, deployment constraints, available
  extensions, backup policy, and migration tooling. Verify version-specific
  behavior with `docs-research` or Context7 instead of guessing.

## 2. Build a conceptual ER model

- Identify entity types, relationships, cardinality (one-to-one, one-to-many,
  many-to-many), optionality, and weak entities before thinking about tables.
- Capture the attributes that describe each entity and resolve ambiguous or
  duplicated concepts with the people who own the data.
- Follow [ER modeling](references/er-modeling.md) for entities, attributes,
  relationship cardinality and optionality, weak entities, naming, and the
  mapping rules from conceptual to logical and physical models.

## 3. Derive the logical schema

- Map entities to tables, relationships to foreign keys or join tables, and
  attributes to columns with explicit types.
- Name tables, columns, keys, and constraints consistently with project
  conventions.
- Normalize to remove redundant facts and update anomalies, usually to third
  normal form or BCNF. Use [normalization](references/normalization.md) to
  check each form and the anomaly it prevents, then denormalize only on
  purpose, with a written reason, an owner, and a way to keep the copied data
  correct.
- Encode business rules in [keys and constraints](references/keys-and-constraints.md):
  primary keys, foreign keys, uniqueness, nullability, checks, and
  referential actions. The database is the last line of defense for integrity.
- Choose keys deliberately: stable natural keys where they exist, surrogate
  keys where natural keys are unstable or large, and composite keys where
  ownership is hierarchical or tenant-scoped.

## 4. Design indexes from queries, not from tables

- Collect representative queries before adding indexes. Map every index to a
  query shape, predicate, join, or sort order that needs it.
- Use [indexes and queries](references/indexes-and-queries.md) for B-tree
  versus hash, full-text, partial, covering, and composite indexes, column
  order, selectivity, cardinality, and reading query plans.
- Watch for N+1 access, over-fetching columns, deep OFFSET pagination,
  non-sargable predicates, and missing indexes on join and foreign-key columns.
- Every index adds write cost, storage, and maintenance. Remove unused or
  redundant indexes, and compare plans with EXPLAIN or the engine's equivalent
  before and after the change.

## 5. Plan transactions, isolation, and concurrency

- Put transaction boundaries around business invariants, keep transactions
  short, and keep network calls and user interaction outside them.
- Choose the weakest isolation level that prevents the anomalies you care
  about, and know your engine's default. Understand dirty reads,
  non-repeatable reads, phantom reads, lost updates, and write skew.
- Handle concurrent updates with optimistic version checks, row locks,
  constraints plus retries, or idempotent operations. Protect external side
  effects with an outbox or idempotency keys.
- Use [migrations and transactions](references/migrations-and-transactions.md)
  for isolation levels, anomalies, deadlock avoidance, and retry rules.

## 6. Plan the migration before touching the schema

- Prefer expand-contract: add new structures, keep old ones working, backfill
  and dual-write as needed, switch reads, then remove old structures in a
  later release. Avoid renames and in-place type changes while old code may
  still run.
- Batch and throttle backfills; make them resumable and idempotent; avoid
  long transactions and lock-heavy DDL during peak traffic.
- Verify rollback or forward-fix strategy, backup and restore path, lock
  behavior, and compatibility with both old and new application versions.
- Use [migrations and transactions](references/migrations-and-transactions.md)
  for expand-contract steps, online-DDL cautions, locking, and safety checks.
- Keep SQL portable where practical but target the actual engine. Check
  [SQL dialect differences](references/sql-dialects.md) for common pitfalls,
  and confirm exact syntax against version-specific documentation using
  `docs-research`.

## 7. Verify the design

- Run the main queries against realistic data volumes where possible and read
  the plan: look for sequential or full scans on large tables, bad row
  estimates, expensive sorts, and nested loops over many rows.
- Test constraints with inserts designed to violate them: duplicates, missing
  parents, invalid states, and delete or update actions. Test migration
  upgrade and rollback or forward-fix paths.
- Check retention, backups, monitoring for slow queries and lock waits, and
  the review checklist in [ER modeling](references/er-modeling.md).

## Output

Report the schema and key decisions (keys, constraints, indexes, isolation
choices), the queries and access patterns that drove them, verification
evidence such as query plans or constraint tests, and the migration and
rollback plan. State assumptions, unverified dialect details, and anything
needing approval before production changes.

## Boundaries and handoffs

- Use `docs-research` for engine- or version-specific syntax and behavior.
- Use `software-design` for service boundaries, data ownership, and ADRs,
  `implementation-plan` for sequencing work, `test-workflow` for test
  commands, and `read-only-review` when examining existing changes.
- Provide proposals and migration scripts without executing them against live
  databases unless the user explicitly approves.
