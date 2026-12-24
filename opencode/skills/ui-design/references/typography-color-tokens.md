# Typography and color tokens

Define typography and color as reusable decisions, not per-screen preferences. Use semantic tokens so light/dark themes, contrast checks, and future changes stay manageable.

## Type scale

- Start with a 16px root size and define a limited scale. A practical starting set is 12, 14, 16, 18, 20, 24, 30, 36, and 48px; adjust to the brand and density rather than mechanically applying a ratio.
- Use no more than 3-4 sizes in one view and 2-3 font weights. Hierarchy should come from a clear jump between levels, not many near-identical sizes.
- Give each level a role: display, page title, section title, card title, body, label, caption, code. Map roles to tokens like `--text-heading-lg`, `--text-body`, and `--text-caption`.
- Use `rem` for text sizing so browser zoom and user font settings work. Avoid fixed pixel heights that clip when text grows.
- Display headings may use `clamp()` between minimum and maximum sizes, but body and controls should stay consistent and never fall below 16px for primary reading text.

| Role | Size (starting point) | Line height | Weight |
| --- | --- | --- | --- |
| Display | 36-48px | 1.1-1.2 | 600-700 |
| Page title (h1) | 28-36px | 1.2 | 600-700 |
| Section title (h2) | 22-28px | 1.25 | 600 |
| Card title (h3) | 18-20px | 1.3 | 600 |
| Body | 16px | 1.5-1.6 | 400 |
| Small/caption | 13-14px | 1.4-1.5 | 400-500 |
| Label/button | 14-16px | 1.2-1.4 | 500-600 |

- Keep line height inversely related to size: tighter for large headings, looser for body and long text; 1.5-1.6 for body is a safe default.
- Limit letter-spacing changes: slightly tighter for large headings if needed, slightly looser for uppercase labels. Do not rely on tracking to fix a poorly chosen font.

## Line length and rhythm

- Set prose measure with `max-inline-size: 65ch` (acceptable range roughly 45-75ch). Tables, code, and media may use wider containers.
- Use a spacing scale for paragraph, heading, and list margins; do not collapse all text into uniform spacing. A heading should sit closer to the content it introduces than to the section before.
- Left-align body copy. Avoid justified text without hyphenation, and avoid centered paragraphs beyond a line or two.
- Use `font-variant-numeric: tabular-nums` for columns of numbers and countdowns so values align.

## Font choices and fallbacks

- Prefer the project's existing font system or a system UI stack when brand requirements allow. System stacks avoid network requests and render quickly.
- Limit a product to one or two families: one for headings/display and one for body/UI, or a single versatile family with weights. Too many families slow loading and weaken consistency.
- Pair fonts that contrast in a controlled way (for example, a distinctive display serif with a neutral sans body) or share proportions. Test the pairing with real text in both themes before committing.
- Always define robust fallbacks, for example `font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;` and a serif fallback for editorial types. Fallback metrics differ, so test wrapping with the fallback active.
- Load custom fonts with `font-display: swap`, subset where the build pipeline supports it, and preload only critical faces. Do not block text rendering on a font file.
- Avoid fake bold or italic synthesized from a single weight when quality matters. Load the weights actually used.

## Semantic color tokens

- Organize color in two layers. Primitives name raw palette steps (for example `blue.600`, `neutral.100`); semantic tokens map them to roles (`surface.raised`, `text.primary`, `action.primary.bg`).
- Components consume semantic tokens, not primitive palette names or raw hex values. Renaming a palette step should not require touching every component.
- Name tokens by role and variant, not by appearance. `--color-surface-raised` stays true across themes; `--color-white-bg` stops being true in dark mode.
- Cover these role families at minimum: surfaces (page, raised, sunken, overlay), text (primary, secondary, muted, inverse, link), borders (subtle, default, strong, focus), actions/accent (default, hover, active, subtle, on-accent), and status (success, warning, danger, info with foreground, background, border, and icon usage).
- Define paired contrast usage in documentation: which text token is approved on which surface token, in both themes.

Starting token names as CSS custom properties (values are placeholders for a light theme; verify contrast in context before shipping):

