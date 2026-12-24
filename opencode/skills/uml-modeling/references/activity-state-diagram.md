# Activity and state machine diagrams

Both diagrams describe behavior, but they answer different questions. Use an **activity diagram** for the flow of work across steps, decisions, parallel branches, and responsibilities (who or which system performs each step). Use a **state machine diagram** for the lifecycle of one thing: the states it can be in and the events that move it between states. A flowchart is a lighter non-UML sketch of control flow; do not present it as a strict UML activity diagram when forks, joins, swimlanes, or object flows matter.

## Activity diagrams

### Core notation

- **Initial node:** filled circle; **activity final:** filled circle inside a hollow circle. A flow final (circle with an X) ends one path without terminating the whole activity.
- **Action:** rounded rectangle naming a single step, ideally verb-first.
- **Decision / merge:** diamond; decision has one incoming and several guarded outgoing edges `[condition]`, merge has several incoming and one outgoing edge with no condition.
- **Fork / join:** thick bar; fork splits one incoming flow into concurrent outgoing flows, join synchronizes several incoming flows before continuing. A join waits for all required tokens.
- **Swimlane / partition:** vertical or horizontal lanes grouping actions by performer, role, or system.
- **Object node / data store:** rectangular node showing data produced or consumed, or a data store symbol for persistent data.

### Mermaid example (approximation)

Mermaid `flowchart` approximates activity flow; it does not model true UML token semantics or joins. Label forks and joins explicitly if precision matters, or use PlantUML activity.

```mermaid
flowchart TD
    Start(( )) --> Submit[Submit order]
    Submit --> Check{Credit check passes?}
    Check -->|yes| Pay[Charge payment]
    Check -->|no| Reject[Mark rejected]
    Pay --> Fork{{fork}}
    Fork --> Reserve[Reserve inventory]
    Fork --> Notify[Send confirmation]
    Reserve --> Join{{join}}
    Notify --> Join
    Join --> Ship[Arrange shipping]
    Reject --> End(( ))
    Ship --> End
```

### PlantUML example

```plantuml
@startuml
start
:Submit order;
if (Credit check passes?) then (yes)
  :Charge payment;
  fork
    :Reserve inventory;
  fork again
    :Send confirmation;
  end fork
  :Arrange shipping;
else (no)
  :Mark rejected;
  stop
endif
stop
@enduml
```

## State machine diagrams

### Core notation

- **State:** rounded rectangle with an optional name and internal behavior (`entry / action`, `exit / action`, `do / activity`). A simple name is enough when internals are not relevant.
- **Initial and final:** filled circle for initial pseudostate; filled circle inside a hollow circle for final state.
- **Transition:** solid arrow labeled `event [guard] / effect` where each part is optional; the event triggers the transition, the guard must hold, and the effect is an action on transition.
- **Self-transition:** arrow leaving and returning to the same state; use it for events that do not change state but may have effects.
- **Composite state:** a state containing nested substates; a nested initial and final show what happens on entry and completion.
- **History:** circled `H` (shallow) or `H*` (deep) remembers the last active substate of a composite state when exiting and re-entering.
- **Choice / junction:** diamond for dynamic branching based on guards; junction is a merge point for transitions without decisions.

State machines are event-driven. Label transitions with the event that causes them, not with a procedure call sequence. A state is a condition of waiting for events, not a step in a procedure.

### Mermaid example

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted : submit
    Submitted --> Approved : approve [amount <= limit]
    Submitted --> Rejected : reject
    Rejected --> Draft : revise
    Approved --> Paid : paymentReceived
    Paid --> Fulfilled : shipped
    Fulfilled --> [*]

    state Paid {
        [*] --> AwaitingCapture
        AwaitingCapture --> Captured : captureSucceeded
        Captured --> [*]
    }
```

### PlantUML example

```plantuml
@startuml
[*] --> Draft
Draft --> Submitted : submit
Submitted --> Approved : approve [amount <= limit] / notify
Submitted --> Rejected : reject / notify
Rejected --> Draft : revise

state Approved {
  [*] --> AwaitingPayment
  AwaitingPayment --> Paid : paymentReceived
  Paid --> [*]
}

Approved --> Fulfilled : shipped
Fulfilled --> [*]
@enduml
```

## Common mistakes

- Modeling a procedure as a state machine: steps like `Validate input` are actions, not states unless the system genuinely waits in that condition.
- Confusing a decision diamond (branch on a condition) with a fork bar (concurrent flows) or a merge with a join.
- Leaving decision guards off activity edges or event triggers off state transitions.
- Treating an activity final as an end of just one branch; use flow final for that.
- Drawing a transition from an event without specifying which state accepts it, producing an incomplete lifecycle with dead ends.
- Using history pseudostates when the semantics of resuming are not actually defined.
- Mixing swimlane ownership and state lifecycles into one diagram; split them by viewpoint.

## Review checklist

- [ ] The diagram type matches the question: workflow and concurrency → activity; lifecycle and events → state machine.
- [ ] Every decision has guarded outgoing edges; forks and joins use thick bars and are balanced.
- [ ] Swimlanes, if used, assign each action to one performer clearly.
- [ ] Every state transition has an event, optional guard, and optional effect; unreachable or terminal states are intentional.
- [ ] Composite states, history, and internal behaviors are used only when their semantics are defined.
- [ ] Terminology matches the domain and requirements; no invented states or steps.
- [ ] Any flowchart approximation is labeled as such, or rendered with a tool that supports the intended UML notation.
