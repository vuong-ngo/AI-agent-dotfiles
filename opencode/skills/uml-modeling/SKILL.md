---
name: uml-modeling
description: Draw and review UML 2.5 diagrams and common software diagrams as code using Mermaid, PlantUML, Graphviz, or D2. Use when choosing a diagram type, writing accurate class, sequence, use case, activity, state, component, deployment, C4, or ER diagrams, or validating rendered diagram output.
---

# UML and software diagram modeling

Use this skill when a task asks for a diagram (structure, behavior, data, deployment, or architecture) or a review of existing diagram source. It covers UML 2.5 plus C4, ER, Graphviz DOT, D2, and flowchart approximations. Model the system from evidence, not guesses.

## Workflow

### 1. Clarify purpose, audience, and scope

- State the question the diagram must answer: structure, runtime interaction, workflow, state lifecycle, deployment, data model, or system boundaries.
- Identify the audience: implementers need class and multiplicity detail; operators need deployment nodes; stakeholders need use cases or C4 context.
- Set scope and abstraction level, and list what is out of scope. One diagram should answer one main question; split it rather than overcrowd it.
- Label unknown details as assumptions; do not invent elements to fill space.

### 2. Pick the diagram type that answers the question

Start from the question, not a preferred tool. Use the table, then load the linked reference before writing syntax.

