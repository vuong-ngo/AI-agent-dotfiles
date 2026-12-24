# UML 2.5 notation rules

Compact semantic rules for checking UML accuracy across diagram types. These rules focus on distinctions that are easy to get wrong and on myths that cause misleading diagrams. Diagram-specific syntax and examples are in the companion references.

## Line and arrow vocabulary

| Visual element | Meaning | Common misuse |
| --- | --- | --- |
| Solid line, open arrowhead | Association (navigability) in class diagrams; asynchronous message in sequence diagrams | Treating it as data flow in class diagrams or as a synchronous call in sequence diagrams |
| Solid line, filled arrowhead | Synchronous message in sequence diagrams | Using it for a plain association in class diagrams |
| Dashed line, open arrowhead | Dependency in class diagrams; reply in sequence diagrams; `<<include>>` / `<<extend>>` in use cases | Using it for a structural association or a normal synchronous call |
| Dashed line, hollow triangle | Realization (implements a contract) | Confusing with generalization (solid line, hollow triangle) |
| Solid line, hollow triangle | Generalization (is-a) | Pointing from parent to child or using it for "uses" |
| Hollow diamond | Aggregation (shared whole-part) at the whole side | Using it for any field or reference |
| Filled diamond | Composition (exclusive whole-part, strong lifecycle) at the whole side | Applying it to shared or weakly owned collections |
| Thick bar | Fork / join (concurrency) in activity diagrams | Confusing with a decision diamond or merge |
| Diamond | Decision / merge in activity or flow | Using it as a class relationship or state |
| Filled circle | Initial node (activity, state) | Confusing with activity final |
| Filled circle in hollow circle | Activity or state final | Using it to end only one parallel branch |

## Semantic rules by relationship

- **Association vs dependency:** an association is a structural link between instances that may persist; a dependency means the supplier is used transiently (parameter, local variable, call, return type, import). If the source stores a reference as state, consider an association instead of a dependency.
- **Aggregation vs composition:** composition means one whole exclusively owns parts and typically manages their creation and destruction. Aggregation means a part may be shared across wholes. When in doubt about lifecycle strength, use a plain association with multiplicity rather than asserting composition.
- **Generalization vs realization:** generalization is is-a between classifiers (subclass to superclass) with substitutability. Realization is a class fulfilling an interface or contract; the arrow points to the interface. An interface does not implement anything.
- **Multiplicity placement:** write multiplicities at the end they constrain. `A "1" --> "0..*" B` reads "one A relates to zero or more B"; state the sentence aloud and check both ends.
- **Association arrow direction:** an open arrowhead on an association says the relationship is navigable in that direction; absence of an arrow does not mean "no relationship" or "bidirectional data flow".
- **Include vs extend:** `<<include>>` points from base to included behavior that always runs. `<<extend>>` points from conditional extension to base and needs a stated condition. Both are dashed with open arrowheads.
- **Actor generalization:** a specialized actor points with a hollow triangle to the general actor and inherits its use-case associations.
- **Messages vs links:** sequence arrows are messages over time; class arrows are static relationships; deployment lines are communication paths. Do not mix their semantics in one arrow.

## Activity vs state machine

- **Activity** models control and data flow through actions, with decisions, forks, joins, and optional swimlanes. It answers "what happens, in what order, and who does it".
- **State machine** models the event-driven lifecycle of a single subject, with states, transitions, guards, entry/exit actions, and optional hierarchy or history. It answers "what states can this thing be in, and what events change them".
- A state is a condition of waiting, not an action. A step that executes immediately is an activity action, not a state, unless the system actually waits there for an event.
- Guards are conditions evaluated on an event (`[condition]`); effects are actions executed on transition (`/ effect`). Do not put a procedure call sequence in a state name.

## Notation myths to avoid

- "A dashed arrow always means dependency." It also denotes replies in sequence diagrams and include/extend in use cases; read it in the context of the diagram type.
- "Every has-a field is composition or aggregation." Most object references are plain associations; reserve diamonds for genuine whole-part semantics.
- "An arrow means data flows that way." In class diagrams it usually means navigability; data flow is shown in sequence, activity, or data-flow diagrams.
- "A sequence diagram must show activations everywhere." Activations are optional unless nesting or execution duration matters, but returns must be consistent with the calls that caused them.
- "More notation means a better model." Omit attributes, operations, stereotypes, notes, and multiplicities that do not answer the diagram's question.
- "Every diagram must be strict UML." C4, ER, flowchart, Graphviz, and D2 are useful when labeled honestly as non-UML views.

## Quick verification procedure

1. Name the diagram type and the exact question it answers.
2. For each arrow, identify its source, target, line style, arrowhead, label, and multiplicity or guard.
3. Say each relationship aloud using the UML term ("A composes B", "B extends A", "X realizes I") and check the arrow direction against that sentence.
4. Check that every stereotype, diamond, bar, and triangle has semantic justification, not just visual preference.
5. Confirm whether the chosen tool actually supports the notation used; if it only approximates it, label the diagram as an approximation.
