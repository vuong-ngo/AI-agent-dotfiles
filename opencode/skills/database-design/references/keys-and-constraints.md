# Keys and constraints

Constraints make invalid states unrepresentable in the database. Application
validation improves user experience, but only database constraints protect
all writers, including scripts, migrations, background jobs, and concurrent
requests. Prefer declarative constraints over triggers or application checks
unless the rule truly needs procedural logic.

## Key concepts

- **Candidate key**: any minimal set of columns that uniquely identifies a
  row. "Minimal" means no column can be removed without losing uniqueness.
- **Primary key**: the candidate key chosen as the table's identity. It is
  unique and not null and should not change.
- **Alternate key**: a candidate key not chosen as primary, enforced with a
  unique constraint.
- **Surrogate key**: a system-generated identifier with no business meaning
  (sequence, identity, UUID).
- **Natural key**: an identifier from the domain (email, ISBN, ISO country
  code, account number).
- **Composite key**: a key made of several columns, common in join tables
  and tenant-scoped tables.
- **Foreign key (FK)**: columns in a child table that must match a candidate
  key in a parent table.
- **Unique constraint/index**: enforces uniqueness for the listed columns
  and also serves lookups.

## Choosing keys

- A good primary key is unique, stable, non-null, and narrow. Avoid keys that
  can change (email, username, phone number, government ID, slug).
- **Surrogate plus natural unique constraint** is the usual safe pattern:
  `id` as an immutable internal key, plus a unique constraint on the natural
  business identifier. FKs stay narrow even if the business identifier
  changes format rules.
- **Natural keys** work well for small, standardized, immutable codes
  (currency code, ISO country code). They make joins and debugging readable.
  Avoid them when the value can be edited or reissued.
- **Composite keys** fit associative tables (`order_id, product_id`), tenant
  scoping (`tenant_id, id`), and owned child entities (`order_id,
  line_number`). Consider whether children are referenced elsewhere; a wide
  composite FK is harder to carry around.
- **Generated key types**:
  - Integer identity or sequence columns are compact and keep B-tree inserts
    local. Exposing sequential IDs may leak volume information and invite
    enumeration; use a separate public identifier if that matters.
  - Fully random UUIDs are fine for distributed generation but scatter index
    inserts and enlarge indexes. Time-ordered UUIDs or ULIDs reduce that cost
    at the price of some predictability. Verify engine support before choosing
    a type such as `uuid`.
- Join tables should have a unique constraint or primary key on the pair,
  plus a separate surrogate key only if another table references the
  relationship itself.

## Nullability and null semantics

- Default columns to `NOT NULL` unless the attribute can genuinely be absent
  at that stage. Add a reason for each nullable column.
- `NULL` means unknown or not applicable, participates in three-valued logic
  (`NULL = NULL` is unknown), and behaves differently in unique constraints,
  joins, aggregates, and `IN`/`NOT IN` predicates. Model absence explicitly
  with a status if that distinction matters.
- Three-state booleans (true, false, NULL) are usually a modeling smell.
  Use a status value or two separate flags if the states are real.
- Adding `NOT NULL` later requires existing rows to be filled and validated;
  plan that during migrations.

## Uniqueness

- Single-column and composite unique constraints enforce business identity.
- **NULLs and uniqueness** differ by engine: most engines allow multiple rows
  with NULL in a unique column, while SQL Server's UNIQUE constraint allows
  only one. Some engines offer nulls-not-distinct options. Know your engine's
  behavior and use filtered or partial unique indexes where supported for
  rules like "one active row per customer".
- Case and accent sensitivity depend on the column type, collation, and
  database settings. If email or username uniqueness is case-insensitive,
  normalize the stored value or choose an appropriate collation or index.
- Partial or filtered unique indexes (supported by PostgreSQL, SQLite, and
  SQL Server; MySQL emulates with generated columns in some versions) are
  useful for soft deletes and conditional rules, for example uniqueness only
  among rows where `deleted_at IS NULL`. Verify syntax and support for your
  engine version.
- Enforce uniqueness in the database even when the application checks first;
  concurrent requests still race.

## Check constraints and defaults

- Use `CHECK` for single-row invariants: allowed states, positive amounts,
  start before end, format lengths, absence of contradictory columns.
- Keep checks simple and deterministic. Most engines disallow subqueries,
  non-immutable functions, or references to other rows in `CHECK`.
