# Plotly interactive charts

Use Plotly when the deliverable is an interactive HTML chart or notebook view.
For static reports, a Matplotlib or project-native renderer is usually simpler
and more portable. Check installed packages before writing imports, for
example `python3 -c "import plotly, pandas"`, and do not install anything
without user approval.

## Plotly Express starter

`plotly.express` returns a figure from a tidy DataFrame. `px.line`,
`px.scatter`, `px.bar`, `px.histogram`, and `px.box` are common starting
points. Chain `.update_layout(...)`, `.update_xaxes(...)`,
`.update_yaxes(...)`, and `.update_traces(...)` for polish.

```python
"""Interactive line chart with explicit labels, hover, and export."""
import pandas as pd
import plotly.express as px

df = pd.DataFrame(
    {
        "month": list(pd.date_range("2026-01-01", periods=6, freq="MS")) * 2,
        "region": ["North"] * 6 + ["South"] * 6,
        "revenue_kusd": [
            120, 131, 118, 146, 152, 169,
            95, 101, 99, 112, 115, 121,
        ],
    }
)

fig = (
    px.line(
        df,
        x="month",
        y="revenue_kusd",
        color="region",
        line_dash="region",
        markers=True,
        labels={
            "month": "Month",
            "revenue_kusd": "Revenue (USD thousands)",
            "region": "Region",
        },
        title="Monthly revenue by region",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    .update_layout(
        template="plotly_white",
        legend_title_text="Region",
        hovermode="x unified",
        margin={"l": 64, "r": 24, "t": 72, "b": 56},
        font={"family": "system-ui, sans-serif", "size": 13},
        title={"x": 0.01, "xanchor": "left"},
    )
    .update_xaxes(
        tickformat="%b %Y",
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
    )
    .update_yaxes(rangemode="tozero", gridcolor="#E5E5E5")
    .update_traces(line={"width": 2}, marker={"size": 6})
)

fig.write_html(
    "revenue.html",
    include_plotlyjs=True,
    config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]},
)
```

- Use `labels={...}` to replace raw column names with reader-facing titles and
  units. Set the chart title explicitly; do not leak an identifier into it.
- `hovermode="x unified"` compares series at the same x value. For scatter
  plots, use `hover_data` or a `hovertemplate` to show units and context, not
  raw internal column names.
- `color` means category here because the data is long-form and values are
  discrete strings. On a scatter plot with a continuous `color`, the palette is
  sequential or diverging instead.
- `line_dash="region"` adds a non-color channel. On scatter plots, map
  `symbol="region"` too so color is not the only distinction.
- `rangemode="tozero"` anchors the y-axis at zero, which is the right default
  for magnitude. For a line chart where the interesting change is small,
  confirm before cropping the axis and disclose it in the title or annotation.

## Styling and updating methods

- `.update_layout(...)` controls template, title, fonts, margins, legend
  placement, hover mode, and background. Pick `plotly_white` or `plotly_dark`
  to match the page, or supply explicit paper and plot background colors.
- `.update_xaxes(...)` and `.update_yaxes(...)` control titles, tick format,
  ranges, gridlines, zerolines, and scale type (`type="log"` only for positive
  values, with the log scale labeled).
- `.update_traces(...)` adjusts line width, marker size, opacity, hovertemplate,
  and selected trace properties. Use `selector=` when a figure mixes trace
  types.
- Faceting uses `facet_col`, `facet_row`, and `facet_col_wrap`. Facet axes share
  ranges by default; keep shared scales when comparing magnitude. If panels
  truly need independent scales, state that and adjust axis matching
  explicitly.
- `fig.update_layout(legend={"orientation": "h"})` places the legend below the
  plot on narrow screens. Test mobile-width layouts rather than assuming the
  desktop proportions hold.

## Color semantics in Plotly

- **Qualitative categories:** `color_discrete_sequence` with a colorblind-safe
  set, or `color_discrete_map` to pin each region to a fixed color across
  figures. Avoid assigning more than about six to eight categorical hues.
- **Sequential magnitude:** `color_continuous_scale=px.colors.sequential.Blues`
  and a labeled colorbar over the meaningful range. For counts or density, use
  an ordered ramp rather than category colors.
- **Diverging deviation:** use a diverging scale with an explicit midpoint,
  for example `color_continuous_midpoint=0` with a symmetric range around the
  midpoint. Reversing the scale does not fix a wrong center.
- Label the colorbar with units and direction, for example "Change vs. last
  year (percent)" or "Density (orders per sq km)".

## Static export is conditional

- `fig.write_html(...)` writes an interactive HTML file. With
  `include_plotlyjs=True`, the Plotly.js runtime is embedded so the file works
  offline at the cost of file size. Passing `"cdn"` keeps the HTML small but
  requires network access to load Plotly.js. Choose based on how the consumer
  will open the file and say which choice you made.
- `fig.write_image("chart.png", width=1200, height=600, scale=2)` produces a
  static image only when the optional kaleido dependency is installed. Do not
  promise a PNG or SVG export until `write_image` succeeds; if it fails with a
  missing dependency, report that and either ask before installing or keep the
  HTML deliverable and capture or share it through project browser tooling.
- Remove unused modebar buttons and `displaylogo` through the `config` argument
  on `write_html` or `fig.show(config=...)`. Do not hide zoom or export controls
  that users need for accessibility or downstream use.
- Keep exported filenames descriptive and free of personal data or secrets.

## Accessibility and interaction

- Do not make hover the only way to read a critical value. Add an annotation or
  visible label for key points, and include a summary sentence or a small
  companion table for important numbers and trends.
- Provide a text alternative in the surrounding page: a short caption stating
  the takeaway, units, time range, and source. If the chart is embedded in
  HTML, give it a descriptive heading and keep the summary near the figure.
- Ensure every axis has a title with units and every series has a readable
  legend or direct label. Avoid relying on default trace names.
- Check contrast against the actual background and light or dark page theme.
  Do not place pale lines on white or dark blue lines in dark mode without
  rechecking.
- Make color redundant with line dash, marker shape, labels, or position.
- Verify keyboard reachability of the chart container and controls in the host
  page, and test that the layout remains legible at narrow widths. Interactive
  tooltips and modebars should not cover the plotted data at mobile width.
- Plotly's modebar is not a substitute for an accessible data table. For
  complex charts, link to the underlying table or offer a downloadable CSV
  when the user is entitled to the data.

## Performance with large data

- Do not send hundreds of thousands of raw points to the browser. Aggregate or
  resample first: bin scatter plots into a density heatmap or hexbin, summarize
  time series at the display resolution, or show a representative sample with
  a note about the sampling method.
- Large CSV-like data embedded in HTML plus the embedded Plotly.js runtime can
  create very large files. Prefer aggregated data, reduce precision, and
  confirm the final file opens promptly.
- If WebGL rendering is needed for a large scatter, verify the installed
  Plotly version provides the trace mode you choose and test it in the target
  browser; otherwise aggregate.
- Check that hover and zoom remain responsive after every update that adds
  traces or facets.
