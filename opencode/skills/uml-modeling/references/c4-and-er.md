# C4 and ER diagrams

C4 and ER diagrams are not strict UML, but they answer questions that UML class diagrams often answer poorly: system-level architecture hierarchy and relational data structure. Label them by their own model type rather than calling them UML.

## C4 model

C4 zooms through four levels; create only the levels needed for the audience.

| Level | Question | Main elements |
| --- | --- | --- |
| Context | What is the system, who uses it, and what external systems does it talk to? | Person, software system, external system, relationships |
| Container | Which separately running applications or data stores make up the system, and how do they communicate? | Container (app, service, database, queue), technology, protocols |
| Component | What major components live inside one container and what are their responsibilities? | Component, interfaces, dependencies |
| Code | How is a component implemented (optional, usually generated from code)? | Classes, interfaces, modules |

Guidelines:

- Draw context first; do not jump to containers before the boundary and external dependencies are agreed.
- Name technologies and protocols only when verified; an unverified `HTTPS` or `Kafka` label is a claim about the system.
- Show relationships as directed labels with purpose and protocol, for example `Customer → Web App : places orders [HTTPS]`.
- Do not put every database table or internal helper in C4; that belongs in ER or class diagrams.
- Keep views consistent across levels: a container shown in level 2 should correspond to the scope of its component view in level 3.

### Mermaid C4 example (host version dependent)

```mermaid
C4Context
    title System Context for Order System
    Person(customer, "Customer", "Places and tracks orders")
    System(orderSystem, "Order System", "Manages orders and payments")
    System_Ext(payment, "Payment Gateway", "Authorizes card payments")
    System_Ext(email, "Email Provider", "Delivers receipts")

    Rel(customer, orderSystem, "Places orders", "HTTPS")
    Rel(orderSystem, payment, "Authorizes payments", "HTTPS")
    Rel(orderSystem, email, "Sends receipts", "HTTPS")
```

### Structurizr DSL sketch

Structurizr DSL separates the model from views, which keeps multiple C4 levels consistent:

```text
workspace {
  model {
    customer = person "Customer"
    orderSystem = softwareSystem "Order System" {
      web = container "Web App" "Browser UI" "React"
      api = container "Order API" "Order logic" "Node.js"
      db = container "Orders DB" "Order data" "PostgreSQL"
      web -> api "Calls API" "HTTPS"
      api -> db "Reads and writes" "SQL/TLS"
    }
    customer -> web "Uses" "HTTPS"
  }
  views {
    systemContext orderSystem {
      include *
      autoLayout lr
    }
    container orderSystem {
      include *
      autoLayout lr
    }
  }
}
```

C4-PlantUML is another common option when the repo already uses PlantUML; its macros require the C4-PlantUML library to be available to the renderer.

## ER diagrams

An ER diagram models entities, attributes, keys, and cardinalities for a data schema. Prefer ER over UML class when the primary question is tables, keys, optionality, and relationships; prefer class diagrams for behavior, inheritance, and domain operations.

### Crow's foot cardinality

| Mermaid end | Meaning | Reads as |
| --- | --- | --- |
| `\|\|` | exactly one | one and only one |
| `o\|` | zero or one | zero or one |
| `}\|` | one or more | one or more |
| `}o` | zero or more | zero or more |

Read `CUSTOMER ||--o{ ORDER : places` as "one customer places zero or more orders, and each order belongs to exactly one customer". Put the cardinality next to the entity it counts, and verify the sentence aloud.

### Mermaid example

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_LINE : contains
    PRODUCT ||--o{ ORDER_LINE : "appears in"

    CUSTOMER {
        uuid id PK
        string email UK
        string name
    }
    ORDER {
        uuid id PK
        uuid customer_id FK
        date placed_at
        string status
    }
    ORDER_LINE {
        uuid order_id PK,FK
        uuid product_id PK,FK
        int quantity
        decimal unit_price
    }
    PRODUCT {
        uuid id PK
        string sku UK
        decimal price
    }
```

### PlantUML example

```plantuml
@startuml
entity CUSTOMER {
  * id : uuid <<PK>>
  --
  email : string <<UK>>
  name : string
}
entity ORDER {
  * id : uuid <<PK>>
  --
  customer_id : uuid <<FK>>
  placed_at : date
  status : string
}
entity ORDER_LINE {
  * order_id : uuid <<PK, FK>>
  * product_id : uuid <<PK, FK>>
  --
  quantity : int
  unit_price : decimal
}
entity PRODUCT {
  * id : uuid <<PK>>
  --
  sku : string <<UK>>
  price : decimal
}

CUSTOMER ||--o{ ORDER
ORDER ||--|{ ORDER_LINE
PRODUCT ||--o{ ORDER_LINE
@enduml
```

### Mapping to a relational schema

- A one-to-many relationship generally becomes a foreign key on the "many" side.
- A one-to-one relationship can place a unique foreign key on the optional or dependent side.
- A many-to-many relationship becomes a junction (associative) table with foreign keys to both sides and any relationship attributes, such as `quantity`.
- Optionality determines `NOT NULL` and nullable foreign keys; explicitly document whether orphan rows are prevented or allowed.
- A weak or identifying relationship means the child's primary key includes the parent key, as with `ORDER_LINE` above.

For normalization, indexes, and migration choices, coordinate with the `database-design` skill.
