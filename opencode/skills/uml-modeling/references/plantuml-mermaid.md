# Mermaid and PlantUML syntax guide

Practical cheatsheet for writing portable diagram source in Markdown repositories. Use this to choose a tool and avoid host-specific surprises; load the diagram-specific reference for exact notation semantics.

## Choosing between them

| Need | Prefer | Why |
| --- | --- | --- |
| Quick diagrams embedded in Markdown on many hosts | Mermaid | Native rendering on GitHub, GitLab, many wikis and editors; compact syntax |
| Full UML 2.5 coverage (use case, component, deployment, activity, state) | PlantUML | Broader and more precise UML syntax, including ports and interfaces |
| Precise class, sequence, state, or ER diagrams with version control | Either | Both cover these well; pick the one the repo already uses |
| Local offline rendering with minimal dependencies | PlantUML (Java) or Mermaid CLI (Node + Chromium) | Both have CLI renderers; check availability first |
| Diagrams that must render on an unknown Markdown host | PlantUML source plus a rendered SVG committed alongside | Host Mermaid version and security settings vary |

Do not mix tools in one file. Keep one diagram per block and store source files with clear extensions such as `.mmd`, `.puml`, or `.dot`.

## Mermaid essentials

- Fence blocks with ` ```mermaid ` and start with a diagram keyword such as `flowchart TD`, `flowchart LR`, `classDiagram`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`, or `C4Context`.
- Comments start with `%%`. Quote labels containing punctuation, parentheses, or brackets: `A["Label (draft)"]`.
- Subgraphs group related nodes: `subgraph "Checkout" ... end`; nesting is visual grouping, not UML composition.
- Flowchart styling uses `classDef name fill:#...,stroke:#...` and `class A,B name`; `linkStyle` can color or dash specific edges by index. Keep styles minimal and host-portable.
- Sequence diagrams support `actor`, `participant as`, `activate`/`deactivate`, `alt`/`else`, `opt`, `loop`, `par`/`and`, `break`, `create`, `destroy`, and `autonumber`.
- Class diagrams support `class X { ... }`, `<<interface>>`, multiplicities in quotes, `-->`, `*--`, `o--`, `<|--`, `..|>`, `..>`.
- State diagrams support `state X { ... }` for composites, `[*]` for initial/final, and `stateName --> stateName : event [guard] / effect`.
- ER diagrams use `||--o{` style crow's-foot ends and entity attribute blocks.
- C4 support (`C4Context`, `C4Container`, `C4Component`, `C4Dynamic`, `C4Deployment`) uses C4-PlantUML-like syntax and depends on the Mermaid version; verify rendering before publishing.
- `usecase-beta` exists only on newer Mermaid versions; PlantUML is safer for use cases.
- Layout hints: prefer `TD` or `LR` declared once, avoid long edge labels, and split crowded diagrams instead of fighting the layout engine.

## PlantUML essentials

- Every diagram is wrapped in `@startuml` and `@enduml`; a file may contain multiple blocks when rendered one by one.
- Direction: `left to right direction` or `top to bottom direction` (default). `skinparam linetype ortho` can produce cleaner orthogonal routing in some diagrams.
- Comments start with `'`. Use `title`, `caption`, `legend`, and `note left/right/top/bottom of` for context.
- Common `skinparam` settings: `skinparam classAttributeIconSize 0`, `skinparam componentStyle uml2`, `skinparam actorStyle awesome`, `skinparam shadowing false`. Theme names and settings vary by version; verify before depending on a specific theme.
- Reuse with `!include relative-file.puml` and `!includeurl` (the latter fetches remote content; avoid it for private systems and offline work). Prefer relative local includes; keep secrets out of included files.
- Aliases (`participant "Order API" as API`, `actor "Support Agent" as Agent`) keep long names readable without distorting labels.
- `hide empty members` reduces class diagram clutter; `skinparam packageStyle rectangle` keeps packages predictable.
- For C4, the C4-PlantUML library provides macros (`C4Context`, `Person`, `System`, `System_Ext`, `Rel`, etc.) via `!include`; because library paths depend on local setup, verify availability before relying on them. Structurizr DSL is another option for C4 source.

## Layout and readability tips

- Put the primary actor or entry point on the left or top and follow the reading direction consistently.
- Keep node labels short (roughly 2–5 words) and put explanations in a caption or surrounding text.
- Use subgraphs or packages sparingly; too many nested containers make automatic layout unstable.
- Prefer explicit aliases for nodes referenced by many edges, and avoid duplicate labels that make cross-references ambiguous.
- Some tools support manual placement (`position` hints in PlantUML) but portability suffers; first try direction, grouping, and edge reduction.
- If an edge crosses many nodes, check whether the diagram is mixing two viewpoints rather than trying to force a perfect layout.

## Portable conventions for this repo

- Commit the source; treat generated SVG or PNG as a derived artifact with its own review.
- Use one language consistently within a diagram, and expand acronyms in the caption or legend.
- Do not embed credentials, private hostnames, customer data, or sensitive topology in diagram source or remote includes.
- When using a host-specific Mermaid feature, note the minimum host version in the surrounding document instead of assuming every viewer supports it.
- State honestly whether syntax was only inspected or actually rendered; follow [rendering and validation](rendering-and-validation.md).
