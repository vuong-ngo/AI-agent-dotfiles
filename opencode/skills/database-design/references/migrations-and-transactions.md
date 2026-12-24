# Migrations and transactions

Schema changes and data changes must be safe for both the old and the new
application code while a deployment is in progress. Treat production
migrations as operational changes: back up first, rehearse on production-sized
data, and have a rollback or forward-fix plan.

## Expand-contract pattern

Use expand-contract (also called parallel change) for non-trivial schema
changes. Never assume the schema and the code switch at the same instant.

1. **Expand**: add the new nullable column, table, or index without removing
   or changing existing structures. Deploy this migration first; old code
   keeps working because the change is additive.
2. **Migrate**: deploy new code that writes to both old and new structures
   (or reads the old and computes the new), backfill existing rows in
   batches, and keep new writes synchronized. Add constraints once data is
   clean.
3. **Switch**: read from the new structure, verify results and metrics.
   Keep old writes during the transition so rollback of the application is
   safe.
4. **Contract**: after the new code is stable and old code is fully retired,
   drop the old column or table and clean up compatibility code in a later
   release.

Rules that follow from this:

- Renames are destructive: an in-place column rename breaks old code as soon
  as the migration runs. Add the new column, copy, switch, then drop.
- Changing a column type in place is usually a table rewrite and can break
  old queries. Add a new column with the new type and backfill instead.
- Adding `NOT NULL` or a `CHECK` to an existing column validates current
  rows. Add constraints after data is backfilled and, where supported, add
  them as not validated and validate separately to shorten the lock window.
- Deploying the migration before the application is the safe default for
  additive changes. For contract steps, deploy application code that stops
  using the old structure first.
- Every temporary compatibility path has an owner and a removal trigger.

## Backfills

- Run data backfills as a separate, resumable job, not inside the schema
  migration transaction.
- Batch by primary key or indexed cursor (`WHERE id > :last ORDER BY id
  LIMIT :batch`), commit each batch, and throttle to protect replication lag
  and I/O. Avoid offset-based batching, which gets slower and can skip or
  duplicate rows.
- Make each batch idempotent and safe to rerun: `UPDATE ... WHERE new_col IS
  NULL`, deterministic transformations, no side effects on external systems.
- Handle concurrent writes: either backfill happened after dual-writes
  started, or use the same transformation in a trigger or application write
  path so new rows are not missed.
- Track progress, log counts, and verify with spot checks, row counts, and
  invariant queries after completion. Keep a record of the starting point
  for re-runs.

## Locks and online DDL cautions

- Most DDL takes locks: adding columns, adding constraints, creating indexes,
  changing types, and dropping columns can acquire `ACCESS EXCLUSIVE`
  (PostgreSQL) or metadata locks (MySQL) or schema modification locks (SQL
  Server).
- A short lock can still queue: once a DDL statement waits behind a long
  query, every new query may wait behind the DDL. Set lock timeouts where
  supported and retry DDL later instead of letting it queue.
- Online/concurrent index creation: PostgreSQL `CREATE INDEX CONCURRENTLY`,
  MySQL online DDL options (`ALGORITHM=INPLACE, LOCK=NONE` where the
  operation permits), SQL Server `ONLINE = ON` (edition-dependent). These
  reduce blocking, not resource usage, and have their own failure and retry
  behavior. Verify exact syntax, supported operations, and limits for your
  engine and version; run on a copy first.
- Index builds and type changes compete for I/O. Schedule them off-peak and
  monitor. SQLite has no online build mode; writes wait on schema changes.
- Avoid mixing DDL and heavy DML in one transaction.

## Transactional DDL and rollback

- **Transactional DDL**: PostgreSQL, SQLite, and SQL Server allow most DDL to
  roll back as part of a transaction. MySQL commits implicitly before and
  after each DDL statement; current releases have atomic DDL for individual
  statements, but a failed multi-statement migration cannot be rolled back
  across DDL. Verify your version's behavior before relying on it.
- Roll back uncommitted transactions; for committed schema changes in
  engines with non-transactional DDL, write and test the inverse migration or
  forward-fix before applying.
- Backups: confirm recent verified backups or point-in-time recovery exist
  before destructive work. A logical dump is slow to restore; know actual
  recovery time.
