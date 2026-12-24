# UI review checklist

Use this checklist after implementation or when reviewing a design. Mark each item Pass, Fail, N/A, or Unverified. If no browser or renderer was used, review code only and label visual and interactive items Unverified.

## How to prioritize

- **P0 - Blocker:** prevents task completion, excludes users from a core flow, loses data, or makes essential content unusable. Fix before shipping.
- **P1 - Major:** creates confusion, inconsistency, inaccessible states, or significant friction; fix in the current change or immediately after with a tracked plan.
- **P2 - Polish:** improves clarity or consistency without blocking the task.
- Record evidence for failures: screen or component, width or theme, steps, expected vs actual, and whether browser or code review found it.

## Verification coverage

| Check | Expected evidence |
| --- | --- |
| Rendered widths | Inspected at roughly 390px, 1440px, and one width between; 200% zoom or 320px equivalent when practical. |
| Themes | Light and dark checked if both are supported; grayscale or forced-colors spot check if available. |
| Keyboard | Tabbed through the main flow and key overlays; focus visible, order logical, Escape works, focus returns. |
| States | Default, hover, focus-visible, active, disabled, loading, empty, error, and success checked where applicable. |
| Accessibility tree | Roles, names, headings, landmarks, and live-region behavior inspected with browser tools or a screen reader when available. |
| Content and data | Long labels, empty data, error data, and validation messages exercised. |
| Project checks | Existing lint, type check, tests, and build run if present; results reported. |
| Unverified | Any untested width, browser, state, or criterion stated explicitly. |

## Usability and flow

- [ ] The first screen makes the page purpose, main task, and primary action clear without prior knowledge. (P0 if not)
- [ ] One primary action per view or region; secondary and destructive actions are visually and verbally distinct.
- [ ] The flow matches the user's goal with no unnecessary steps, dead ends, or surprise navigation.
- [ ] Labels and buttons use specific verbs and one term per concept; no vague "Submit", "OK", or "Click here" on important actions.
- [ ] Recoverable actions offer undo or confirmation; destructive actions name the object and consequence and never default to the destructive choice.
- [ ] Forms preserve input on errors and do not block paste, password managers, or autofill.
- [ ] Links, buttons, and toggles behave as their appearance promises (actions vs navigation, selected vs available).
- [ ] No dark patterns: no confirmshaming, hidden costs, pre-checked optional consent, or fake urgency.

## Visual hierarchy

- [ ] Page title, main content, and primary action are immediately distinguishable; a squint or grayscale view preserves the intended order.
- [ ] Headings follow a logical visual hierarchy and match semantic heading levels. (P1)
- [ ] Grouping is clear through proximity and alignment; related items sit closer than unrelated groups.
- [ ] Spacing follows the project's scale; no arbitrary one-off gaps, cramped sections, or uniform gaps that erase grouping.
- [ ] Typography uses a limited, consistent scale and weight set; body text is at least 16px and comfortable to read.
- [ ] Prose line length is bounded (roughly 45-75 characters); long text, labels, and numbers wrap or truncate gracefully with access to the full value.
- [ ] Icons are consistent in style and size, aligned with text, and never the only cue for a critical action or status.
- [ ] Decoration does not compete with content; shadows, gradients, and accent colors have a purpose.

## Responsive and layout

- [ ] No horizontal page scrolling at roughly 320-390px width or at 200% zoom. (P0)
- [ ] Layout at 390px, about 768px, and 1440px shows intentional structure changes, not squeezed desktop content.
- [ ] Page content is width-bounded on very wide screens; text and forms do not stretch to unreadable lines.
- [ ] Flex and grid children shrink correctly (`min-width: 0`), and media respects container width without distortion.
- [ ] Tables handle narrow widths deliberately (scroll region, priority columns, or stacked rows) with labels and keyboard access.
- [ ] Sticky headers, footers, and banners never fully obscure focused elements or essential content.
- [ ] Mobile safe areas and browser chrome do not hide primary actions; dialogs and menus fit the viewport with internal scrolling.
- [ ] Layout uses logical properties or otherwise behaves in supported writing directions.

## Components and states