```css
:root {
  --color-surface-page: #f8fafc;
  --color-surface-raised: #ffffff;
  --color-surface-sunken: #eef2f7;
  --color-text-primary: #111827;
  --color-text-secondary: #374151;
  --color-text-muted: #5b6472;
  --color-text-inverse: #ffffff;
  --color-border-subtle: #d7dde6;
  --color-border-strong: #6b7280;
  --color-border-focus: #1d4ed8;
  --color-accent: #1d4ed8;
  --color-accent-hover: #1e40af;
  --color-on-accent: #ffffff;
  --color-danger-bg: #fef2f2;
  --color-danger-text: #991b1b;
  --color-danger-border: #dc2626;
  --color-success-bg: #f0fdf4;
  --color-success-text: #166534;
  --color-success-border: #16a34a;
}
```

Example semantic JSON shape:

```json
{
  "color": {
    "surface": { "page": "{neutral.50}", "raised": "{neutral.0}" },
    "text": { "primary": "{neutral.900}", "secondary": "{neutral.700}" },
    "action": {
      "primary": {
        "bg": "{blue.700}",
        "bgHover": "{blue.800}",
        "fg": "{neutral.0}"
      }
    },
    "status": {
      "danger": { "bg": "{red.50}", "fg": "{red.800}", "border": "{red.600}" }
    }
  }
}
```

## Light and dark parity

- Define both themes as mappings from the same semantic tokens. Do not invert colors mechanically; adjust surfaces, borders, shadows, and status tints deliberately.
- Set `color-scheme: light dark`, or a per-theme `color-scheme`, so form controls, scrollbars, and native UI match the active theme.
- Respect `prefers-color-scheme` by default when both themes are supported, and provide an explicit user control if theme choice matters. Persist the choice and avoid a flash of the wrong theme if practical.
- Check every text/surface, border/surface, focus ring, disabled, and status combination in both themes. Dark themes often fail on elevated surfaces and muted text.
- Ensure images, illustrations, charts, and logos work in both themes, or provide theme-specific assets. Check shadows and translucency, which rarely invert cleanly.

## Contrast rules

- Normal text under 24px regular or under 18.66px bold needs at least 4.5:1 contrast (WCAG 1.4.3 AA).
- Large text (at least 24px regular or 18.66px bold) needs at least 3:1.
- UI components (control boundaries, focus indicators, toggle states) and meaningful graphics need at least 3:1 against adjacent colors (WCAG 1.4.11).
- Disabled controls are exempt from WCAG contrast, but should still be recognizable and readable enough to understand. Placeholder text is not a substitute for a visible label and must meet readable contrast.
- Avoid very light grays for body text, white text on mid-tone brand colors, and low-opacity overlays for essential content. Test opacity-composited colors, not just raw hex values.

## Never rely on color alone

- Pair status colors with text, icon shape, or pattern. Red/green-only indicators fail for color-vision differences and in grayscale print.
- Links in prose need an underline or other non-color cue, not just a different color. Focus rings need a visible shape and 3:1 contrast against adjacent colors.
- Charts need direct labels, patterns, or distinct shapes in addition to a categorical palette, plus a table or text summary when the data matters.
- Selected states need a checkmark, border, background change plus weight, or `aria-current`/`aria-selected` semantics, not only a hue shift.

## Token naming examples

- `--color-surface-page`, `--color-surface-raised`, `--color-surface-overlay`
- `--color-text-primary`, `--color-text-secondary`, `--color-text-on-accent`
- `--color-border-default`, `--color-border-strong`, `--color-border-focus`
- `--color-action-primary-bg`, `--color-action-primary-bg-hover`, `--color-action-primary-fg`
- `--color-status-success-bg`, `--color-status-success-fg`, `--color-status-success-border`
- `--space-2`, `--space-4`, `--radius-md`, `--text-body`, `--text-heading-lg`, `--shadow-raised`
- In JSON, mirror the same roles as nested groups. Use kebab-case or camelCase consistently, and document deprecated names with their replacements.

## Practical checks

- Render a sample page in every supported theme and scan for unreadable text, weak borders, invisible focus, and washed-out status messages.
- Test with a grayscale filter or forced-colors mode if available. Content and states should remain distinguishable.
- Verify computed contrast for primary text, secondary text, placeholders, buttons, focus rings, inputs, and status messages in both themes.
