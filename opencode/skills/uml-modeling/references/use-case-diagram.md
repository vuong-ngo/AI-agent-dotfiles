# Use case diagrams

Use a use case diagram when the question is about who interacts with a system and what goals the system supports for them. It gives a boundary-level view of functionality and actors, not a workflow or a design of internal classes. Prefer an activity diagram for step-by-step flow, a sequence diagram for message ordering, or C4 context for system-to-system relationships.

## Core notation

- **Actor:** a stick figure or a classifier with `<<actor>>`; an actor is a role played by a person, external system, or device, not a specific individual or user account.
- **System boundary:** a rectangle enclosing the use cases; the name names the system under discussion. Anything outside is part of the environment.
- **Use case:** an oval named with a verb phrase describing an observable result of value to an actor, for example `Place order` rather than `Validate cart`.
- **Association:** solid line between an actor and a use case; it shows participation, not sequence, direction of data flow, or frequency. An arrowhead may show which side initiates, but many models omit it.
- **Include:** dashed line with an open arrowhead, labeled `<<include>>`, pointing from the base use case to the included use case. The base always executes the included behavior; use it to factor common mandatory behavior.
- **Extend:** dashed line with an open arrowhead, labeled `<<extend>>`, pointing from the extending use case to the base use case. The base does not require the extension; an extension condition is written as a note or constraint on the arrow.
- **Generalization:** solid line with a hollow triangle pointing from the more specific actor or use case to the more general one; the child inherits behavior and participation in associations.

| Relationship | Direction of arrow | When to use |
| --- | --- | --- |
| `<<include>>` | base → included | mandatory shared sub-behavior, always invoked by the base |
| `<<extend>>` | extension → base | conditional or optional behavior added at an extension point |
| Generalization | specific → general | an actor or use case is a specialization of another |

A reliable reading test: "A includes B" means every execution of A performs B. "B extends A" means A may be augmented by B under a stated condition. If the arrow points the other way from that sentence, it is wrong.

## Mermaid example

Mermaid's `usecase-beta` support depends on the host version; verify rendering before relying on it. Many Markdown hosts do not render it yet, so PlantUML is the safer default for publishable use case diagrams.

```mermaid
usecase-beta
    actor Customer
    actor SupportAgent
    actor PaymentGateway

    rectangle "Order System" {
        usecase("Place order") as PlaceOrder
        usecase("Pay for order") as PayOrder
        usecase("Apply discount") as ApplyDiscount
        usecase("Cancel order") as CancelOrder
        usecase("Authenticate customer") as Auth
    }

    Customer --> PlaceOrder
    Customer --> CancelOrder
    Customer --> Auth
    PlaceOrder ..> PayOrder : <<include>>
    PayOrder ..> PaymentGateway
    ApplyDiscount ..> PayOrder : <<extend>>
    SupportAgent --> CancelOrder
    SupportAgent --> ApplyDiscount
```

## PlantUML example

```plantuml
@startuml
left to right direction
skinparam actorStyle awesome

actor "Customer" as Customer
actor "Support Agent" as Agent
actor "Payment Gateway" as Gateway

rectangle "Order System" {
  usecase "Place order" as PlaceOrder
  usecase "Pay for order" as PayOrder
  usecase "Apply discount" as ApplyDiscount
  usecase "Cancel order" as CancelOrder
  usecase "Authenticate customer" as Auth
}

Customer --> PlaceOrder
Customer --> CancelOrder
Customer --> Auth
Agent --> CancelOrder
Agent --> ApplyDiscount
PayOrder --> Gateway

PlaceOrder ..> PayOrder : <<include>>
PlaceOrder ..> Auth : <<include>>
ApplyDiscount ..> PayOrder : <<extend>>
@enduml
```

## Common mistakes

- Reversing `<<include>>` or `<<extend>>` arrows; remember that `<<include>>` points to the mandatory part and `<<extend>>` points to the base.
- Using `<<include>>` for optional behavior or `<<extend>>` for a step that always runs.
- Writing use cases as low-level UI actions such as `Click submit` or internal operations such as `Hash password` instead of actor-valued goals.
- Placing internal implementation components inside the system boundary as actors; actors are external roles, not services you own.
- Indicating chronological order with actor-to-use-case arrows; a use case diagram has no time axis.
- Modeling every actor and use case in one giant boundary without grouping or splitting by subsystem.
- Confusing generalization of actors with an association: a role hierarchy uses the hollow triangle, not a plain line.
- Drawing `<<extend>>` without documenting the extension condition and extension point.

## Review checklist

- [ ] Every oval states a goal or observable result of value to an actor.
- [ ] Actors are roles outside the system boundary, including external systems where relevant.
- [ ] System boundary is named and includes only use cases belonging to that system.
- [ ] `<<include>>` arrows point base → included and represent mandatory behavior.
- [ ] `<<extend>>` arrows point extension → base, are truly conditional, and state the condition.
- [ ] Generalization triangles point from specific to general.
- [ ] Associations connect actors to the use cases they actually participate in, with no implied ordering.
- [ ] The diagram answers "who does what with the system" without trying to show flow or internal design.
