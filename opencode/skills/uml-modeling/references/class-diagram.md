# Class diagrams

Use a class diagram when the question is about static structure: types, attributes, operations, interfaces, inheritance, and how instances relate. It is the right default for object-oriented design and domain models. Prefer an ER diagram when the main concern is database schema and cardinality; prefer a component or C4 diagram when the question is about deployable units or architecture.

## Core notation

- **Classifier box:** name compartment, attribute compartment, operation compartment. Empty compartments may be hidden. Abstract class names are italic or marked `{abstract}`; static features are underlined.
- **Visibility:** `+` public, `-` private, `#` protected, `~` package.
- **Interface:** `<<interface>>` classifier or lollipop notation (ball). An enumerated type uses `<<enumeration>>` with literals.
- **Multiplicity:** written near the class it constrains: `1`, `0..1`, `*` (`0..*`), `1..*`, or a range such as `2..5`.
- **Role and association names:** a small filled triangle can show reading direction; role names at line ends describe how the class is seen from the other end.
- **Packages/namespaces:** optional grouping; nesting is a namespace relationship, not automatically composition.
- **Notes, stereotypes, constraints:** `<<stereotype>>`, `{constraint}`, and notes add detail; they do not replace the core relationship notation.
- **Association class:** a class attached to an association by a dashed line when the link itself carries attributes or behavior (for example `Enrollment` between `Student` and `Course`). Syntax support varies by tool; PlantUML supports classes and links, Mermaid needs a workaround or an explicit intermediate class.

## Relationships and notation

| Relationship | UML line and ends | Meaning | Mermaid | PlantUML |
| --- | --- | --- | --- | --- |
| Association | solid line; open arrowhead optional | structural link between instances; arrow means navigable in that direction | `A --> B : label` or `A -- B` | `A --> B : label` or `A -- B` |
| Aggregation | solid line, hollow diamond at the whole | shared ownership; parts can belong to several wholes | `Whole o-- "0..*" Part` | `Whole "1" o-- "0..*" Part` |
| Composition | solid line, filled diamond at the whole | exclusive ownership; parts belong to one whole and usually share its lifecycle | `Whole *-- "1..*" Part` | `Whole "1" *-- "1..*" Part` |
| Generalization (inheritance) | solid line, hollow triangle at the superclass | is-a; subclass is substitutable for the superclass | `Parent <|-- Child` | `Parent <|-- Child` |
| Realization | dashed line, hollow triangle at the interface or supplier | a class implements a contract | `Impl ..|> Interface` | `Interface <|.. Impl` |
| Dependency | dashed line, open arrowhead at the supplier | transient use: call, create, import, parameter, or local use | `Client ..> Supplier` | `Client ..> Supplier` |

Read multiplicities explicitly. In `Customer "1" --> "0..*" Order : places`, one customer may place zero or more orders, and each order is placed by exactly one customer. Do not attach a meaning to a plain association's missing arrow beyond the model being unspecified; if direction matters for the design, state it.

## Mermaid example

```mermaid
classDiagram
    class Customer {
        +String id
        +String email
    }
    class Order {
        +String id
        +total() Money
        +submit() void
    }
    class OrderLine {
        -int quantity
        +subtotal() Money
    }
    class Product {
        +String sku
        +Money price
    }
    class PaymentMethod {
        <<interface>>
        +authorize(amount) bool
    }
    class CreditCard {
        -String last4
        +authorize(amount) bool
    }
    class OrderService {
        +placeOrder(customerId) Order
    }

    Customer "1" --> "0..*" Order : places
    Order "1" *-- "1..*" OrderLine : contains
    OrderLine "0..*" --> "1" Product : references
    CreditCard ..|> PaymentMethod : realizes
    OrderService ..> Order : creates
```

## PlantUML example

```plantuml
@startuml
hide empty members
skinparam classAttributeIconSize 0

class Customer {
  +id : String
  +email : String
}
class Order {
  +id : String
  +total() : Money
  +submit() : void
}
class OrderLine {
  -quantity : int
  +subtotal() : Money
}
class Product {
  +sku : String
  +price : Money
}
interface PaymentMethod {
  +authorize(amount : Money) : bool
}
class CreditCard {
  -last4 : String
  +authorize(amount : Money) : bool
}
class OrderService {
  +placeOrder(customerId : String) : Order
}

Customer "1" --> "0..*" Order : places
Order "1" *-- "1..*" OrderLine : contains
OrderLine "0..*" --> "1" Product : references
PaymentMethod <|.. CreditCard
OrderService ..> Order : creates
@enduml
```

## Common mistakes

- Using composition for every field or collection. Use it only when the whole exclusively owns the parts and lifecycle dependency is real; a plain association with multiplicity is often enough.
- Omitting multiplicities where the business rule matters, or placing the multiplicity at the wrong end. Say the sentence aloud and check which class is being counted.
- Treating association arrowheads as data flow. In class diagrams, open arrowheads on solid lines mean navigability; data flow belongs in activity, sequence, or dependency views.
- Using a dashed dependency arrow for a structural association, or forgetting the dashed line and hollow triangle for realization.
- Modeling every getter, setter, or database column as a class member. Keep only members that help the question.
- Applying inheritance where a role or composition fits, or claiming inheritance when a subtype is not substitutable for the superclass.
- Mixing a domain model with a detailed implementation model in one crowded diagram; split by viewpoint.
- Treating an association class or N-ary association as a simple binary link when the relationship itself carries data.

## Review checklist

- [ ] Every box is a class, interface, enumeration, or other classifier, with a clear kind.
- [ ] Every association has a name or role where ambiguity exists, and multiplicities on both ends when relevant.
- [ ] Diamonds are at the whole; hollow diamonds are aggregation, filled diamonds are composition.
- [ ] Triangles are at the superclass or interface; realization lines are dashed.
- [ ] Dependencies are dashed with open arrowheads and are truly transient uses.
- [ ] Inheritance passes the is-a and substitutability test; interfaces are contracts, not utility classes.
- [ ] Names, operations, and multiplicities match the stated domain rules; no invented members.
- [ ] The diagram answers the original question at an appropriate abstraction level, and is readable without a magnifier.
