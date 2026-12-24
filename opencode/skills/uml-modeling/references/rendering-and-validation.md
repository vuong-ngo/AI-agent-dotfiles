# Rendering and validation

Diagram source is the durable artifact; rendering is a verification step. Never claim a diagram rendered or looks correct unless a renderer actually succeeded and the output was inspected.

## Check tool availability first

```sh
command -v dot node plantuml java mmdc d2
dot -V
node --version
plantuml -version
mmdc --version
d2 --version
```

Check only the tools you plan to use, and interpret the result: `dot` may be present while `plantuml`, `java`, `mmdc`, and `d2` are not. In this workspace, `dot` and `node` are available; `plantuml`, `mmdc`, `d2`, and `java` are not. Do not install packages or call an online rendering service without user approval, especially for private diagrams.

## Local rendering commands

| Tool | Typical command | Requirements and caveats |
| --- | --- | --- |
| Graphviz | `dot -Tsvg in.dot -o out.svg` | `dot` binary; deterministic local rendering; supports `-Tpng` as well |
| PlantUML | `plantuml -tsvg in.puml` | Requires Java or a configured PlantUML server; writes output alongside the source by default; C4 macros may need extra library includes |
| Mermaid CLI | `mmdc -i in.mmd -o out.svg` | Node plus a Chromium/Puppeteer installation; host Mermaid versions differ, and network access may be needed on first setup |
| D2 | `d2 in.d2 out.svg` | D2 binary; check `d2 --help` for version-specific layout options |

Capture exit status and stderr. A partial SVG or a warning about unsupported syntax is not a successful validation. If a tool is missing, report the diagram as unrendered and mark its syntax as unverified rather than guessing.

## Validation levels

Be explicit about which level was reached:

1. **Manual model review:** relationships, notation, multiplicities, and scope checked against the source and evidence. No renderer involved.
2. **Syntax check:** a parser or renderer accepted the source, but the image was not visually inspected.
3. **Rendered and inspected:** the command succeeded and the output was checked for clipped text, arrow endpoints, overlaps, and unreadable density.

If a host renderer (for example GitHub's Mermaid view) is the intended target but is unavailable locally, say that host-version compatibility was not verified.

## CI and repository practices

- Commit the diagram source (`.mmd`, `.puml`, `.dot`, `.d2`) next to the document that uses it; store rendered SVG/PNG in a predictable output directory if the audience needs images outside the host renderer.
- Keep generated files out of hand-edited flows: regenerate from source, and include renderer version or commands in documentation when reproducible builds matter.
- In CI, run only tools already installed in the image; add a new tool to the CI image only with project approval. A lightweight CI check can parse or render source files and fail on non-zero exit status.
- Review diffs of source files rather than only reviewing generated SVG paths, which are noisy and hard to audit.
- Keep includes relative and within the repository; avoid `!includeurl` or remote assets for private systems.
- Never commit secrets, internal credentials, customer data, or sensitive topology in diagram source, rendered metadata, or alt text.

## Accessibility and delivery

- Add concise alt text describing the main relationship or flow, plus a longer caption or text summary for dense diagrams.
- Do not rely on color alone to distinguish edge types or states; combine labels, line styles, and text.
- Check that text remains legible at typical document width and in dark mode if the output has a fixed background.
- When a diagram cannot be rendered in the target environment, provide a text or table equivalent so the information is still usable.
- State assumptions in the surrounding document, not as fake elements inside the diagram.
