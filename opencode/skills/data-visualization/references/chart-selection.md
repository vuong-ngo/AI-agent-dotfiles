# Chart selection

Choose the chart from the question the reader is asking and the comparison the
data can support. Start with the decision table, then check the failure modes
and encoding hierarchy below.

## Decision table

| Reader question | First choice | Reasonable alternatives | Avoid or handle carefully |
| --- | --- | --- | --- |
| Compare a few categories | Sorted vertical bar | Dot plot, horizontal bar | 3D bars, truncated bar axis, pie charts |
| Rank many items | Sorted horizontal bar | Dot plot, lollipop chart | Rotated long labels, rainbow color per bar |
| Distribution of one or few groups | Histogram, box plot, strip plot | Violin, ECDF, dot plot | One summary bar with no spread |
| Distribution across many groups | Sorted box plots, small multiples | Violin, ECDF facets, heatmap | Overlapping violins, unreadable legends |
| Change over time, one series | Line chart | Area chart for one cumulative series, column chart for few periods | 3D lines, connecting across missing periods |
| Change over time, many series | Line chart with few series or small multiples | Indexed line chart to a common base | Spaghetti lines, dual axes |
| Part-to-whole | Stacked bar or 100 percent stacked bar | Waffle, treemap, pie only for 3 to 5 slices | 3D pie, many-slice pie, nested donuts |
| Correlation or relationship | Scatter plot | Hexbin, density heatmap, bubble with size legend | Applying correlation to aggregated groups, dual axes |
| Flow or conversion | Funnel, waterfall, Sankey with few nodes | Stacked bar for stage counts | Sankeys with unlabeled nodes or crossed flows |
| Estimate with uncertainty | Point with error bar or interval band | Fan chart, gradient, distribution strip | Error bars with no definition, hidden n |
| Geographic pattern | Choropleth with normalized rates | Symbol map, small multiples by region | Raw counts across unequal populations, misleading projections |
| Many measures by group | Heatmap or small multiples | Table with sparklines | Dense radar charts, 3D surfaces |
| Exact lookup or audit | Table with sorted columns | Bar chart plus data table | Reading precise values from angles or color |

## Encoding hierarchy

Prefer encodings the eye reads accurately, in roughly this order:

1. Position on a common scale (scatter, dot plot, line).
2. Position on an aligned categorical scale (bar chart).
3. Length and direction (bar, lollipop).
4. Angle and slope (only when close comparisons are not required).
5. Area and volume (easily misjudged; avoid for precise comparison).
6. Color hue, saturation, or lightness (best for grouping or magnitude, not exact values).
7. Shape, texture, and line style (good as redundant encodings).

If the chart asks readers to compare values encoded by angle, area, or color
alone, switch to bars, dots, or direct labels.

## Common traps

### Too many categories or series

- Group the long tail into an explicit "Other" category only when it is honest
  and the lumped share is visible; otherwise sort and show more rows.
- Above roughly six to eight colored series, switch to small multiples,
  highlight one series in color and gray the rest, or use direct labels.
- Do not assign ten unrelated hues and expect readers to match a legend.

### Dual axes

- Prefer two aligned panels sharing an x-axis, indexed series, or separate
  charts. Dual axes make crossing points and relative magnitudes arbitrary
  because either scale can be rescaled.
- If a dual axis is required, label both axes with units and colors, state the
  scale ranges, and keep the mapping constant across related charts.

### Bars, areas, and truncation

- Bars, columns, stacked areas, and bubbles encode magnitude by length or
  area, so their baseline matters. Start at zero for bars and columns.
- Truncated axes on lines can be valid to show variation, but disclose the
  range in the axis labels or caption and keep the displayed change honest.
- Never use a broken axis or a zoomed inset to exaggerate a small difference
  without showing both the full scale and the zoom.

### Pies, donuts, and 3D

- Pie charts require readers to compare angles and areas. Use them only for a
  few slices that sum to a meaningful whole, sort by size, label directly, and
  avoid 3D or exploded slices.
- When slices do not sum to 100 percent, or the reader needs exact values, use
  a sorted bar chart.

### Time series pitfalls

- Plot on a true time axis so uneven intervals stay visible; do not use evenly
  spaced category labels for uneven dates.
- Show the full relevant time range, mark gaps and missing periods, and state
  smoothing windows and whether values are cumulative, rolling, or seasonally
  adjusted.
- For comparisons across series of different magnitudes, indexed charts or
  small multiples read better than crowded legends.
- For seasonal data, consider a seasonal subseries or year-over-year line chart
  and label the baseline period.

### Summary charts for distributions

- A bar with a single mean hides spread, skew, and outliers. Use a box plot,
  histogram, strip plot, or plot the individual points when group size is
  small.
- Box plots hide multimodality; pair with a strip plot or show the histogram.
- Violin plots depend on bandwidth choices; label what the shape estimates.

## Small multiples and faceting

- Use faceting when the reader must compare patterns across groups with the
  same scale. Keep a shared y-axis for magnitude comparison; allow independent
  scales only with explicit labels and a stated reason.
- Order facets meaningfully (by median, geography, or time), not alphabetically
  by accident.
- Give each panel a direct title and avoid repeating a large legend in every
  panel.

## When a table wins

Use a table instead of a chart when values must be exact, units differ across
columns, there are only a few rows, or the reader needs to audit individual
records. A table with sorted columns and conditional bars often beats a
crowded chart.

## Pre-coding checklist

- Can I state the question in one sentence and the comparison in six words?
- Does the encoding match the data type: nominal, ordinal, interval, or ratio?
- Does the chart need all categories, or is a sorted subset more honest?
- Will this still work at the target width and in grayscale or dark mode?
- Is there a simpler chart or table that answers the question faster?
