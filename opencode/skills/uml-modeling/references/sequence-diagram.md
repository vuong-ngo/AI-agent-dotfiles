# Sequence diagrams

Use a sequence diagram when the question is about interaction over time: which participant calls which, in what order, what is synchronous or asynchronous, what is returned, and which alternatives or loops apply. It is ideal for a single scenario or protocol. It is a poor fit for static structure (use class), long-lived state rules (use state machine), or end-to-end workflow ownership (use activity).

## Core notation

- **Lifeline:** participant head at the top and a dashed vertical lifeline. Participant kinds include actor, boundary, control, entity, and generic object; the role may be shown with a stereotype. Order left to right is a layout choice, not time.
- **Execution occurrence (activation):** narrow bar on a lifeline showing when an object is executing. Nested activations show nested calls; activation may be omitted when it adds no clarity, but never draw a return to a lifeline that was never activated.
- **Message label:** `name(args)` or a verbal description; reply labels carry the returned value or result.
- **Combined fragment:** a labeled frame with a pentagon tag and an optional guard `[condition]`. Operands are separated by dashed lines.
- **Notes and numbering:** notes attach to a message or lifeline; sequence numbers are optional and are not UML semantics by themselves.

## Messages

| Message | UML notation | Mermaid | PlantUML | Meaning |
| --- | --- | --- | --- | --- |
| Synchronous call | solid line, filled arrowhead | `A->>B: call()` | `A -> B : call()` | sender waits for execution and optionally a reply |
| Asynchronous send | solid line, open arrowhead | `A-)B: event` | `A ->> B : event` | sender continues without waiting; no reply expected |
| Reply / return | dashed line, open arrowhead | `B-->>A: result` | `B -->> A : result` | returns from a synchronous call; optional if nothing useful is returned |
| Self message | line loops back to same lifeline | `A->>A: validate()` | `A -> A : validate()` | object calls itself; keep nesting shallow |
| Create | dashed arrow to the new lifeline head, `<<create>>` | `create participant B` before the call | `create B` before the call | message instantiates the receiver (in Mermaid, call after `create` targets `B`) |
| Destroy | arrow ending in a large `X` on the lifeline | `destroy B` | `destroy B` | receiver is destroyed; lifeline ends with an X |

A reply is only for a synchronous call. An asynchronous message does not get a reply arrow; if the receiver later reports back, that is a separate message and should be labeled as such.

## Combined fragments and guards

| Fragment | Purpose | Mermaid | PlantUML |
| --- | --- | --- | --- |
| `alt` | alternative guarded operands; `else` separates them | `alt condition ... else condition ... end` | `alt condition ... else condition ... end` |
| `opt` | single guarded optional operand | `opt condition ... end` | `opt condition ... end` |
| `loop` | repeated operand; label the guard or bound | `loop condition ... end` | `loop condition ... end` |
| `break` | if the guard holds, run the operand and abandon the rest of the enclosing fragment; usually nested in `loop` or `alt` | `break condition ... end` | `break condition ... end` |
| `par` | concurrent operands; interleaving is allowed inside each | `par ... and ... end` | `par ... else ... end` |
| `critical` | critical region; messages inside are not interleaved | `critical ... end` | `critical ... end` |
| `ref` | interaction use referencing another diagram | no direct fragment; use a note or link | `ref over A, B : label` |

Guards are written `[condition]`. A fragment with no meaningful guard label is decoration, not a model: label each operand with the condition or event that selects it.

## Mermaid example

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant Web as Web UI
    participant API as Order API
    participant DB as Orders DB
    participant Bus as Event Bus

    Customer->>Web: submit order
    activate Web
    Web->>API: POST /orders
    activate API
    API->>DB: insert order
    activate DB
    DB-->>API: orderId
    deactivate DB

    alt payment authorized
        API-)Bus: publish OrderPlaced
        API-->>Web: 201 Created
    else payment declined
        API-->>Web: 402 Payment Required
    end

    opt email receipt requested
        API-)Bus: publish ReceiptRequested
    end

    loop until order shipped
        Web->>API: GET /orders/{id}
        API-->>Web: status
        break order cancelled
            API-)Bus: publish OrderCancelled
        end
    end

    deactivate API
    Web-->>Customer: confirmation page
    deactivate Web
```

## PlantUML example

```plantuml
@startuml
autonumber
actor Customer
participant "Web UI" as Web
participant "Order API" as API
database "Orders DB" as DB
queue "Event Bus" as Bus

Customer -> Web : submit order
activate Web
Web -> API : POST /orders
activate API
API -> DB : insert order
activate DB
DB -->> API : orderId
deactivate DB

alt payment authorized
  API ->> Bus : publish OrderPlaced
  API -->> Web : 201 Created
else payment declined
  API -->> Web : 402 Payment Required
end

opt email receipt requested
  API ->> Bus : publish ReceiptRequested
end

loop until order shipped
  Web -> API : GET /orders/{id}
  API -->> Web : status
  break order cancelled
    API ->> Bus : publish OrderCancelled
  end
end

deactivate API
Web -->> Customer : confirmation page
deactivate Web
@enduml
```

## Common mistakes

- Using a dashed arrow for a normal call or a solid open arrow where synchronous execution is intended. Decide whether the sender waits; choose the arrow to match.
- Waiting for a reply to an asynchronous message, or drawing a reply arrow for an async send.
- Missing activation bars where nested execution matters, or activating a lifeline with no message that starts or ends the execution.
- Nesting `break` at top level without an enclosing fragment; `break` abandons the remainder of the fragment that contains it.
- Treating `alt` as a generic if/else with unlabelled branches. Name each operand's guard or condition.
- Diagramming every internal accessor call instead of the meaningful scenario. A sequence diagram should expose the conversation, not a debug trace.
- Mixing multiple scenarios (happy path plus unrelated workflows) into one diagram without fragment boundaries; split into separate diagrams instead.
- Forgetting the trigger or actor that starts the interaction, so the first message has no clear cause.

## Review checklist

- [ ] The scenario has a clear name, trigger, and scope; participants are necessary and correctly typed.
- [ ] Every message direction, sender, and receiver is plausible and consistent with the labels.
- [ ] Synchronous calls use filled arrowheads; async sends use open arrowheads; replies are dashed open arrows.
- [ ] Activations start and end coherently with calls and returns.
- [ ] Combined fragments have meaningful guards, correct nesting, and matching `end` markers.
- [ ] `opt` is used for optional behavior, `alt` for alternatives, `loop` for repetition, `break` for early exit inside an enclosing fragment.
- [ ] Participant names and message labels are consistent with the domain language and code or requirements.
- [ ] The diagram is readable on its own; a caption states the scenario and any assumptions.