- Destructive operations (dropping columns or tables, deleting rows, large
  updates) need explicit approval, a verified backup or archive, and a
  matching restore procedure.

## Transactions, isolation, and anomalies

ACID properties rely on constraints and transactions. Choose isolation by
the anomalies you must prevent.

| Anomaly | What happens | Prevented by |
| --- | --- | --- |
| Dirty read | Reading another transaction's uncommitted data | Read Committed and above |
| Non-repeatable read | Rereading a row returns a different committed value | Repeatable Read / Snapshot, Serializable |
| Phantom read | Rerunning a query returns new rows satisfying the predicate | Serializable (often snapshot-based in modern engines) |
| Lost update | Two read-modify-write transactions overwrite each other | Row locks, optimistic version checks, or Serializable |
| Write skew | Two transactions read overlapping data and write disjoint rows that together break an invariant | Serializable isolation or explicit locking of the read set |
| Read skew | One transaction sees mutually inconsistent snapshots | Snapshot isolation / Repeatable Read in MVCC engines |

Standard isolation levels:

- **Read Uncommitted**: allows dirty reads per the standard; some engines
  (PostgreSQL, SQL Server in practice) behave like Read Committed. Do not
  rely on dirty reads existing.
- **Read Committed**: each statement sees a new committed snapshot; subject
  to non-repeatable reads, phantoms, and write skew.
- **Repeatable Read**: statements in a transaction see a stable snapshot in
  most MVCC engines; still allows some anomalies (write skew) and gap-lock
  behavior varies. SQLite serializes writers and gives a stable read snapshot
  in WAL mode; concurrent writes still need retry.
- **Serializable**: strongest guarantee; implements via predicate locking or
  serializable snapshot validation. Expect serialization failures under
  contention and implement retries.

Defaults differ: PostgreSQL defaults to Read Committed, MySQL InnoDB to
Repeatable Read, SQL Server to Read Committed (snapshot behavior depends on
database options), SQLite serializes writes. Verify the current behavior for
your engine and settings.

## Concurrency control in practice

- **Optimistic locking**: add a version column or compare `updated_at`;
  `UPDATE ... WHERE id = :id AND version = :v` returns zero rows on conflict.
  Use for low-contention edits; return a conflict to the caller or reload.
- **Pessimistic locking**: select the row for update (`SELECT ... FOR UPDATE`
  in PostgreSQL and MySQL; SQLite holds a write lock for the transaction;
  SQL Server uses locking hints) when read-modify-write must not interleave.
  Keep the locked set small and the transaction short to avoid contention and
  deadlocks.
- **Atomic conditional updates**: encode invariants in one statement
  (`UPDATE accounts SET balance = balance - :amt WHERE id = :id AND balance
  >= :amt`) and check affected rows. Avoid read-then-write when a single
  statement can enforce the rule.
- **Unique constraint plus retry**: for "insert if absent", rely on a unique
  constraint and handle the duplicate error instead of check-then-insert.
- **Idempotency**: external side effects (payments, emails, webhooks) need an
  idempotency key stored in the database, or a transactional outbox recording
  the intent in the same transaction as the state change and delivering it
  afterward with retries and deduplication.
- **Deadlocks**: order lock acquisition consistently, keep transactions
  short, use lower isolation where sufficient, and catch deadlock/serialization
  errors to retry the whole transaction with backoff and jitter and a limit.
  Deadlock retries must be safe to repeat, so avoid non-idempotent side
  effects inside transactions.
- Never hold transactions open across network calls, user input, or long
  computations. Use sagas or state machines with explicit intermediate
  states for long-running workflows.

## Migration checklist

- [ ] Old and new application versions both work during the rollout
      (expand-contract).
- [ ] Backup or point-in-time recovery verified before destructive steps.
- [ ] Migration rehearsed on a production-sized copy; duration and locks
      measured.
- [ ] Lock timeouts, retry, or resumable steps planned for DDL and backfills.
- [ ] Backfill batched, throttled, idempotent, and resumable, with
      verification queries.
- [ ] Concurrent writes covered by dual-write, trigger, or replay.
- [ ] Reverse migration or forward-fix written and tested; rollback steps
      explicit.
- [ ] Constraints validated and tested with violating inserts.
- [ ] Cleanup of old columns, tables, and compatibility code scheduled with
      an owner.
