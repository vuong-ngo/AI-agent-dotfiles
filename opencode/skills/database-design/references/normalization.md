# Normalization and deliberate denormalization

Normalization keeps each fact in one place so that inserts, updates, and
deletes cannot leave the database holding contradictory versions of the
truth. Normalize first to a clear logical schema; denormalize afterward as an
explicit, documented performance or modeling decision.

## Functional dependency

An attribute B is functionally dependent on a set of attributes A (written
A → B) when, at any point in time, each combination of A values is associated
with at most one B value. "Order → customer name" means an order has one
customer name. Dependencies come from the business rules, not from the
current rows.

## Normal forms

- **1NF (first normal form)**: every row is unique (a primary key exists or
  is implied), and every column holds a single atomic value from the domain.
  No repeating groups, no comma-separated lists, no "phone1, phone2, phone3"
  columns, no repeating column groups.
- **2NF**: in 1NF and every non-key attribute is fully functionally dependent
  on the whole primary key. Applies when the key is composite; remove partial
  dependencies (an attribute that depends only on part of the key).
- **3NF**: in 2NF and no non-key attribute transitively depends on the key
  through another non-key attribute. For example, `order(customer_id,
  customer_email)` violates 3NF if email belongs to the customer.
- **BCNF (Boyce-Codd)**: every determinant is a candidate key. BCNF is
  stricter than 3NF in the rare case where overlapping candidate keys exist;
  a dependency X → Y can hold where X is not a superkey even though Y is part
  of a candidate key. Split the relation into two projections to reach BCNF
  unless a documented reason justifies keeping it.
- **4NF / 5NF** address multivalued and join dependencies. They matter mainly
  when independent multivalued facts are mixed in one table; resolve those by
  splitting into separate tables rather than memorizing the definitions.

Most transaction schemas in third normal form or BCNF are healthy. Higher
normal forms are rarely needed; do not spend time there unless a concrete
anomaly remains.

## Anomalies normalization prevents

- **Insert anomaly**: cannot add a fact without inventing unrelated data
  (cannot add a new customer until they place an order).
- **Update anomaly**: the same fact is stored in several rows, so a change
  must touch all of them or the data disagrees.
- **Delete anomaly**: deleting one row destroys an unrelated fact (deleting
  the last order erases the customer's address and history).

## Worked example

```text
order(order_id, order_date, customer_id, customer_email, product_sku,
      product_name, unit_price, quantity, line_total)
```

Problems: customer email repeats per order and depends on `customer_id`
(transitive dependency → 3NF violation). Product name depends on
`product_sku`, not on the order key. `line_total` is derived. A multi-product
order needs multiple rows with repeated header data, or a list in one column
(1NF violation).

Split into facts with one subject each:

```text
customer(customer_id, email, ...)
product(product_sku, name, unit_price, ...)
order(order_id, order_date, customer_id, ...)
order_line(order_id, product_sku, quantity, unit_price_at_sale, ...)
```

Notes on the result: `unit_price_at_sale` is stored on order_line on purpose
because price changes over time and the historical order must not change;
`line_total` is computed by a query or view unless measured performance
requires a cached copy with an invariant. A product price snapshot is not a
normalization violation because it is a different fact (price charged) from
the current catalog price.

## Denormalization: when and how

Denormalization means storing derived or duplicated data to make reads
faster or to model something intentionally. Use it only when the reason is
concrete: a measured query cost, a required snapshot, or a bulk read/write
imbalance you cannot fix with indexes, query rewriting, or partitioning.

Legitimate cases:

- **Historical snapshots**: price, address, or tax rate at the time of a
  transaction. This is usually not redundant at all; it is a distinct fact.
- **Derived aggregates**: counters, running totals, average ratings, last
  activity timestamps to avoid expensive aggregation on every read.
- **Read-optimized projections**: tables reshaped for a list or report view,
  including CQRS read models.
- **Materialized views and rollups**: maintained by the database engine or a
  scheduled job for analytics and dashboards.
- **Search or document indexes**: full-text engines, JSON documents for
  aggregated details read as a whole.
- **Wide rows for hot paths**: joining a few one-to-one columns into a
  frequently read table after measuring join cost.

Costs to accept and manage:

- Writes update more than one place and must stay consistent under failure
  and concurrency.
- Constraints cannot always express invariants across copies; enforcement
  moves to transactions, triggers, or background reconciliation.
- Extra storage, index maintenance, and vacuum or bloat concerns.
- Rebuilds and backfills for new or drifted data.

Rules when you denormalize:

1. Name the source of truth and the derived copy.
2. State the invariant and how it is enforced (same transaction, trigger,
   atomic increment, periodic rebuild).
3. Document freshness: is the copy exact or eventually consistent, and how
   stale can it be?
4. Provide a rebuild path and a way to detect drift (reconciliation job or
   check).
5. Measure before and after. Remove the copy if the original cost was not
   real.

Materialized views: convenient for expensive aggregations, but they hold
stale data until refreshed (or updated by triggers, which shifts the cost to
writes). Decide refresh cadence, whether concurrent refresh is available in
your engine, and how readers tolerate staleness. Indexes on materialized
views are engine-specific; verify with documentation.

JSON columns: use them for schemaless payloads from external systems, sparse
properties that are always read together, or settings objects, not as an
excuse to avoid schema design. Values you filter, join, enforce, or update
individually belong in relational columns (possibly with generated columns
and indexes over extracted JSON fields where supported).

## Review checklist

- [ ] Each table describes one subject; each fact appears once.
- [ ] Composite keys have no partial dependencies (2NF).
- [ ] Non-key attributes do not depend on other non-key attributes (3NF).
- [ ] Every determinant is a candidate key, or exceptions are documented
      (BCNF).
- [ ] No repeating groups or comma-separated lists in columns (1NF).
- [ ] Derived values are either computed or explicitly cached with an
      enforcement and rebuild rule.
- [ ] Historical facts (price, address, status at time) are stored
      deliberately rather than read from current tables.
- [ ] Each denormalized copy or materialized view has an owner, freshness
      expectation, and rebuild path.
- [ ] JSON columns contain values never needed individually in predicates,
      joins, or constraints, or else use generated columns and indexes.
