# Matplotlib and Seaborn

Check that the libraries exist in the project environment before writing code,
for example `python3 -c "import matplotlib, seaborn"`. If a package is missing,
report it and offer code or a fallback; do not install packages without
approval, and avoid assuming version numbers.

## Matplotlib: object-oriented pattern

Prefer the object-oriented API: create `fig, ax = plt.subplots(...)` once,
call methods on `ax`, and use `layout="constrained"` so titles and labels fit
without manual `tight_layout` calls. Avoid `pylab` and mixing `plt.plot` with
an existing `ax`.

```python
"""Complete static line chart using the Matplotlib object-oriented API."""
import matplotlib.pyplot as plt


def plot_monthly_active_users(months, active_users, output_path):
    """Plot monthly active users to a PNG file and close the figure."""
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.plot(
        months,
        active_users,
        color="#0072B2",
        linewidth=2,
        marker="o",
        markersize=4,
        label="Active users",
    )
    ax.set_title("Monthly active users", loc="left")
    ax.set_xlabel("Month")
    ax.set_ylabel("Active users (thousands)")
    ax.grid(axis="y", color="#D9D9D9", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    active = [12.4, 13.1, 11.8, 14.6, 15.2, 16.9]
    with plt.rc_context({"font.size": 10, "axes.titlesize": 13}):
        plot_monthly_active_users(months, active, "active-users.png")
```

Notable choices:

- The reusable function owns its figure, saves an explicit path, and closes the
  figure so repeated calls do not leak open figures.
- `plt.rc_context({...})` scopes style changes to the block; prefer it over
  mutating `plt.rcParams` globally.
- `fig.savefig(..., dpi=150, bbox_inches="tight")` controls resolution and
  prevents clipped labels. Put the legend or long labels inside the figure or
  leave room for `bbox_inches="tight"` to include them.
- Works for bars, scatter, or subplots by swapping the drawing call; keep one
  `ax` per panel and pass `ax=ax` down to helpers.
- For a log axis, call `ax.set_yscale("log")` only after confirming all plotted
  values are positive, and label the scale in the axis title.
- For subplots, keep shared axes aligned with `sharex=True` or
  `sharey=True` and keep scales comparable when panels are meant to compare.

## Seaborn: axes-level functions on long-form data

Seaborn expects tidy data: one row per observation with columns for the
variables. Name columns with units or a clear code and map them to `x`, `y`,
`hue`, `style`, or `col`. Axes-level functions such as `lineplot`,
`scatterplot`, `histplot`, `boxplot`, and `barplot` accept `ax=` and return a
Matplotlib axes, so they compose with the object-oriented pattern above.

```python
"""Static Seaborn examples using long-form data."""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def make_revenue_data():
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    rows = []
    for region, base in {"North": 120, "South": 95, "West": 140}.items():
        for i, month in enumerate(months):
            rows.append(
                {
                    "region": region,
                    "month": month,
                    "revenue_kusd": base + i * 6.5 + (i % 2) * 2.0,
                }
            )
    return pd.DataFrame(rows)


def plot_revenue_by_region(df, output_path):
    """Axes-level line plot placed on an explicit Matplotlib axes."""
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    sns.lineplot(
        data=df,
        x="month",
        y="revenue_kusd",
        hue="region",
        style="region",
        palette="colorblind",
        markers=True,
        dashes=False,
        ax=ax,
    )
    ax.set_title("Monthly revenue by region", loc="left")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (USD thousands)")
    ax.legend(
        title="Region",
        frameon=False,
        loc="upper left",
        bbox_to_anchor=(1.02, 1),
    )
    sns.despine(ax=ax)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_revenue_facets(df, output_path):
    """Figure-level faceted line chart; Seaborn owns the figure."""
    grid = sns.relplot(
        data=df,
        x="month",
        y="revenue_kusd",
        hue="region",
        col="region",
        col_wrap=2,
        kind="line",
        palette="colorblind",
        marker="o",
        height=3,
        aspect=1.4,
        facet_kws={"sharey": True},
    )
    grid.set_axis_labels("Month", "Revenue (USD thousands)")
    grid.set_titles("{col_name}")
    grid.figure.suptitle("Monthly revenue by region", x=0.01, ha="left")
    grid.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(grid.figure)


if __name__ == "__main__":
    sns.set_theme(style="whitegrid", context="notebook")
    data = make_revenue_data()
    plot_revenue_by_region(data, "revenue-by-region.png")
    plot_revenue_facets(data, "revenue-facets.png")
```