- [ ] Every interactive component has default, hover, focus-visible, active, disabled, and loading states where applicable.
- [ ] Selected or current states are visibly and programmatically exposed (`aria-current`, `aria-selected`, `aria-pressed`, or native checked).
- [ ] Disabled controls are understandable; where the reason is unclear, an adjacent explanation exists. Pending actions prevent duplicates without losing focus context.
- [ ] Loading states use skeletons for known layouts or spinners for short unknown waits, announce status, and avoid layout shifts and endless shimmer.
- [ ] Empty states explain why the region is empty and offer the next action; no-results states keep filters visible and offer clear or reset.
- [ ] Error states identify the field or region, explain the problem and fix in text, and offer recovery; no raw errors or blank regions are shown to users.
- [ ] Success states confirm the outcome specifically and do not block the next task.
- [ ] Toasts are dismissible, pause on hover and focus, do not auto-dismiss errors, and are not the only channel for important information.
- [ ] Tabs, dialogs, menus, and comboboxes follow expected keyboard behavior and return focus correctly.

## Accessibility (WCAG 2.2 AA summary)

- [ ] Semantic landmarks and a sequential heading outline are present; one `<main>` and one logical `<h1>`. (P1)
- [ ] All actions work by keyboard in logical order with no traps and no positive `tabindex`. (P0)
- [ ] Visible focus exists on every interactive element and meets 3:1 contrast (2.4.7). (P0)
- [ ] Focused elements are never fully hidden by sticky headers, footers, banners, or overlays (2.4.11). (P1)
- [ ] Text contrast is at least 4.5:1 for normal text and 3:1 for large text; UI boundaries, focus rings, and meaningful graphics meet 3:1. (P0)
- [ ] No meaning relies on color alone; links, errors, statuses, charts, and selections have text or shape cues. (P0)
- [ ] Every input has a visible, programmatically associated label; hints and errors are connected and errors are identified in text. (P0)
- [ ] Error summary and focus handling work after invalid submission; input is preserved and redundant entry is avoided. (P1)
- [ ] Status messages and async updates are announced through appropriate live regions (4.1.3). (P1)
- [ ] Pointer targets are at least 24x24 CSS px or meet a WCAG 2.2 exception (2.5.8); touch controls are preferably 44x44 or larger. (P1)
- [ ] Reflow works at 320px equivalent, 200% text zoom, and increased text spacing without clipped or hidden content (1.4.10, 1.4.4, 1.4.12). (P0/P1)
- [ ] Images have appropriate alt text; decorative graphics are hidden; media has captions, transcripts, or descriptions where required. (P1)
- [ ] `prefers-reduced-motion` is respected and moving content over 5 seconds can be paused, stopped, or hidden. (P1)
- [ ] Accessible names match visible labels, icon-only buttons are named, and ARIA is used only when native semantics are insufficient. (P1)
- [ ] Page title and language are set; route changes move focus and update the title. (P1)

## Content and trust

- [ ] Headings, labels, and messages use plain language and explain unfamiliar terms; tone is consistent.
- [ ] Empty, loading, and error copy tells users what is happening and what to do next; no lorem ipsum or developer jargon remains.
- [ ] Destructive and irreversible actions include consequences, confirmation, or undo.
- [ ] Pricing, permissions, data use, and limits are stated clearly before commitment.
- [ ] Long, localized, and unusual content (names, numbers, URLs, emoji) has been considered for wrapping and layout.
- [ ] Placeholder content is removed or clearly marked as sample data.

## Implementation consistency

- [ ] Existing tokens, components, and patterns were reused where appropriate; new ones follow project conventions and documentation.
- [ ] No hard-coded colors, spacing, or type values bypass tokens without a documented reason.
- [ ] DOM order, visual order, and keyboard order agree; no interactive element is nested inside another interactive element.
- [ ] CSS does not rely on fixed heights for text containers, viewport-only units for body text, or `!important` to patch specificity conflicts.
- [ ] State is managed consistently (loading, error, empty, pending) and duplicate submissions are prevented.
- [ ] Console has no new errors or warnings from the changed code; network failures are handled.
- [ ] Changed files are minimal and unrelated code was not reformatted or removed.
- [ ] Tests or checks cover the new behavior where the project supports them, and missing test coverage is stated.

## Reporting format

Report findings in priority order with location, evidence, impact, and recommended fix. Separate verified results from unverified assumptions, and list the widths, themes, and input methods actually exercised. State if visual verification was not possible and the review was code-only.
