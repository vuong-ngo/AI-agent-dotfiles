# Review checklist

Run this checklist against the rendered output before calling a visualization
done. Check the actual exported image or HTML, not only the source code. Mark
items you could not verify and say why.

## Question and medium fit

- [ ] The chart answers one stated question; the takeaway is clear in a sentence.
- [ ] The chart type matches the data and question in [chart selection](chart-selection.md).
- [ ] The medium is respected: static size, print, slide, notebook, or interactive HTML.
- [ ] A simpler chart or a table is not a better fit for this audience.
- [ ] The title states the finding or subject, not an internal variable name.

## Data integrity and statistics

- [ ] Data source, snapshot date, filters, and time window are stated.
- [ ] Row counts, units, and aggregation level match the source data.
- [ ] Missing, zero, filtered, and duplicate values are handled and disclosed.
- [ ] Sample size (n) is shown or captioned where groups are compared.
- [ ] Denominators are visible and percentages and counts are not conflated.
- [ ] Totals add up; shares sum to 100 percent where a whole is claimed.
- [ ] Outliers, exclusions, and transformations such as smoothing or indexing are documented.
- [ ] Claims match the evidence: no causal language for observational patterns, no cherry-picked range or subgroup.

## Encodings and axes

- [ ] Bars, columns, and filled areas start at zero.
- [ ] A non-zero line scale is justified and the truncation is disclosed.
- [ ] Log scales are labeled and contain only positive values.
- [ ] Color semantics match the data: sequential for magnitude, diverging around a true midpoint, qualitative for unordered categories.
- [ ] The chart does not encode more than about six to eight categorical colors without faceting, grouping, or direct labels.
- [ ] Sorted or ordered where order aids comparison; category order is explicit.
- [ ] Panels meant for comparison share scales, or the scale difference is clearly labeled.

## Axes, labels, and units

- [ ] Every axis has a readable title with units or an explicit unit note.
- [ ] Tick labels are legible at actual output size and not overlapping.
- [ ] Date and time ticks are formatted clearly and cover the full declared window.
- [ ] Values use sensible precision; no false precision or unlabeled multipliers.
- [ ] Gridlines and spines are subtle and do not compete with the data.
- [ ] Any annotation or callout includes units and points to the right mark.

## Color and contrast

- [ ] Text meets contrast requirements against the actual background.
- [ ] Lines, markers, and bands stand out from the background and from each other.
- [ ] The chart was checked in grayscale and with a colorblind simulation.
- [ ] Color is never the only carrier of meaning; shape, style, or labels provide redundancy.
- [ ] The palette works in the intended theme and, when both themes are needed, in light and dark variants.
- [ ] Sequential and diverging color scales have labeled colorbars with direction and units.

## Legend and annotation

- [ ] The legend or direct labels match the visible series exactly, with no stray categories.
- [ ] Legend order follows a logical order; colors are consistent across related charts.
- [ ] Direct labels are used where space allows; no labels overlap.
- [ ] Legend, title, and annotations are inside the exported bounds and readable.
- [ ] Key events, thresholds, and outliers are annotated only when they aid the story.

## Uncertainty

- [ ] Error bars or bands are present when uncertainty matters and are defined in the caption or legend.
- [ ] The chart states whether intervals are standard deviation, standard error, confidence intervals, or prediction intervals, and at what level.
- [ ] Small-n groups show individual points or a clear caution rather than only a summary bar.
- [ ] Forecast or modeled values are visually distinct from observed values.
- [ ] Gaps are shown as gaps rather than connected or filled as zero.

## Accessibility and mobile

- [ ] A text summary or alt text conveys the main takeaway and key numbers.
- [ ] Labels and titles remain legible at narrow or projected widths; test near 390 and 1440 pixels for web charts.
- [ ] Interactive charts expose critical values without hover alone; a table or summary is available.
- [ ] Keyboard focus reaches interactive controls in the host page; the chart is not the only route to the data.
- [ ] Tooltips include units and meaningful labels, and modebars do not obscure data on small screens.
- [ ] Motion, if any, respects reduced-motion settings and does not obscure the static reading.
- [ ] The interactive HTML opens without network access if that was the promised delivery mode, or the CDN dependency is stated.

## Export quality

- [ ] The exported file opens cleanly in a viewer without missing fonts or clipped text.
- [ ] Resolution is sharp enough for the medium; PNG/SVG dpi and dimensions are deliberate.
- [ ] No titles, axis labels, legends, or tick labels are cut off at the edges.
- [ ] File names are descriptive and contain no secrets or personal data.
- [ ] Interactive HTML loads promptly; data size and embedded library weight were checked.
- [ ] Static export from Plotly succeeded, or the missing optional dependency was reported instead of assumed.
- [ ] The artifact matches what the user asked to receive: path, format, and count.

## Final handoff

- [ ] The reply states the question, chart choice rationale, data scope, units, and n.
- [ ] The reply lists output paths and which checks were actually run.
- [ ] Unverified items, missing packages, or unavailable data are called out explicitly.
- [ ] No package was installed, no external service was changed, and no live data was modified without approval.
