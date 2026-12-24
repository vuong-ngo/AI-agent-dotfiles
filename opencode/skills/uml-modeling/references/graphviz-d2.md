# Graphviz DOT and D2

Graphviz and D2 are best for dependency graphs, infrastructure topology, directory/module maps, and decision trees where strict UML notation adds little value. They are general graph/diagram languages, not UML tools; label the output accordingly.

## When to prefer them

| Situation | Prefer | Reason |
| --- | --- | --- |
| Automatic layout of many nodes and edges with few constraints | Graphviz `dot` | Mature layered layout, available locally on many systems, great for DAGs |
| Readable architecture diagrams with nested containers, icons, and explicit styling | D2 | Declarative containers, ergonomic styling, multiple layout engines |
| Formal UML relationships, interfaces, or lifelines | Mermaid or PlantUML | Dedicated UML syntax and semantics |
| Quick flow with a few steps inside Markdown | Mermaid | Renders natively on many hosts without external CLI |

## Graphviz DOT basics

- Start with `digraph name { ... }` for directed graphs or `graph name { ... }` for undirected graphs; use `strict` to collapse duplicate edges.
- Define edges with `A -> B [label="uses"];` and nodes with `A [label="Order Service", shape=box];`.
- Set defaults for a whole graph with `node [shape=box, fontname="sans-serif"];` and `edge [color="gray50"];`.
- `rankdir=LR` or `rankdir=TB` sets the main flow direction. Clusters use `subgraph cluster_<name> { label="..."; ... }`; clusters group visually but do not enforce UML ownership.
- `rank=same` aligns nodes when layout would otherwise separate them; `{ rank=same; A; B; }` is a common pattern.
- Common shapes include `box`, `ellipse`, `diamond`, `cylinder` (databases), and `record` (structured boxes). Keep shapes few and define a legend when they carry meaning.
- Render locally with `dot -Tsvg in.dot -o out.svg` (or `-Tpng`). Check `command -v dot` and `dot -V` first.

### DOT example

```dot
digraph checkout {
  rankdir=LR;
  node [shape=box, fontname="sans-serif"];
  edge [color="gray40"];

  subgraph cluster_app {
    label="Application";
    Web -> API [label="HTTPS"];
    API -> Notifier [label="events"];
  }

  API -> OrdersDB [label="SQL/TLS"];
  OrdersDB [shape=cylinder];
  Notifier -> EmailProvider [label="HTTPS", style=dashed];

  { rank=same; Web; Notifier; }
}
```

## D2 basics

- D2 uses indentation instead of braces by default, or explicit `{ ... }` blocks: `Customer -> Web App: places orders`.
- Containers group nodes: `Application: { Web App -> API: HTTPS }`; nested containers express hosting or ownership visually.
- `direction: right` or `direction: down` sets flow; layout engines such as `dagre` and `elk` can be selected, but engine names and defaults vary by version — check `d2 --help` before specifying one.
- Styling examples: `API.style.fill: "#e8f0fe"`, `API.shape: rectangle`, `API -> DB.style.stroke-dash: 3`, `DB.shape: cylinder`.
- Comments start with `#`. Put long descriptions in `tooltip` or nearby documentation rather than node labels.
- Render locally with `d2 in.d2 out.svg` after checking `command -v d2` and `d2 --version`.

### D2 example

```d2
direction: right
Customer -> "Web App": "places orders"

Application: {
  "Web App" -> "Order API": "HTTPS"
  "Order API" -> "Notification Worker": "events"
}

"Order API" -> "Orders DB": "SQL/TLS"
"Orders DB".shape: cylinder
"Notification Worker" -> "Email Provider": "HTTPS"
"Notification Worker" -> "Email Provider".style.stroke-dash: 3
```

## Common mistakes

- Using clusters or containers to assert ownership, deployment, or lifecycle when that semantic was never established; they are primarily visual grouping.
- Overusing shapes, colors, or dashed edges without a legend; redundancy and clarity beat decoration.
- Letting automatic layout produce huge edge crossings instead of reducing edges or splitting into views.
- Embedding long prose or sensitive hostnames/IP addresses in node labels.
- Assuming D2 or Graphviz features from a different version are available; check the installed binary.
- Presenting a DOT or D2 graph as strict UML; use UML notation rules when claims about aggregation, realization, or lifelines are needed.

## Review checklist

- [ ] Node and edge labels are short, accurate, and consistent with verified system facts.
- [ ] Direction, grouping, and shapes help answer the stated question.
- [ ] Any special shape, color, or dashed line is explained in a caption or legend.
- [ ] Layout is readable without manual repositioning tricks tied to one tool version.
- [ ] Source is committed, rendered output was checked with the installed tool, or unrendered status is stated honestly.
