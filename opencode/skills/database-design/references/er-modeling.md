# ER modeling

Entity-relationship modeling describes what exists in the domain and how it
relates before committing to tables, indexes, or engines. Work at three
levels:

- **Conceptual**: entities, relationships, cardinality, optionality, and
  candidate identifiers. No tables, types, or keys yet.
- **Logical**: attributes, primary keys, foreign keys, and normalized
  structures, independent of a specific product.
- **Physical**: tables, column types, constraints, indexes, partitioning, and
  storage choices for the chosen engine.

Keep the conceptual model small enough to review with domain experts. Move
to logical and physical detail only after entities and relationships are
clear.

## Entities

- An entity type is a thing with identity, its own lifecycle, and attributes
  that describe it (for example Customer, Order, Shipment, Invoice).
- Nouns in requirements are candidates, not conclusions. Ask whether the
  concept has identity, is referenced by other concepts, or changes over
  time. Otherwise it may be an attribute or a value.
- Distinguish:
  - **Strong entity**: exists independently, has its own identifier (Order).
  - **Weak entity**: exists only with an owner and is identified partly by
    it (OrderLine depends on Order; ShipmentPackage depends on Shipment).
  - **Associative entity**: a relationship with its own attributes or
    identity, usually from a many-to-many relationship (Enrollment between
    Student and Course with grade and term).
  - **Reference or lookup data**: categories, statuses, currencies, regions.
    Small stable sets may become a check constraint or enum; sets that change
    independently or carry attributes deserve a table.
- Separate concepts that change at different rates or are owned by different
  actors. Do not merge Person and Customer merely because they share fields.
- Model history explicitly when it matters: effective-dated rows, status
  transitions with timestamps and actors, or append-only event tables. Decide
  whether the model stores current state only or also how it got there.

## Attributes

- **Simple attributes** map to columns (email, order date, quantity).
- **Composite attributes** such as address break into parts when the parts
  are queried or validated independently (street, city, postal code, country).
- **Derived attributes** (order total, remaining balance) are computed or
  cached only when needed for performance, and then with a stated rule for
  keeping them correct. Derived from what? Say so in the model.
- **Multivalued attributes** (a customer with several phone numbers) are 1NF
  violations as a single column and should usually become a child table.
  A JSON or array column is a deliberate alternative for values that are
  always read and written together and never queried relationally.
- **Optionality**: decide whether an attribute is required at creation, later,
  or never. Nullable columns need an agreed meaning for NULL ("not yet known"
  versus "not applicable" versus "cleared").
- **Sensitive attributes** (government IDs, payment details, health data)
  should be marked in the model with their retention and access rules, not
  discovered later.
- Common audit attributes: created at, updated at, created by, updated by,
  and a version for optimistic concurrency. Add them deliberately, with the
  same precision about time zones as other timestamps.

## Relationships

For every relationship, state the verb, cardinality, and optionality at both
ends. "One customer places zero or many orders; one order belongs to exactly
one customer."

- **Cardinality**: 1:1, 1:N, or M:N between entity instances. Verify with the
  domain owners using concrete examples in both directions.
- **Optionality / participation**:
  - Customer 1 — 0..N orders: an order must have a customer; a customer may
    have no orders.
  - Employee 0..1 — 0..1 ParkingSpace: both ends optional; be sure the model
    does not need a separate assignment history.
- **1:1 relationships**: often a sign that two concepts should be merged, or
  that an optional extension with a different lifecycle deserves its own
  table. Map 1:1 to a foreign key with a unique constraint on the side that
  must exist first.
- **1:N relationships**: add a foreign key on the many side. The foreign key
  is nullable only if the parent is optional.
- **M:N relationships**: create an associative table with foreign keys to
  both sides. The pair is usually the primary key or has a unique
  constraint; extra attributes (quantity, role, joined date) live there.
- **Recursive relationships**: the same entity on both sides (Employee
  manages Employee; Category has parent Category). Map with a nullable
  self-referencing foreign key or a separate closure/assignment table when
  many-to-many history is needed.
- **Identifying versus non-identifying**: a weak entity's foreign key is part
  of its primary key. If ownership is total and tightly coupled (Order and
  OrderLine), consider composite keys or `ON DELETE CASCADE`; otherwise give
  the child its own key and keep the foreign key for integrity.

Example sketch (cardinality and optionality in text form):

```text
Customer (1) ──< (0..N) Order (1) ──< (1..N) OrderLine (N) >── (1) Product
Order 0..1 ── 0..1 Shipment        Customer 1 ──< 0..N Address
```

## Mapping to logical and physical schemas

| Conceptual element | Logical mapping | Notes |
| --- | --- | --- |
| Strong entity | Table with a primary key | Choose surrogate, natural, or composite key deliberately |
| Weak / dependent entity | Table whose PK includes the owner FK, or own PK plus FK | Decide cascade and deletion rules explicitly |
| 1:N relationship | Foreign key on the many side | Nullable only if the relationship is optional |
| 1:1 relationship | FK with unique constraint on one side | Pick the mandatory side or merge if truly one concept |
| M:N relationship | Join table with FKs to both entities | Unique or PK on the pair; add relationship attributes |
| Multivalued attribute | Child table (or JSON/array by deliberate choice) | Child table supports indexing and constraints |
| Derived attribute | Computed, view, or cached column | Cached columns need a maintenance rule |

Subtype and supertype hierarchies (for example a Payment that may be a Card
Payment or Bank Transfer) have three common mappings:

- **Single table**: one table with a type column and nullable subtype
  columns. Simple reads; many nullable columns and weak subtype constraints.
- **Class table inheritance**: one table per type, subtype tables share the
  supertype primary key as a foreign key. Clean constraints; joins for every
  query.
- **Concrete table per type**: each subtype table carries all columns.
  Simple reads per type; shared columns duplicated and polymorphic foreign
  keys become awkward.

Pick based on whether subtypes share identity and relationships, how many
subtype-specific columns exist, and whether queries mostly need the common
view or a single type. For polymorphism across unrelated entities (comments
on several entity types), prefer explicit nullable foreign keys with a check
constraint, or a separate join table per target, over a generic
`entity_type` + `entity_id` pair that the database cannot enforce.

## Naming conventions

- Follow the project's existing convention first. If there is none, pick one
  and write it down:
  - table names singular or plural, consistently (for example `customer`,
    `order_item`);
  - `snake_case` identifiers, avoiding reserved words and engine-specific
    quoting surprises;
  - primary key `id` or `<entity>_id`; foreign key `<referenced_entity>_id`
    in singular/plural style that matches the table names;
  - relationship and join tables named for both sides or for the relationship
    (`customer_address`, `order_item`);
  - constraint names that encode type and columns (`pk_order`,
    `fk_order_customer`, `uq_customer_email`, `ck_order_total_nonnegative`).
- Use the same word for the same concept everywhere. Synonyms in names cause
  mapping bugs; define a glossary when the domain uses overloaded terms.

## ER review checklist

- [ ] Every entity has identity, attributes, and a lifecycle you can explain.
- [ ] Cardinality and optionality are stated and validated in both
      directions with domain examples.
- [ ] Many-to-many relationships have an associative table with the right
      unique constraint.
- [ ] Weak entities and cascading deletes are deliberate, not accidental.
- [ ] Multivalued and composite attributes are modeled deliberately.
- [ ] Derived and cached attributes have a correctness rule.
- [ ] Subtype mappings are chosen for query and constraint needs.
- [ ] History, audit, and retention requirements are represented.
- [ ] Names and abbreviations follow one documented convention.
- [ ] Sensitive data is marked with access, retention, and deletion rules.
