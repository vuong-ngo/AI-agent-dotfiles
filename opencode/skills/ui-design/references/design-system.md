# Design system

A design system is a shared source of truth for tokens, components, patterns, and their documentation. Create it to reduce repeated decisions and defects, not to collect abstractions.

## When to create or extend one

Create or extend tokens and components when one or more conditions holds:

- The same UI pattern appears three or more times, or across at least two screens, and inconsistency causes user confusion or maintenance cost.
- Multiple contributors or teams build the same product surfaces, or the product needs theming, white-labeling, or light/dark parity at scale.
- Accessibility or behavior fixes need one place to land rather than per-screen patches.
- A component already exists in the project and the new screen needs its behavior, not a lookalike.

Do not create a design system for:

- A one-off prototype or a single page whose flow is still unvalidated.
- A pattern with only one known use and no reuse requirement.
- A speculative component library with no consumers. Build the second use case first, then extract.
- A wrapper around every CSS property or every platform primitive.

If the project already has a design system, extend it through its conventions and contribution path instead of creating a parallel one.

## Layers

Keep four layers distinct so changes stay local:

1. **Tokens** - named values for color, typography, spacing, radii, borders, shadows, motion, and layering. Split into primitive palette values and semantic role tokens.
2. **Base styles** - resets, typography defaults, focus-visible defaults, link styles, and global accessibility behavior.
3. **Components** - reusable UI pieces with defined anatomy, variants, sizes, states, and keyboard behavior.
4. **Patterns and templates** - compositions that solve a recurring product problem (form layout, page header, empty state, data table page). Document them without over-constraining every page.

## Naming

- Use semantic names at the consumption layer: `color.text.primary`, `color.surface.raised`, `space.4`, `radius.md`, `text.heading.lg`. Reserve appearance names (`blue.600`, `neutral.100`) for primitives.
- Use kebab-case for CSS custom properties and a consistent kebab or camel case in JSON. Do not mix naming schemes across token categories.
- Keep names stable. If a semantic meaning changes, add a new token or document a migration; do not silently redefine `success` as a warning.
- Include state and variant roles in names where needed: `color.action.primary.bg.hover`, `color.border.focus`, `space.component.md`. Avoid vague names such as `color.misc`, `space.big`, or `z-index-high`.
- Name components by what they are (`Button`, `TextField`, `Dialog`), variants by intent (`primary`, `secondary`, `ghost`, `danger`), and sizes by t-shirt size (`sm`, `md`, `lg`) when size is the only difference. Avoid color-named variants such as `blueButton`.
- Name states consistently with CSS and ARIA concepts: `default`, `hover`, `focus-visible`, `active`, `disabled`, `loading`, `error`, `success`, `selected`, `open`, and `closed`.

## Token examples

```css
:root {
  /* Primitives */
  --blue-600: #1d4ed8;
  --blue-700: #1e40af;
  --neutral-0: #ffffff;
  --neutral-900: #111827;

  /* Semantic color */
  --color-action-primary-bg: var(--blue-600);
  --color-action-primary-bg-hover: var(--blue-700);
  --color-action-primary-fg: var(--neutral-0);
  --color-text-primary: var(--neutral-900);
  --color-surface-raised: var(--neutral-0);
  --color-focus-ring: var(--blue-600);

  /* Scales */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --radius-md: 0.5rem;
  --text-body: 1rem;
  --leading-body: 1.5;
  --z-modal: 400;
}
```

```json
{
  "space": { "1": "0.25rem", "2": "0.5rem", "4": "1rem", "6": "1.5rem" },
  "radius": { "sm": "0.25rem", "md": "0.5rem", "full": "9999px" },
  "color": {
    "surface": { "page": "{neutral.50}", "raised": "{neutral.0}" },
    "text": { "primary": "{neutral.900}", "secondary": "{neutral.700}" },
    "action": {
      "primary": { "bg": "{blue.600}", "bgHover": "{blue.700}", "fg": "{neutral.0}" }
    }
  }
}
```

- Document token values, intended use, theme behavior, and contrast constraints. Do not expose unused tokens in the public docs.
- Keep scale steps meaningful. If a token has one consumer and no semantic reason, it may be a local value instead.

## Component API and variants

