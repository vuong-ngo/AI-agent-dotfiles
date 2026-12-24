# Indexes and queries

Indexes exist to serve queries. Collect the queries that matter, look at the
plans, then index. Adding indexes by intuition from the schema usually
produces unused indexes that slow down writes.

## What a B-tree index does

- Most relational engines use a B-tree (or B+tree) index by default. Keys
  are stored in sorted order, so the index serves both lookups and ordered
  reads.
- A **composite index** on `(a, b, c)` can efficiently serve predicates on
  the leading prefix: `a`, `a AND b`, `a AND b AND c`. A predicate on `b`
  alone cannot use the index efficiently (unless the engine supports skip
  scans, which is version- and engine-specific).
- Column order: put columns compared for **equality** first, then the column
  used for a **range** or `ORDER BY`, then additional included columns.
  Columns used only for unfiltered output can be added as `INCLUDE` columns
  where supported, letting the engine answer from the index alone.
- One index with three columns usually beats three single-column indexes, and
  it is cheaper to maintain. Remove single-column indexes that are prefixes
  of a composite index.
- Indexes speed reads but every `INSERT`, `UPDATE` of indexed columns, and
  `DELETE` must maintain them. Indexed columns and index count affect write
  throughput and storage.

## Index types and when they fit

| Type | Serves | Cautions |
| --- | --- | --- |
| B-tree | Equality, ranges, sorting, prefix matching | Default choice; not for leading-wildcard text or arbitrary JSON paths |
| Composite B-tree | Multi-column predicates and ordering | Leftmost-prefix rule; order columns by equality, then range/sort |
| Covering / index-only | Query answered from index columns | Larger indexes; only with the columns the query actually needs |
| Partial / filtered | Rows matching a fixed predicate (for example active rows, open orders) | Query must include a predicate the planner can match; engine-specific syntax |
| Unique | Enforces business uniqueness | Also an index; duplicates and NULL behavior follow the engine |
| Expression / functional | Queries that filter on an expression, for example lower(email) | Query must use a matching expression; verify planner support |
| Hash | Equality only, usually in memory | Rarely needed on modern engines with B-tree; check engine support |
| Full-text | Word and relevance search | Tokenization, stemming, language settings; far more than LIKE |
| GIN / GiST / inverted | Arrays, JSONB, ranges, geometry, text search | Engine-specific; know operator classes and write cost |
| BRIN / block-range | Very large append-only tables with correlated physical order | Engine-specific; useful only with physically clustered data |

Full-text search, JSON indexing, and specialized index types differ heavily
by engine and version. Confirm capabilities and syntax in that engine's
current documentation before relying on them.

## Selectivity and statistics

- **Selectivity** is the fraction of rows a predicate passes. An index is
  most useful when the predicate matches a small fraction of rows; an index
  on a boolean column alone rarely helps because it matches half the table
  and random I/O costs more than a scan.
- **Cardinality** is the number of distinct values. Low-cardinality columns
  work as leading columns when combined with a selective equality column
  and when the queries always include that column (for example `tenant_id`
  or `status = 'open'` in composite or partial indexes).
- Correlated columns (city and postal code) make independent selectivity
  estimates wrong. Extended statistics help on engines that support them;
  otherwise rewrite or index for the real predicate combination.
- The planner relies on statistics and histograms. Keep auto-analyze enabled;
  after large bulk loads run the engine's statistics command (`ANALYZE` in
  PostgreSQL/MySQL/SQLite; `UPDATE STATISTICS` in SQL Server) and re-check
  plans. Skewed data and stale statistics are common causes of bad joins.
- Do not index a column just because it exists. Index because a measured
  query shape needs it.

## Predicates that prevent index use

These patterns commonly force scans or poor index use; exact behavior
depends on the engine:

- Wrapping the indexed column in a function or arithmetic:
  `WHERE date(created_at) = '2026-01-01'` (rewrite as a range on the raw
  column, or add an expression index if it is frequent).
- Implicit type conversion or mismatched types/collations between joined
  columns, or between a parameter and the column.
- Leading wildcard `LIKE '%term'`; use a prefix pattern, trigram/full-text
  index where supported, or a search engine.
- `OR` across different columns can block index use; sometimes a `UNION`
  of two indexed queries plans better.
- `NOT`, `<>`, `NOT IN`, and `IS NOT NULL` are often poor index candidates;
  `NOT IN` with a NULL in the list also returns no rows unexpectedly.
- Expressions on the column in `ORDER BY` or `GROUP BY` (use matching
  expression indexes or restructure).
- Very large `OFFSET` values: the engine still walks and discards skipped
  rows.

## Reading query plans

Use the real plan tool for your engine, on representative data and
parameters, never on an empty test table:

