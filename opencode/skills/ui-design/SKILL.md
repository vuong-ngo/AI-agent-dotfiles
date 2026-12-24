---
name: ui-design
description: Design and review usable, accessible web-first interfaces in HTML and CSS or an existing project stack. Use for layout, design tokens, component states, wireframes, WCAG 2.2 AA checks, responsive behavior, and browser verification at mobile and desktop widths.
---

# UI Design

Use this skill to plan, build, or review a user interface that people can understand, operate, and trust. It covers web-first responsive UI by default, implementation in HTML/CSS or the project's existing stack, and verification of rendered behavior.

## Defaults and inputs

- Assume a responsive web interface unless the request clearly targets a native app, desktop app, kiosk, or another platform. When the platform, framework, or target devices could change the approach, ask before designing or editing.
- Identify the users, their top tasks, success criteria, content, brand constraints, supported browsers and devices, and the project's existing components and tokens. Reuse what the project already has before adding anything new.
- Inspect the current pages, styles, and tests before proposing changes. Keep unrelated work intact and match existing conventions when they are sound.
- Do not copy visual trends, component libraries, or redesigns from memory as requirements. Verify unstable APIs, package behavior, or version-specific details with the project's installed versions or documentation first.
- Keep secrets, private user data, and internal source out of screenshots, browser traces, and external lookups.

## Workflow

1. **Clarify the brief.** Confirm the primary user, top task, entry point, success state, constraints, and platform/stack. Ask only questions whose answers change the design; state assumptions for the rest.
2. **Map the flow and sketch low fidelity.** List steps from entry to success, including empty, loading, error, and permission states. Draw a grayscale annotated wireframe before choosing visual styling. See [wireframing](references/wireframing.md).
3. **Set the foundation.** Define hierarchy and layout first, then spacing, typography, and semantic color tokens. Use a consistent spacing scale, readable line lengths, accessible contrast, and light/dark parity when both themes are supported. See [design principles](references/design-principles.md), [layout and responsive design](references/layout-responsive.md), and [typography and color tokens](references/typography-color-tokens.md).
4. **Specify every component and state.** For each interactive element, list applicable states: default, hover, focus-visible, active/pressed, disabled, loading/pending, empty, error, and success. Define keyboard behavior, validation, and status messaging before styling. See [components and states](references/components-and-states.md).
5. **Meet accessibility and responsiveness.** Target WCAG 2.2 AA and make the layout work from narrow mobile widths to wide desktop, including zoom, long content, and reduced motion. See [accessibility](references/accessibility.md) and [layout and responsive design](references/layout-responsive.md).
6. **Implement in the project stack.** Prefer semantic HTML and the project's existing framework, styling method, components, and tokens. Make the smallest coherent change. Do not add a design system for a one-off screen. See [design system](references/design-system.md).
7. **Verify rendered behavior.** Run the project's checks and inspect the interface at roughly 390px and 1440px widths, plus one intermediate width. In OpenCode, use the `browser-check` skill; in Antigravity, use the built-in `/browser` flow, or the equivalent browser tool available in the current environment. Check keyboard use, states, overflow, and console errors. See [Verification](#verification).
8. **Review and report.** Run the prioritized [UI review checklist](references/ui-review-checklist.md). Report what changed, what was verified in a browser or renderer, and what remains unverified.

## States to define

Mark each state as required, optional, or not applicable per component, and document how it looks and behaves.

| State | Expected behavior |
| --- | --- |
| Default | Resting appearance; readable label and clear affordance. |
| Hover | Optional pointer cue only; never the only signal of interactivity. |
| Focus-visible | Visible focus indicator with sufficient contrast; follows keyboard focus. |
| Active/pressed | Brief feedback while the control is being activated. |
| Selected/current | Persistent state for tabs, navigation, filters, and selected rows, with a non-color cue. |
| Disabled | Unavailable and not focusable; explain why nearby or in a tooltip when needed. Prefer hiding unavailable actions when explanation is impossible. |
| Loading/pending | Preserve layout and label context; announce status when work is not instantaneous. |
| Empty | Explain why there is nothing, what to do next, and offer the primary action. |
| Error | Identify the problem in text, mark the field or region, and give a recovery path. |
| Success | Confirm the outcome without blocking the next task. |