- Start from the HTML element the component wraps (button, input, dialog, nav) and preserve its native attributes and semantics. Forward relevant attributes, event handlers, and refs in the project's idiomatic way.
- Keep the public API small. Expose intent variants and sizes, plus slots or children for composition, rather than dozens of styling booleans. Boolean props multiply combinations and create unmaintainable state matrices.
- Prefer composition over configuration: a `Card` with slots for header, body, and actions is easier to extend than a card with many display toggles.
- Support controlled and uncontrolled usage only when the stack and product need both; document the contract. Provide sensible defaults and avoid required props that could be inferred.
- Accessibility behavior belongs inside the component: labels, focus management, keyboard handling, ARIA state, disabled semantics. Consumers should not have to rebuild it.
- Do not allow arbitrary style overrides as the primary extension path. If overrides are allowed, document the supported surface (class names, CSS variables, slots).

Example component documentation contract:

```text
Button
- Purpose: trigger an action.
- Anatomy: leading icon (optional), label (required), trailing icon (optional), loading indicator.
- Variants: primary, secondary, ghost, danger. Sizes: sm, md, lg.
- States: default, hover, focus-visible, active, disabled, loading.
- Accessibility: native <button>, visible label, 44px min touch height where possible,
  loading announces status and blocks duplicate activation.
- Do not: use for navigation (use Link), hide the accessible name, put more than one primary button in a region.
```

## States matrix

Document required states per component and keep implementation and tests aligned. Example:

| Component | Required states | Notes |
| --- | --- | --- |
| Button | default, hover, focus-visible, active, disabled, loading | Loading keeps width and label context. |
| TextField | default, focus-visible, filled, disabled, read-only, error, success, pending | Label and hint always visible; error linked to input. |
| Checkbox/Radio | default, hover, focus-visible, checked, disabled, error | Native input or equivalent semantics; label clickable. |
| Select/Combobox | default, open, focus-visible, disabled, error, empty | Keyboard model documented; empty state in the listbox. |
| Dialog | open, closing, pending, error | Focus enters, is contained, and returns; Escape closes unless blocked. |
| Tabs | default, hover, focus-visible, selected, disabled | Arrow keys move between tabs; panel state included. |
| Toast | visible, dismissing, dismissed, undo | Live region, pause on hover/focus, no auto-dismiss for errors. |
| DataTable | loading, empty, error, filtered-empty, sorted, selected | Captions, scopes, row actions named with context. |

## Documentation

Each documented component or pattern should include:

- Purpose and when to use it, plus when to use a different component.
- Anatomy diagram or annotated structure and responsive behavior.
- Variants, sizes, and states with live examples when the project has a preview environment.
- Keyboard behavior and accessibility notes, including focus order and screen-reader announcements.
- Content guidelines: label length, tone, capitalization, icon usage, and localization notes.
- Code usage with real props and contrast guidance.
- Related components, deprecations, and version history.

Keep docs next to the code or in the project's existing docs location. If the project has a component gallery or Storybook, use it; otherwise a documented Markdown page plus working examples is enough. Do not invent tooling that the stack does not use.

## Governance and maintenance

- Assign an owner or review group for tokens and shared components. Changes to shared primitives need review for visual, accessibility, and API impact.
- Define a contribution path: proposal, existing-pattern check, design review, implementation, docs, tests, and release. Keep it proportional to team size.
- Version changes or use deprecation labels. Do not remove or rename a public token or component without warning and a migration path.
- Add checks where available: unit tests for behavior, keyboard interaction tests, screenshot or visual regression tests, and accessibility audits in CI. Do not claim coverage from tools alone; manual keyboard and screen-reader checks still matter.
- Review unused tokens and components periodically and delete them after migration. A smaller system stays usable.
- Watch for drift: compare new screens to existing tokens and variants, and fix the system or the screen deliberately rather than letting one-off overrides accumulate.

## Avoiding over-abstraction

- Abstract after the second or third real use, not before. Duplication that reveals the right API is cheaper than an abstraction built from guesses.
- Do not build universal layout components, wrapper divs with dozens of style props, or design-system equivalents of every CSS property. Let layout use normal CSS or the framework's layout primitives.
- Prefer native elements and composition. A "Flex" or "Box" component is justified only if it removes real repeated complexity or is required by the styling approach.
- Do not hide essential behavior behind configuration. If every consumer disables a feature, remove it.
- Avoid pixel-polymorphism: two components that look the same but have different semantics should stay separate.
- Measure success by fewer defects, faster delivery, and consistent accessible behavior, not by component count.
