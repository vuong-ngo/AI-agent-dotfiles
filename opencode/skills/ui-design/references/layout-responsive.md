# Layout and responsive design

Use a content-driven layout that adapts structure, not just scale. Verify at roughly 390px and 1440px, plus at least one width in between and 200% zoom.

## Start from content and tasks

- Inventory the page's regions and priority order: navigation, page title, primary action, main content, supporting details, and footer.
- List real content shapes: short and long labels, numbers, images, tables, errors, empty regions, and localized strings. Design for the longest and emptiest cases.
- Decide the main task at each width. On mobile, keep the primary task and the path to it first; secondary panels can move below or into disclosures.
- Choose breakpoints where the content stops working, not because a device name exists.

## Spacing scale

- Use a 4-point base with an 8-point rhythm for layout spacing. A practical scale: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96px. Define it once as tokens such as `--space-1` through `--space-12`.
- Keep spacing semantic: component padding is usually tighter than the gap between components, which is tighter than the gap between page sections.
- Typical starting points: 8-12px control inner padding vertically and 12-16px horizontally; 16-24px between related fields or cards; 32-64px between major sections. Adjust for density and input method, not decoration.
- Avoid arbitrary one-off values when a scale step is within a couple of pixels. If every spacing is unique, the scale is not being used.

## Grid and columns

- Use CSS Grid or Flexbox with `gap` for layout. A common starting grid is 4 columns at narrow widths, 8 at tablet, and 12 on desktop, with 16-24px gutters and 16-32px page margins.
- Separate the page container, grid, and content blocks. Cards and forms should not need to know the page width to look right.
- Let content define column spans. A login form does not need 12 columns; a dashboard may need a main column plus a narrower side column.
- Prefer intrinsic patterns such as `grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr))` for repeated cards when it fits the content and stack.

```css
.page {
  width: min(100% - 2rem, 72rem);
  margin-inline: auto;
}

.layout {
  display: grid;
  gap: var(--space-6);
  grid-template-columns: 1fr;
}

@media (min-width: 64rem) {
  .layout {
    grid-template-columns: minmax(0, 2fr) minmax(16rem, 1fr);
  }
}
```

## Max widths and readable measures

- Limit body text to roughly 45-75 characters per line (about 60-70ch is a useful target). Set `max-inline-size` on prose, not on full-width data regions.
- A common page container starts around 1200-1440px maximum, but let content density decide. Dashboards and tables may legitimately use more width than articles.
- Forms read best in a narrower column, often around 480-640px, unless fields are naturally wide. Do not stretch single-line inputs across a wide screen.
- On very wide screens, avoid a single narrow column of unrelated full-width cards. Use the space for better grouping or a side region with useful context.

## Breakpoints and mobile-first CSS

- Write base styles for the smallest supported width, then add complexity with `min-width` media queries. Avoid max-width overrides that fight each other.
- Common content breakpoints start around 30rem (480px), 40rem (640px), 48rem (768px), 64rem (1024px), and 80rem (1280px). Treat these as starting points, not required stops.
- Check awkward widths near 320px, 390px, 768px, 1024px, 1280px, and 1440px, plus zoomed states. Bugs often appear between named breakpoints.
- Prefer container queries or intrinsic sizing when a component is reused in different regions and the stack supports them; otherwise keep breakpoints component-aware through layout classes.

## Fluid type and containers

- Use `clamp()` to interpolate display headings or section spacing between a minimum and maximum, with a fixed fallback before it.
- Fluid type still needs readable extremes. Do not let body text shrink below 16px on mobile or grow into over-wide lines on desktop.
- Cap display text with `max-inline-size`, and balance headline wrapping with `text-wrap: balance` where supported, without relying on it for correctness.
- Do not use viewport-width font sizing (`vw` alone) for body copy; it fails zoom and creates tiny or huge text.

```css
h1 {
  font-size: 2rem;
  font-size: clamp(2rem, 1.5rem + 2vw, 3rem);
  line-height: 1.15;
}
```

## Touch targets and pointer spacing

- WCAG 2.2 AA requires a 24x24 CSS px minimum target for pointer inputs, with exceptions for spacing, inline links, equivalent controls, and essential cases (2.5.8).
- Use 44x44 or 48x48 CSS px for primary touch controls when practical, and keep at least 8px between adjacent small targets.
- Make the hit area at least as large as the visible control; do not shrink icon buttons to the icon size. Inline links inside sentences are exempt from the 24px rule but should remain comfortably tappable.
- Avoid hover-only menus for primary navigation on touch. If hover menus exist, support click, focus, Escape, and touch.

## Responsive tables and lists

- Let tables scroll horizontally inside a container with `overflow-x: auto` when column comparison requires full width. Give the scroll region an accessible name and make it keyboard focusable, for example `tabindex="0"`, `role="region"`, and an `aria-label`.
- For narrow screens, consider collapsing low-priority columns, stacking each row as a card with explicit field labels via `data-label`, or offering a detail view. Choose based on whether users compare rows or inspect one record.
- Never clip columns silently or shrink text below readable sizes to force a table into a narrow viewport. Keep row actions reachable and clearly named.
- Lists should wrap long values, place metadata under the title, and keep the row's primary action first in DOM order. Avoid nested horizontal scrolling inside every row.

## Overflow and text resilience

- Set `min-width: 0` on flex and grid children so they can shrink; otherwise long content or code can force horizontal scrolling.
- Use `overflow-wrap: anywhere` selectively for user-generated identifiers, URLs, or long unbroken strings. Do not break headings or labels unnecessarily.
- Use `max-width: 100%` and `height: auto` for content images and media; add explicit dimensions or `aspect-ratio` to prevent layout shift.
- Test long labels, 200% text zoom, browser find-in-page zoom, localization expansion, and empty values. The page should not scroll horizontally as a whole at 320px width.

## Layering and z-index

- Define a small z-index scale as tokens, for example: base 0, sticky 100, dropdown 200, overlay backdrop 300, modal 400, toast 500, tooltip 600. Adjust names and order to the product, but keep one source of truth.
- Avoid arbitrary values such as `9999`. Stacking contexts from transforms, opacity, filters, or containment can change which element wins regardless of z-index.
- Keep overlays near their trigger in the DOM when possible, or use a portal only when necessary. Ensure toasts do not cover focused controls or essential mobile actions.
- Sticky headers and bottom bars must not obscure focused elements or anchor targets; add scroll padding and margins that account for their height.

## Safe areas and viewport details

- On notched or gesture-driven devices, pad fixed or sticky elements with `env(safe-area-inset-*)` and use `viewport-fit=cover` only when the layout accounts for insets.
- Prefer dynamic viewport units such as `dvh` with a `vh` fallback for full-height mobile panels so browser chrome does not hide bottom actions.
- Keep primary actions visible above mobile keyboards or make containers scrollable. Do not place essential form actions only at the bottom of a tall non-scrolling panel.
- Use logical properties (`margin-inline`, `padding-block`, `inset-inline`) where practical so right-to-left layouts work when the product supports them.

## Verification widths

- Around 390px: single-column flow, no horizontal page scroll, readable type, tappable controls, bottom actions reachable, menus operable.
- Around 768px: transition layouts, tables, and side panels do not overlap or stretch awkwardly.
- Around 1440px: content is bounded, whitespace is intentional, and side regions do not become empty or over-wide.
- At 200% zoom and 320px equivalent width: content reflows, text is not clipped, and no two-dimensional page scrolling appears.