### Axes-level versus figure-level

- **Axes-level** (`lineplot`, `scatterplot`, `histplot`, `boxplot`, `heatmap`):
  accept `ax=`, draw onto that axes, and let Matplotlib own the figure. Use for
  dashboards, multi-panel layouts, and shared styling.
- **Figure-level** (`relplot`, `displot`, `catplot`, `lmplot`): create and
  manage their own figure or `FacetGrid`; they do **not** accept `ax=`. They
  add `col`, `row`, and `col_wrap` faceting. Customize through the returned
  object (`set_axis_labels`, `set_titles`, `figure`), and save with the grid's
  `savefig` or `grid.figure.savefig`.
- Do not create a Matplotlib figure first and then call a figure-level
  function. Do not call `sns.despine()` without the right axes when working in
  a multi-panel figure; pass `ax=` or call it once per axes.

### Palette semantics

- **Qualitative** for unordered categories: `palette="colorblind"` or another
  colorblind-safe qualitative set. Map columns such as `hue="region"` and keep
  the category-to-color mapping stable across charts. For explicit control,
  pass a dictionary with `palette={"North": "#0072B2", ...}`.
- **Sequential** for ordered magnitude: pass a perceptual ramp such as
  `palette="Blues"` or a Matplotlib colormap to heatmaps and color encodings.
  Label the colorbar and state which end means more.
- **Diverging** for signed deviation around a real midpoint: use a diverging
  palette such as `"vlag"` or `"coolwarm"` and set the center explicitly (for
  example `center=0` in `sns.heatmap` or `vmin`/`vmax` symmetric around the
  midpoint). Do not use diverging palettes for unsigned values.
- Avoid rainbow-style palettes such as `"jet"` or `"hls"`; they are not
  perceptually ordered and create false boundaries.

### Styling

- `sns.set_theme(style="whitegrid", context="notebook")` sets a consistent theme
  for a session. Call it once per script or notebook, or scope styling with the
  `sns.axes_style(...)` and `sns.plotting_context(...)` context managers when
  embedding in a larger application.
- `sns.despine(ax=ax)` removes chartjunk; for faceted grids, apply it to the
  relevant axes. Keep text sizes readable at output size; use `context="talk"`
  only for slides, not dense report figures.

## Pitfalls to check

- **Global state leaks:** `sns.set_theme` and direct `plt.rcParams` changes
  affect later plots. Use context managers or restore settings after rendering.
- **Pyplot mixing:** avoid `plt.plot` after creating `ax`; call `ax.plot` or
  pass `ax=ax` to Seaborn. Close figures after saving in scripts.
- **Default aggregation:** `barplot` and `pointplot` aggregate by default. Pass
  pre-aggregated data or set the estimator and interval explicitly, and define
  what the error bar means (see [statistical integrity](statistical-integrity.md)).
- **Overlapping labels:** put long category names on horizontal bars instead of
  rotating them; shorten or wrap labels, and use `constrained_layout` plus
  `bbox_inches="tight"` to avoid clipping.
- **Legend collisions:** move legends outside the axes with `bbox_to_anchor`,
  turn off frames, or direct-label series when few. In facets, suppress
  duplicate legends or place one shared legend.
- **Ordering:** set explicit category order for sorted bars or categorical
  axes; otherwise category order may be alphabetical or data-dependent.
- **Color and count:** confirm `hue` does not create more categories than the
  palette can distinguish; facet or group instead.
- **Export:** save with an explicit dpi and tight bounding box, then open the
  exported file to verify text, legends, and margins. Save before `plt.show()`.