- Cross-row or cross-table rules belong in foreign keys, unique constraints,
  exclusion constraints, or transactions and triggers when no declarative
  option exists.
- Use `DEFAULT` for values that are always valid at insert time (`created_at`,
  initial status, tenant default if set by a trusted context). Do not rely on
  defaults to hide missing application decisions.
- Generated columns can encode simple derived values consistently; verify
  engine support and whether they are stored or virtual.
- Enforce state values with a `CHECK` constraint or a lookup table. A lookup
  table adds referential integrity and ordering metadata; a check is simpler
  for small, rarely changing sets. Changing a check constraint requires a
  migration.

## Foreign keys and referential actions

Foreign keys prevent orphaned rows and document relationships. Index the
child-side FK columns when rows are deleted or updated in the parent or when
queries join on them; some engines create this index automatically (InnoDB)
and some do not (PostgreSQL), so check rather than assume.

| Action | Behavior | Use when |
| --- | --- | --- |
| `NO ACTION` | Reject parent change if children remain; checked when the statement or constraint is validated (often deferrable). | Default; you want explicit cleanup with clear errors. |
| `RESTRICT` | Reject immediately; not deferrable. | Same as above when no deferral is wanted. |
| `CASCADE` | Delete or update children with the parent. | Truly owned dependent rows (order lines), never shared or audit data. |
| `SET NULL` | Set child FK columns to NULL. | Optional relationship; column must be nullable. |
| `SET DEFAULT` | Set child columns to their default. | Rare; default must itself be a valid parent key. |

- Avoid `ON DELETE CASCADE` on large graphs or anything audited; a single
  delete can cascade widely and lock much more than expected. Prefer
  explicit, application-level cleanup with events for complex lifecycles.
- Deletion rules are business rules: decide whether deleting a parent should
  block, archive, cascade, or detach. Write the decision down.
- FK checks take locks on the parent row in most engines; high-throughput
  inserts still usually benefit from keeping FKs for integrity.
- SQLite requires enabling foreign-key enforcement per connection; do not
  assume it is on.

## Soft delete tradeoffs

Soft delete marks rows as deleted (`deleted_at`, `is_deleted`) instead of
removing them. It preserves history and allows undo, but it interacts with
every other constraint.

- Every query must filter deleted rows; missing a filter leaks deleted data.
  Views or repository defaults help but can be bypassed.
- Unique constraints now include deleted rows. Use partial unique indexes
  where available, or a nulled-out key column, or include a deletion marker
  in the key by redesigning uniqueness.
- Foreign keys to soft-deleted rows still succeed; parent existence checks
  must include the deleted state.
- Data grows without bound, indexes bloat, and retention or privacy deletion
  requirements become harder to satisfy.
- Cascade soft delete is not automatic; children can outlive a "deleted"
  parent unless the application handles it.

Alternatives: a status or lifecycle column when "deleted" is really a
business state; an archive table for cold data; an audit or history table
plus real deletes; or soft delete only on entities where undo or retention
genuinely requires it. If you choose soft delete, use partial unique indexes
for active rows and consistent query filtering.

## Enforcement layers

- Application validation gives early, friendly errors and handles
  context-dependent rules.
- Database constraints guarantee integrity for every writer and under
  concurrency. Message-friendly validation plus a constraint is the reliable
  combination; catch constraint violations and translate them into domain
  errors.
- Triggers are appropriate for invariants that cannot be declared and must
  hold regardless of writer, but they hide behavior, complicate migrations,
  and interact poorly with bulk loads. Use sparingly and document them.
- When adding a constraint to an existing table, clean up violating rows
  first, then add and validate it. Some engines let you add a constraint as
  not-yet-validated and validate it afterward to reduce lock time; verify
  support and behavior in your engine's documentation.

## Review checklist

- [ ] Every table has an explicit primary key with a deliberate key strategy.
- [ ] Natural business identifiers have unique constraints independent of
      surrogate keys.
- [ ] Nullable columns are justified, with clear null semantics.
- [ ] Join tables have composite uniqueness (or PK) and FKs.
- [ ] Enum-like columns have a check or lookup table.
- [ ] Referential actions are intentional; cascade is limited to truly owned
      rows, and audit data is never cascaded away.
- [ ] Child FK columns used in joins or parent deletions are indexed.
- [ ] Uniqueness rules account for case sensitivity and soft-deleted rows.
- [ ] Constraints are tested with statements that should fail.
- [ ] Soft-deleted data has a retention, privacy, and query strategy.