| Engine | Typical tools |
| --- | --- |
| PostgreSQL | `EXPLAIN`; `EXPLAIN ANALYZE`; add `BUFFERS` where supported |
| MySQL / MariaDB | `EXPLAIN`, `EXPLAIN ANALYZE`; optimizer trace for deep dives |
| SQLite | `EXPLAIN QUERY PLAN` |
| SQL Server | Actual execution plan; `SET STATISTICS IO, TIME ON`; `SET SHOWPLAN_*` |

Look for:

- Sequential or full table scans on large tables for selective queries.
- Large gaps between estimated and actual row counts (statistics, bad
  correlations, or mis-estimated functions).
- Nested loop joins whose inner side is scanned many times without an index.
- Expensive sorts or hash joins that spill to disk, especially under memory
  limits.
- Index scans walking far more rows than returned (low selectivity or wrong
  column order).
- Bitmap or heap fetches that dominate; covering indexes may help.
- Implicit conversions or mismatched operators shown in predicate details.
- With `ANALYZE`, wait time from locks or I/O; compare plans before and after
  each change.

Optimize the query and schema first (fetch fewer rows, add the right
composite index, fix predicates) before reaching for hints or planner
settings; hints are version- and engine-specific and become stale.

## Query patterns that cause trouble

- **N+1 queries**: one query to get a list, then one query per item to load
  relations. Detect in query logs or tracing, then fix with a join, a batched
  `IN` query, or a data-loader that batches per request.
- **Over-fetching**: `SELECT *` pulls large or unused columns and blocks
  index-only reads. Select only needed columns.
- **Deep OFFSET pagination**: `OFFSET 100000` makes the database walk
  100,000 rows. Use key-set (cursor) pagination ordered by a unique tie
  breaker:

```sql
-- Generic SQL; verify row-value and LIMIT syntax for your engine
SELECT id, created_at, status
FROM orders
WHERE customer_id = :customer_id
  AND (created_at, id) < (:last_created_at, :last_id)
ORDER BY created_at DESC, id DESC
LIMIT :page_size;
```

  Some engines do not support row-value comparisons directly; expand the
  predicate to explicit `(created_at < :t OR (created_at = :t AND id < :id))`
  or verify support. Index `(customer_id, created_at, id)` serves this query.
  For arbitrary page jumps, keep OFFSET for small pages or use a different
  product approach.
- **Unbounded queries in application code**: always paginate or stream
  large result sets; set a maximum page size.
- **Counting everything**: `COUNT(*)` on large filtered sets is expensive;
  maintain counters or estimates where approximate numbers are acceptable.
- **Unindexed joins**: join columns on the inner side need indexes; check
  both sides of every frequent join and foreign key.
- **Functions on join keys or filters**: normalize values or index the
  expression.
- **Transactions holding open scans**: streaming results while inside a
  transaction holds locks or snapshots longer than necessary.

## Index lifecycle

- Name indexes consistently, for example `ix_<table>_<columns>` and
  `uq_<table>_<columns>`; follow project conventions if they exist.
- Cover foreign keys with indexes when parent rows are deleted or updated or
  when queries join through them. Some engines create these automatically;
  others do not.
- Remove duplicate and unused indexes. Monitor index usage statistics or query
  logs over a full workload cycle before dropping; verify no query plan
  depends on the index.
- Watch bloat and fragmentation on high-churn indexes. Reindex or rebuild as
  your engine recommends, during low-traffic windows and aware of locks.
- Prefer partial indexes for fixed subsets (recent rows, active records,
  non-null values) and expression indexes for stable expression predicates.
- Revisit indexes after access patterns change. An index chosen for a
  removed feature is pure write overhead.

## Worked index derivation

Queries:

```sql
SELECT id, total FROM orders WHERE customer_id = :c AND status = 'open' ORDER BY created_at DESC;
SELECT id, total FROM orders WHERE status = 'open' ORDER BY created_at DESC LIMIT 20;
UPDATE orders SET status = 'closed' WHERE id = :id;
```

Candidate indexes: `(customer_id, status, created_at)` for the first query,
a partial index on `status = 'open'` with `(created_at)` for the second query
plus it can serve the first, and the primary key already serves the update.
Composite order: equality columns (`customer_id`, `status`) before the range
or sort column (`created_at`). Whether to keep both indexes depends on the
measured query mix; confirm each with a plan before and after.

## Review checklist

- [ ] Every frequent query shape has an index or a justified reason to scan.
- [ ] Composite index column order matches equality, then range or sort.
- [ ] No redundant single-column indexes duplicating composite prefixes.
- [ ] Foreign key and join columns are indexed where needed.
- [ ] Low-cardinality columns are not indexed alone without a demonstrated
      benefit.
- [ ] Predicates are sargable; no accidental casts, functions, or leading
      wildcards on indexed columns.
- [ ] Plans were checked on realistic data with estimated and actual rows.
- [ ] Pagination is bounded; large lists use key-set pagination or streaming.
- [ ] N+1 patterns are ruled out in the main code paths.
- [ ] New indexes are justified by measured queries and their write cost is
      acknowledged.
