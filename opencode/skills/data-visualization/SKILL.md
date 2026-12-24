---
name: data-visualization
description: Choose, build, and review accurate, accessible data visualizations. Use when selecting chart types, designing encodings and palettes, writing Matplotlib, Seaborn, or Plotly code, or auditing charts for statistical honesty, visual quality, and accessibility.
---

# Data visualization

Use this skill to choose, build, and review charts that answer a specific question honestly and stay readable for every audience. It covers chart choice, statistical accuracy, visual quality, and QA. It does not replace project design systems or dashboard architecture rules; follow existing project conventions when they exist.

## Workflow

1. **Define the question, audience, and output medium.** Write the one-sentence question the chart must answer, who reads it, and where it appears: static image (PNG/SVG/PDF), notebook, printed report, slide, or interactive HTML. The medium sets label room, interactivity, and color constraints. Use [chart selection](references/chart-selection.md) to pick a form that fits the question.

2. **Inspect data shape, quality, units, and uncertainty before plotting.** Check row counts, data types, units, date range, time resolution, missing values, duplicates, outliers, denominators, and sample sizes. Confirm which columns are measures, dimensions, and identifiers; never plot identifiers as magnitudes. Keep credentials and personal data out of labels, hover text, and filenames.

3. **Choose the chart type from the question, not habit.** Use the decision table in [chart selection](references/chart-selection.md). Prefer position and length over angle, area, and color. Split dense or multi-group views into small multiples. Use a table or sorted bar when the reader needs exact values rather than a shape.

4. **Design honest encodings.** Apply zero baselines to bars and areas; allow a non-zero line axis only when it reveals real variation and disclose the truncation. State aggregation rules, denominators, sample size, and uncertainty definitions. Label log scales and unusual ranges. Follow [statistical integrity](references/statistical-integrity.md).

5. **Choose color by data semantics.** Use sequential palettes for magnitude, diverging palettes around a meaningful midpoint for signed deviation, and qualitative palettes for unordered categories. Keep categorical series few, colorblind-safe, and high-contrast in light and dark themes. Add direct labels or marker shapes so color never carries meaning alone. Follow [palette and accessibility](references/palette-accessibility.md).

6. **Render with project tooling or installed Python libraries.** If the project already has chart code, themes, or export conventions, extend those. Otherwise confirm what is installed before writing imports, for example `python3 -c "import matplotlib, seaborn, plotly"`. Matplotlib, Seaborn, and Plotly may be absent; do not install packages without user approval. For static Python charts use [Matplotlib and Seaborn](references/matplotlib-seaborn.md). For interactive HTML use [Plotly interactive](references/plotly-interactive.md).

7. **Review the rendered output before delivery.** Inspect the actual exported file, not only the code. Run the [review checklist](references/review-checklist.md), fix actionable defects, and report anything left unverified.

## Quick chart-choice cues

- A single headline number is a stat tile or annotated chart, not a one-bar chart; include comparison context and units.
- Comparing values across a few categories is a sorted bar chart; ranking many categories is a horizontal bar chart.
- Change over time is a line chart; use markers for sparse or irregular observations and never connect across gaps without disclosure.
- Distribution is a histogram, box, violin, or strip plot; avoid summarizing one group with a single bar and no spread.
- Part-to-whole is a stacked bar or waffle; reserve pie charts for a few slices that clearly total 100 percent.
- Relationship is a scatter plot with transparency or binning for overplotting; a correlation is not a cause.
- Uncertainty is shown with defined error bars or bands, not hidden in a title or a footnote.
- Flow or staged conversion is a funnel, waterfall, or Sankey with readable labels and consistent units.

## Portable rendering guidance

- **Static charts:** prefer Matplotlib object-oriented axes (`fig, ax = plt.subplots(...)`) or Seaborn axes-level functions that accept `ax=`. Save with explicit dpi and tight bounds so titles, labels, and legends are not clipped. Prefer direct labels over crowded legends.
- **Interactive charts:** export HTML when the consumer can open a browser. State whether the Plotly.js runtime is embedded for offline use or loaded from a CDN. Static image export from Plotly requires the optional kaleido dependency, so treat PNG/SVG export as conditional and verify it before promising a file.
- **Antigravity:** when an inline HTML artifact is the right deliverable, use the built-in `generative_ui` flow and apply the same chart-choice, honesty, and accessibility rules described here.
- **OpenCode:** after exporting an interactive HTML chart, use the `browser-check` skill to open it and verify rendering, labels, hover and tooltip content, modebar behavior, and narrow-screen layout.

## Environment checks and safety limits

- Check installed packages and versions in the project environment before claiming a chart can be produced. Report what is missing and offer code, a specification, or a fallback instead of silently installing dependencies.
- Prefer free and local tooling. Ask before adding packages, changing global configuration, or writing outside the project output directory.
- Do not embed API keys, private URLs, customer names, or raw personal data in chart files, hover templates, captions, or example data.
- Treat live data as read-only unless the user authorizes changes; export snapshots with a stated filter and date range.

## Common failure modes to catch early

- Truncated bar axes, 3D effects, or area scaling that exaggerate small differences.
- A legend with more series than a reader can reliably match to marks.
- Titles that name the metric but omit the finding, units, or time window.
- Gaps or dropped rows that silently change the trend.
- Error bands with no definition and no sample size.
- Hover-only values, low-contrast labels, or dark-theme exports with unreadable text.
- Charts based on unverified assumptions about installed libraries or local data.

## Deliverables and report

When building or reviewing a visualization, state:

- the question answered and the chosen chart type with a one-line rationale;
- the data source, filters, time window, units, and sample size;
- palette semantics and the accessibility measures used;
- output paths created and the verification performed;
- unverified items, such as missing libraries, unavailable data, or interactive behavior not checked in a browser.
