# Palette and accessibility

Color must support the chart's meaning and survive color vision differences,
low-contrast displays, dark or light themes, and grayscale printing. Choose the
palette by the data's semantics, then verify contrast and redundant cues.

## Match the palette to the data semantics

| Data pattern | Palette family | Rules |
| --- | --- | --- |
| Ordered magnitude (counts, rates, density) | Sequential | One hue family or a perceptually ordered multi-hue ramp; lightness changes monotonically from light to dark |
| Signed deviation around a meaningful midpoint | Diverging | Two contrasting hues with a neutral or light center; center the scale at the meaningful midpoint such as zero, a target, or a baseline |
| Unordered categories | Qualitative | Distinct hues with similar perceived weight; keep to roughly six to eight categories before grouping, faceting, or using direct labels |
| Cyclic or phase data (if needed) | Cyclic | A hue ramp that wraps around without a misleading seam; label the phase reference |

### Sequential palettes

- Use for magnitude, including counts, rates, density, and intensity.
- A perceptually ordered palette has monotonic lightness, so the darkest or
  lightest mark always means the same end of the scale. Avoid rainbow or
  multi-hue ramps whose midtones disappear or introduce false boundaries.
- State the direction: "darker means more" belongs in the colorbar label,
  title, or caption. Label colorbar ticks with units.
- For heatmaps, consider a capped or clipped scale when a few outliers would
  wash out the rest; state the clipped values rather than silently changing the
  range.

### Diverging palettes

- Use only for signed values with a real midpoint: zero change, target versus
  actual, or a baseline difference. Center the color scale on that midpoint.
- Use symmetric limits around the midpoint when comparing positive and
  negative magnitudes; an asymmetric scale exaggerates one side.
- Label both ends and the midpoint, including units. In heatmaps, set the
  center explicitly to the midpoint value.
- A diverging palette is wrong for unsigned data such as volume or counts;
  use sequential instead.

### Qualitative palettes

- Use for unordered categories such as regions, product lines, or groups.
- Keep to roughly six to eight distinct hues. Beyond that, read accuracy drops
  and colors become hard to distinguish; group small categories, facet into
  small multiples, or use direct labels.
- Order categories meaningfully and keep the color mapping fixed when filters
  or subsets change. Do not let a category change color between charts.
- Give every category a stable label, not "Series 1" or an unlabeled legend.

## Colorblind-safe palettes

- Avoid relying on red versus green or on subtle blue versus purple
  differences. Choose palettes designed for color vision deficiency, such as
  colorblind-safe qualitative sets and perceptually uniform sequential ramps.
- Test with a color vision simulator or convert a screenshot to a
  deuteranopia and protanopia approximation when the chart matters.
- Vary lightness as well as hue between adjacent categories. If two colors
  differ only by hue and have similar lightness, they may merge in grayscale or
  for a colorblind reader.
- Avoid pure, highly saturated colors that vibrate against the background.
  Use slightly muted tones with enough saturation to separate.

## Contrast and theme

- Text should reach at least a 4.5 to 1 contrast ratio against its background
  for normal-size labels; larger titles and bold labels can use a lower ratio
  but still need clear separation.
- Lines, markers, bars, and error bars must contrast with the background and
  with adjacent marks. Thin pale lines on white often fail.
- Keep gridlines and axes subordinate to data: light gray and thin in light
  themes, darker but low-contrast in dark themes. Never let gridlines overpower
  marks.
- Support **light and dark modes** with semantic colors instead of hardcoded
  one-theme values. Do not export light-theme labels onto a dark background or
  rely on a transparent background that turns black in a viewer.
- In dark themes, avoid simply inverting the light palette. Saturated dark
  blues disappear; pick colors that keep luminance separation against the dark
  surface.
- Check exported PNG and SVG output with the intended background, including in
  slides and documents that may apply their own theme.

## Redundant encoding

Never make color the only channel carrying critical information:

- Add marker shape and line style for categorical series.
- Use direct labels at line ends or next to bars in addition to a legend.
- Use text annotations, patterns, hatching, or value labels for important
  points and thresholds.
- For ranges and uncertainty, differentiate line, band, and marker treatment,
  not just hue.

## Print and grayscale

- Convert a copy of the chart to grayscale and check that groups and magnitude
  still separate by lightness, position, or style.
- Avoid rainbow scales and red/green pairs for anything printed.
- Ensure contrast survives on paper and in low-quality printouts; pale fills
  often disappear. Pair fills with outlines or labels.
- Keep colorbar ranges readable without color if the chart is printed.

## Direct labels and annotations

- Prefer direct labels over legends when space allows: label the last point of
  a line, the end of a bar, or a cluster of points.
- Annotate important values, thresholds, and outliers with concise text that
  includes units. Do not float labels far from the mark without a leader line.
- Resolve label collisions by adjusting positions, shortening text, or moving
  the legend; do not stack labels until they overlap.
- Give annotations enough contrast and do not place them over busy marks.
- Keep annotation count low; one or two callouts beat labels on every point.

## Accessibility beyond color

- Use readable font sizes for the medium. Charts viewed on phones need larger
  labels and fewer ticks than print figures.
- Keep titles, axis titles, and legends visible in the exported artifact; do
  not rely on surrounding slide text for units.
- Provide alt text or a short summary for charts published in HTML or docs.
  Include the main takeaway and key numbers.
- For interactive charts, ensure hover is not the only way to read values;
  provide a visible summary, data table, or static fallback.
- Avoid thin, low-contrast strokes for focus indicators and data marks.
  Respect reduced-motion settings if the chart animates.

## Quick palette check

1. What does color mean here? Choose sequential, diverging, or qualitative to
   match it.
2. Does the palette still read in grayscale and under a colorblind simulation?
3. Is there text or shape redundancy for every color-coded meaning?
4. Does every text and mark meet contrast against the actual background?
5. Does it work in both light and dark presentations, and in the exported
   format the audience will receive?
6. Can the color legend or colorbar be read without hunting across the chart?