| Question or viewpoint | Diagram and reference | Practical tool choice |
| --- | --- | --- |
| What types exist, how are they related, what are the multiplicities? | [Class diagram](references/class-diagram.md) | Mermaid `classDiagram`, PlantUML class |
| How do objects interact over time, including replies and async calls? | [Sequence diagram](references/sequence-diagram.md) | Mermaid `sequenceDiagram`, PlantUML sequence |
| Who uses the system and what goals does it support? | [Use case diagram](references/use-case-diagram.md) | PlantUML use case; Mermaid `usecase-beta` on 12.0+ |
| What is the workflow, with decisions, parallel paths, and guards? | [Activity diagram](references/activity-state-diagram.md#activity-diagrams) | PlantUML activity; Mermaid flowchart only approximates it |
| What states can an object or system be in, and which events change them? | [State machine diagram](references/activity-state-diagram.md#state-machine-diagrams) | Mermaid `stateDiagram-v2`, PlantUML state |
| What are the components, interfaces, ports, artifacts, and nodes? | [Component and deployment diagrams](references/component-deployment-diagram.md) | PlantUML component/deployment; Mermaid flowchart only approximates it |
| What is the system context, containers, and components (hierarchical architecture)? | [C4 model](references/c4-and-er.md#c4-model) | Mermaid C4 (C4-PlantUML syntax), Structurizr DSL |
| What are the entities, relationships, and cardinalities for a database? | [ER diagram](references/c4-and-er.md#er-diagrams) | Mermaid `erDiagram`, PlantUML entity |
| What depends on what, or what is the network/topology graph? | [Graphviz and D2](references/graphviz-d2.md) | Graphviz `dot`, D2 |

Supporting views are still useful when strict UML is not: C4 for context-to-component architecture, ER for data schemas, flowchart for a quick process sketch, and Graphviz/D2 for dependency graphs, topology, and infrastructure maps. Check notation against [notation rules](references/notation-rules.md) and pick syntax from [Mermaid and PlantUML](references/plantuml-mermaid.md).

### 3. Identify elements and relationships before syntax

1. List the elements and their kind (class, component, node, state, actor, entity, use case).
2. For each relationship, record kind, source, target, label, and multiplicity or cardinality.
3. Test the model: is it structural or transient; whole-part or plain association; is-a or realizes; mandatory include or optional extend; control flow or event-triggered transition?
4. Only then choose syntax. If the tool cannot express a needed UML distinction, say so or switch tools rather than silently distorting the model.

### 4. Enforce UML notation accuracy

- Check arrowheads, diamonds, dash styles, multiplicities, and direction against [notation rules](references/notation-rules.md) and the diagram-specific reference.
- Separate semantic relationships: composition is not any field, dependency is not a structural association, include is not extend, and an activity is not a state machine.
- Use the lightest accurate notation. Omit operations, getters, and obvious details that do not serve the audience.

### 5. Choose Mermaid, PlantUML, Graphviz, or D2, and keep source in the repo

- **Mermaid** for Markdown-native, quick diagrams and broad host rendering; syntax is compact but less complete for formal UML. Host versions vary.
- **PlantUML** for broad UML coverage (use case, component, deployment, activity, state, class, sequence) and precise notation; it needs a renderer with Java or a server.
- **Graphviz or D2** for dependency graphs, topology, and architecture maps where strict UML adds no value. Graphviz favors automatic graphs; D2 favors readable declarative architecture with containers and layout engines.
- **C4 or ER** when the viewpoint is architecture hierarchy or relational data. Do not force them into class diagrams.
- Store source next to the documentation it explains, for example `docs/diagrams/order-placement.puml` or `docs/diagrams/order-flow.mmd`. Commit the source; never let a generated PNG or SVG be the only copy. Keep includes relative and keep secrets out of diagrams.
- See [Mermaid and PlantUML syntax](references/plantuml-mermaid.md), [C4 and ER](references/c4-and-er.md), and [Graphviz and D2](references/graphviz-d2.md).

### 6. Render and validate when tools exist

- Check availability first, for example `command -v dot node plantuml java mmdc d2`, then check versions (`dot -V`, `node --version`, `plantuml -version`, `mmdc --version`, `d2 --version`).
- Render with the matching command: `dot -Tsvg in.dot -o out.svg`, `plantuml -tsvg in.puml`, `mmdc -i in.mmd -o out.svg`, `d2 in.d2 out.svg`. Capture exit status and stderr.
- Mermaid CLI needs a Chromium browser; PlantUML needs Java; PlantUML C4 macros and some layouts may need extra libraries or Graphviz; D2 needs its binary. If a tool is missing, do not install anything or call an online renderer without user approval; report the diagram as unrendered and its syntax as unverified.
- Never claim a diagram rendered, looks correct, or was validated unless the command succeeded and the output was checked. Follow [rendering and validation](references/rendering-and-validation.md).

### 7. Review the result

- Re-read the diagram against the original question, audience, and scope. Remove anything that does not help answer it.
- Verify notation with the checklist in the relevant reference: arrows point the right way, diamonds sit on the whole, include points base to included, extend points extension to base, multiplicities match the sentence you would say aloud.
- Check readability: consistent names, short labels, sensible grouping, no unexplained acronyms, no accidental crossings or orphan nodes, and a legend if shapes or colors carry meaning.
- If an image was rendered, inspect it for clipped text, wrong arrow endpoints, and unreadable density. If it could not be rendered, say exactly what was checked and what remains unverified.
- Add accessible text: concise alt text plus a caption or long description for dense diagrams. Do not rely on color alone.

## References

- [Class diagrams](references/class-diagram.md): structure, members, relationships, multiplicities, review checklist.
- [Sequence diagrams](references/sequence-diagram.md): lifelines, messages, activation, combined fragments, review checklist.
- [Use case diagrams](references/use-case-diagram.md): actors, system boundary, include/extend, generalization, review checklist.
- [Activity and state machine diagrams](references/activity-state-diagram.md): nodes, guards, fork/join, history, and when each fits.
- [Component and deployment diagrams](references/component-deployment-diagram.md): components, interfaces, ports, artifacts, nodes.
- [Notation rules](references/notation-rules.md): compact UML 2.5 semantic rules and notation myths to avoid.
- [Mermaid and PlantUML](references/plantuml-mermaid.md): syntax cheatsheets, tool choice, layout, includes, and style.
- [C4 and ER](references/c4-and-er.md): C4 levels, examples, ER cardinality, crow's foot, and relational mapping.
- [Graphviz and D2](references/graphviz-d2.md): DOT and D2 basics, layout engines, and when to prefer them.
- [Rendering and validation](references/rendering-and-validation.md): tool checks, local and CI rendering, pitfalls, version control, accessibility.

## Guardrails

- A diagram is a claim about the system: do not invent components, endpoints, or relationships to make it look complete.
- Keep credentials, private notes, and sensitive topology out of diagrams, online renderers, and web queries.
- Use strict UML when precision matters; label conscious approximations (Mermaid flowcharts for activity or component views) as non-UML sketches.
- Report honestly: distinguish inspected renderings, syntax-only checks, and purely manual modeling.
