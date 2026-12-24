# Component and deployment diagrams

Use a **component diagram** for the static organization of software modules, libraries, services, interfaces, and provided/required contracts. Use a **deployment diagram** for how artifacts are placed on runtime nodes such as servers, containers, devices, and networks. Neither diagram shows message ordering (use sequence) or detailed class structure (use class).

## Component diagram notation

- **Component:** a rectangle with the `<<component>>` stereotype or the component icon; name it after the deployable or substitutable unit, for example `Order Service` or `Billing Library`.
- **Interface:** provided and required interfaces shown as lollipops (ball) and sockets, or as `<<interface>>` classifiers. A provided interface is what the component offers; a required interface is what it needs from another component.
- **Port:** a small square on the component boundary where an interface is exposed or consumed; use ports when a component offers multiple distinct contracts.
- **Assembly connector:** a ball-and-socket connection between a required and a provided interface; a delegation connector links a port to the internal parts that realize it.
- **Dependency:** dashed arrow with an open arrowhead showing that one component uses another without an explicit interface contract.
- **Artifact:** a physical file or package such as a JAR, wheel, binary, or deployment archive, often shown with `<<artifact>>`.

## Deployment diagram notation

- **Node:** a rectangle representing a computational resource, such as a device or execution environment; use `<<device>>` or `<<executionEnvironment>>` when the distinction matters.
- **Node instance:** underlined `name : NodeType` when showing a specific host rather than a type; avoid inventing hostnames.
- **Artifact:** the concrete thing deployed onto a node, such as an application package, configuration file, or database schema package.
- **Communication path:** a solid line between nodes showing a physical or logical communication link, optionally stereotyped with the protocol (`<<HTTPS>>`, `<<AMQP>>`). This is a link, not a message sequence.
- **Containment:** nested rectangles show that a node or artifact is hosted inside another node, such as an application inside a container running on a host.

## PlantUML example: components

```plantuml
@startuml
skinparam componentStyle uml2

interface "Order API" as OrderAPI
interface "Payment Gateway" as PayGW

component "Order Service" as Orders {
  component "Pricing Library" as Pricing
}
component "Payment Service" as Payments
component "Notification Worker" as Notifier
database "Orders DB" as DB

Orders --() OrderAPI
Orders ..> PayGW : uses
Payments --() PayGW
Notifier ..> Orders : reads events
Orders --> DB : persists
@enduml
```

## PlantUML example: deployment

```plantuml
@startuml
node "Load Balancer" {
  artifact "nginx.conf" as LBConf
}

node "App Host" <<executionEnvironment>> {
  artifact "orders-service.jar" as AppJar
  artifact "notifier-worker.jar" as WorkerJar
}

node "Database Host" <<executionEnvironment>> {
  artifact "orders-schema.sql" as Schema
  database "PostgreSQL" as Postgres
}

"Load Balancer" --> "App Host" : <<HTTPS>>
"App Host" --> "Database Host" : <<TLS>>
AppJar ..> Schema
WorkerJar ..> AppJar
@enduml
```

## Mermaid approximation

Mermaid has no native UML component or deployment diagram. Use `flowchart` with explicit labels and state in the caption that this is a non-UML architecture sketch. If ball-and-socket interfaces, ports, or node containment are required, use PlantUML instead.

```mermaid
flowchart LR
    Client[Client] -->|HTTPS| LB[Load Balancer]
    LB -->|HTTPS| Orders[Order Service]
    Orders -->|TLS| DB[(PostgreSQL)]
    Orders -.->|events| Notifier[Notification Worker]
```

## Common mistakes

- Showing request order or message payloads on a component or deployment arrow; that belongs in a sequence diagram.
- Using a component box for a class or a database table; components are higher-level units with contracts.
- Mixing logical components and physical artifacts in the same diagram without labeling which is which.
- Drawing ball-and-socket connectors backwards: the ball is provided by the supplier, the socket is required by the consumer.
- Using a dependency arrow where a named interface contract exists, or omitting the required interface entirely.
- Treating a communication path as a guarantee of protocol security; label protocols only when verified and distinguish physical links from application calls.
- Inventing hostnames, regions, or replicas that were not established by the system evidence.

## Review checklist

- [ ] Component boundaries correspond to real deployable or substitutable units.
- [ ] Provided and required interfaces are labeled; ball-and-socket ends face the correct direction.
- [ ] Ports are used only when a component exposes multiple distinct contracts.
- [ ] Deployment nodes distinguish device, execution environment, and hosted artifacts.
- [ ] Communication paths are labeled with real protocols and do not imply unstated security or ordering.
- [ ] Artifacts match what is actually built and deployed; no invented infrastructure.
- [ ] Any Mermaid flowchart substitute is clearly labeled as a non-UML sketch.