Not every component needs every state. Buttons, inputs, and data regions need at least the states listed in [components and states](references/components-and-states.md). Status must never be conveyed by color alone; pair it with text, an icon, or another cue.

## Accessibility checklist summary

Target WCAG 2.2 AA; use [accessibility](references/accessibility.md) for details and test steps.

- Use semantic HTML and landmarks (`header`, `nav`, `main`, `footer`), one logical `h1`, and sequential headings.
- Make every action keyboard operable in a logical order, with no keyboard trap and no positive `tabindex`.
- Keep focus visible and unobscured (2.4.7, 2.4.11); return focus after dialogs and route changes.
- Meet contrast: 4.5:1 for normal text, 3:1 for large text and required UI/graphics; never use color alone.
- Label every input visibly and programmatically; connect hints and errors; identify errors in text and announce them (4.1.3).
- Ensure target size is at least 24x24 CSS px or has sufficient spacing/exceptions (2.5.8); 44x44 or larger is a safer touch default.
- Support reflow at 320px equivalent and 200% text zoom without loss of content or horizontal page scrolling (1.4.10, 1.4.4).
- Provide text alternatives, captions/transcripts for media, and accessible names that match visible labels (2.5.3).
- Respect `prefers-reduced-motion` and provide pause/stop/hide for long or moving content.
- Use ARIA only when native semantics are insufficient; ARIA does not add keyboard behavior.

## Verification

- Run the project's real lint, type, test, and build commands when they exist and are relevant; do not invent commands. If none exist, say so.
- Inspect at roughly 390px and 1440px widths and one width in between (for example around 768px). Check page horizontal overflow, clipped text, hidden controls, focus order, and console/network errors. Include long strings, empty data, error data, and 200% zoom when practical.
- Exercise the main flow with synthetic data and one edge case. Do not submit payments, messages, deletions, or changes to live data without authorization.
- Use browser or renderer evidence for visual claims: screenshots, DOM/accessibility-tree inspection, computed styles, or recorded dimensions. If no browser or renderer is available, review the code instead and explicitly state that visual and interactive behavior is unverified.
- Prefer accessible-name-based selectors and report the URL without sensitive parameters. Avoid saving screenshots that contain personal data.
- If the project has no development server or preview path, use a static preview only when safe, or stop at code review.

## Reporting

Summarize the design decisions and changed files, the checks run with results, and any limitation. Mark verification as rendered, partially rendered (for example only one width), or code-reviewed only. List remaining states or breakpoints not exercised.

## Reference index

- [Design principles](references/design-principles.md): hierarchy, grouping, affordance, feedback, progressive disclosure, cognitive load, trust, and avoiding trend cargo-culting.
- [Layout and responsive design](references/layout-responsive.md): spacing scale, grids, max widths, breakpoints, fluid layout, touch targets, tables, overflow, layering, and safe areas.
- [Typography and color tokens](references/typography-color-tokens.md): type scale, line length and height, font fallbacks, semantic color tokens, light/dark parity, contrast, and token naming.
- [Components and states](references/components-and-states.md): required states and keyboard behavior for buttons, forms, navigation, tables, dialogs, toasts, tabs, cards, loading, and empty states.
- [Accessibility](references/accessibility.md): practical WCAG 2.2 AA rules, semantic HTML, focus, contrast, target size, reflow, motion, media, ARIA, names, and a manual test procedure.
- [Design system](references/design-system.md): when to create tokens and components, naming, documentation, component APIs, governance, and avoiding over-abstraction.
- [Wireframing](references/wireframing.md): user flows, content-first low-fidelity sketches, annotations, examples, and mapping wireframes to implementation.
- [UI review checklist](references/ui-review-checklist.md): prioritized checks for usability, hierarchy, responsiveness, states, accessibility, content, and implementation consistency.
