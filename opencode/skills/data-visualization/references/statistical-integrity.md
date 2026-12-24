# Statistical integrity

A chart is an argument about data. Check the data, scales, aggregation, and
uncertainty before styling. When a claim cannot be supported by the data,
change the chart or soften the claim rather than polishing the visual.

## Baselines and scales

- **Bars and columns start at zero.** Length encodes the value, so any other
  baseline distorts the comparison. This includes stacked bars and area fills.
- **Lines may use a non-zero baseline** to reveal variation, but state the
  displayed range, keep tick labels legible, and avoid a range so narrow that
  noise looks like a trend. Disclose the truncation in the caption or axis.
- **Prefer zero and non-zero views together** when a small change matters:
  show the full-scale chart for context and a clearly labeled zoom or change
  chart beside it.
- **Never use a broken axis** to hide omitted values. Use small multiples or a
  clearly marked gap.
- **Log scales** require strictly positive values and an explicit label such as
  "log scale (base 10)". Keep tick labels in the original units, show minor
  ticks or reference values, and never silently drop zeros to make a log scale
  work.
- **Inverted axes** only when the direction is meaningful (for example depth
  below sea level) and clearly labeled.
- **Axis limits and ticks** must be consistent across panels to be compared.
  If panels use different scales, say so on every panel.
- **Units and multipliers** go in axis titles or tick labels: "Revenue (USD
  millions)", not "Revenue" with a mystery multiplier in a slide note.

## Aggregation and denominators

- State what each point or bar represents: raw observation, mean, median, sum,
  rate, or modeled estimate.
- **Show the denominator.** Counts and percentages answer different questions;
  a 50 percent change from 2 to 3 is different from 50 to 75. Include the base
  counts or a visible n.
- **Do not average ratios naively** across groups of different sizes; use
  weighted means or aggregate numerators and denominators first.
- **Beware Simpson's paradox.** A trend across all groups can reverse within
  each group. Plot the group-level data when grouping is meaningful.
- **Aggregation hides variation.** If bars are group means, overlay points or
  show spread and n. An aggregate line can hide divergent subgroups.
- **Time aggregation** changes the story: daily, weekly, and monthly series can
  show different peaks. State the window, how partial periods are handled, and
  whether values are sums, averages, or period-end snapshots.
- **Cumulative and rolling metrics** must say so. A cumulative line always
  rises; a rolling average hides turning points at the edges.

## Sample size and missing data

- Display or caption the sample size for every group being compared.
- Distinguish **missing**, **zero**, and **not applicable**. A missing sensor
  reading is not zero revenue.
- Do not silently drop rows. State exclusions (outliers removed, incomplete
  periods, failed responses) and how many rows each affects.
- For small n, show individual points instead of only a summary bar and avoid
  claims of significance. Very small groups belong in a table or an explicit
  note.
- Check for duplicate records, bot traffic, or repeated submissions before
  presenting counts as people or events.
- For sparse time series or categories, show gaps explicitly. Do not connect
  points across a gap or draw a zero bar for a missing period.

## Uncertainty

- **Every error bar or band needs a definition.** Say whether it is standard
  deviation, standard error, a confidence interval (and at what level), a
  prediction interval, or a credible interval.
- Show the sample size and the statistic being estimated. Do not mix standard
  error and standard deviation across panels without labeling each one.
- Prefer dot-and-interval plots over bar-and-whisker plots: the bar baseline
  and the error bar can imply different comparisons.
- When many intervals are shown, note multiplicity or avoid singling out the
  one that crosses a threshold.
- Bands must be distinguishable from the data line: label them in the legend
  and caption, and keep the band visible in grayscale.
- For modeled or forecast values, distinguish observed from predicted with line
  style, shading, or a vertical divider labeled with the forecast start.
- If uncertainty is not available, say so instead of implying precision with
  over-specific decimals.

## Binning and smoothing

- State bin width, boundaries, and whether bins are counts, shares, or
  densities. Histograms can look unimodal or bimodal depending on bin width;
  try a second width before making a strong shape claim.
- Avoid unequal bin widths without area normalization. Label the bin edges on
  the axis.
- For scatter plots with overplotting, use transparency, jitter, hexbin, or a
  two-dimensional histogram, and explain the mark.
- Smoothing must state the method and window. Over-smoothing can invent a
  trend; under-smoothing shows noise. Do not connect gaps through smoothing.

## Correlation, causation, and comparisons

- Correlation is not causation. Observational charts should use neutral
  language ("associated with", "moves with") unless the design supports causal
  claims.
- Check for confounders, time trends shared by both series, and aggregation
  level. A group-level correlation does not apply to individuals.
- Report correlation coefficients only with n and a sense of the pattern; a
  single coefficient hides non-linear relationships and outliers.
- Ranking charts should show the ranking variable and the base counts; rank
  changes from small numbers are unstable.
- When comparing groups, confirm they are measured the same way over the same
  window and in the same units.

## Cherry-picking risks

- **Cherry-picked ranges:** Do not choose start and end dates that manufacture
  a trend. Show the full available range or explicitly label the zoom window
  and why it was chosen. Check whether the start date is an outlier or the end
  date is incomplete.
- **Cherry-picked groups:** Do not show only the subgroup with the best result.
  Show the comparison group, exclusions, and how subgroups were selected.
- **Cherry-picked significance:** Repeated comparisons can produce "significant"
  findings by chance. Note multiple comparisons, avoid highlighting only one
  significant bar, and report effect sizes alongside uncertainty. A p-value is
  not an effect size and not a probability that the claim is true.
- **Cherry-picked visuals:** Avoid choosing colors that make one series appear
  highlighted as important unless the annotation explains the emphasis. Do not
  use color to encode significance without a legend or label.
- **Truncated or manipulated scales:** Check both axes, reversed axes, stacked
  baselines, and percentage growth from a tiny base.
- **Convenient denominators:** Do not switch between counts and percentages
  across panels to favor a conclusion. Keep the metric definition stable or
  label the switch.

## Captions and provenance

Every delivered chart should let a reader recover the basics without asking:

- data source, population or sample, and collection window;
- filters and exclusions, with counts;
- definitions of metrics, units, and aggregation windows;
- sample size and uncertainty definition where applicable;
- for modeled values, the model or method and whether forecasts are included;
- a note when the axis is truncated, logarithmic, indexed, or cumulative.

When the source data is sensitive, cite the source with a redacted identifier
and keep raw values out of labels, tooltips, and exported files.

## Quick numeric audit

1. Recompute a few plotted points from the source and compare to the chart.
2. Check totals: do stacked segments sum to the stated total and 100 percent?
3. Confirm zero versus null versus filtered rows.
4. Verify the time range and the first and last plotted period.
5. Check whether a different baseline or bin width changes the conclusion.
6. Look for the largest and smallest values and confirm they are real.
