# Components and states

Specify each component as a small state machine: what it shows, what it does, and how it behaves with keyboard, pointer, and assistive technology. Use the project's existing components first; document only additions or changed states.

## Core state model

| State | When it applies | Required behavior |
| --- | --- | --- |
| Default | Always | Resting appearance and accessible name are clear. |
| Hover | Pointer devices | Subtle visual change; never the only affordance or required to discover actions. |
| Focus-visible | Keyboard or switch focus | Visible indicator with at least 3:1 contrast against adjacent colors; stays visible when scrolled into view. |
| Active/pressed | During activation | Brief tactile visual feedback; releases cleanly. |
| Selected/current | Persistent choice | Visual and programmatic state (`aria-current`, `aria-selected`, `aria-pressed`, or native checked). |
| Disabled | Action unavailable | Removed from tab order natively; reason explained when non-obvious. Prefer disabling during pending over hiding. |
| Loading/pending | Async work | Busy indicator, stable layout, prevented duplicate action, announced when needed. |
| Empty | Region has no items | Clear explanation and next step; not a blank box. |
| Error | Invalid input or failed load | Text description, location marker, and recovery path. |
| Success | Completed action or valid input | Confirmation that is perceivable and not solely color. |

- Not every state applies to every component. Mark required states per component and verify them in the rendered UI when possible.
- Keep state changes perceivable without color alone: add icons, text, borders, or weight changes, and expose state to assistive technology.

## Buttons and links

- Use `<button>` for actions and `<a href>` for navigation. Never attach click handlers to non-interactive elements without full keyboard and role support.
- Variants: primary (one per view or region), secondary, tertiary/ghost, and destructive. Destructive actions use danger styling and explicit wording ("Delete project", not "OK").
- Required states: default, hover, focus-visible, active, disabled, loading. Add selected/pressed for toggles using `aria-pressed`.
- Loading: keep the button width and label context ("Saving..."), prevent duplicate submission, and do not strand keyboard focus. Do not show a spinner with no accessible status.
- Icon-only buttons need an accessible name (`aria-label` or visually hidden text) and a 24x24px minimum target (44x44 preferred). Decorative icons use `aria-hidden="true"`.
- Explain disabled actions near the control or through an associated hint. Do not rely on hover-only tooltips for essential reasons.
- Links in prose keep underlines; navigation links can drop the underline when another persistent cue exists. Link text should make sense out of context ("View invoice", not "Click here").

## Inputs and forms

- Every input has a persistent visible `<label>` tied with `for`/`id`. Placeholder text is an example or hint, never the label. Group related controls with `<fieldset>` and `<legend>`.
- Required states: default, hover, focus-visible, filled, disabled, read-only, error/invalid, and success when validation feedback is shown. Include pending for async validation or submission.
- Write hints before the input and link them with `aria-describedby`. Mark required fields in text and use `required` or `aria-required="true"` consistently. Avoid asterisk-only legends.
- Validation: validate on blur or submit, not aggressively on every keystroke. Keep entered values after errors. Set `aria-invalid="true"` and connect a specific error message with `aria-describedby`.
- Error messages state what is wrong and how to fix it ("Enter a date after 1 March 2025"), not just "Invalid input". For multi-field forms, add an error summary at the top with links to each invalid field, move focus to it or announce it after submission, and keep field-level messages.
- Give submit buttons a specific label ("Create account", "Save changes") and a pending state. Support autocomplete tokens such as `email`, `name`, and `postal-code` where applicable (WCAG 1.3.5). Never block paste; allow password managers.
- Success feedback is specific and quiet: inline confirmation near the field or a persistent status message. Avoid clearing the whole form when a single field needs correction.

```html
<div class="field">
  <label for="email">Work email</label>
  <p id="email-hint">We use this for project updates.</p>
  <input id="email" name="email" type="email" autocomplete="email"
         aria-describedby="email-hint email-error" aria-invalid="true">
  <p id="email-error" class="error">Enter an email address like name@example.com.</p>
</div>
```

## Navigation

- Use one `<nav>` per navigation region with a distinct accessible name when multiple exist, and mark the current page with `aria-current="page"` plus a visual cue.
- Required states: default, hover, focus-visible, active, current, disabled/unavailable if applicable, and collapsed/open for mobile menus.
- Place a skip link first in the tab order ("Skip to main content") targeting `<main>` with `id="main"`. Add a visible focus style to the target or manage focus on same-page navigation.
- Mobile menu buttons control a disclosure with `aria-expanded` and `aria-controls`. Move focus predictably, close on Escape, return focus to the trigger, and keep the rest of the page reachable or inert as appropriate. Do not rely on hover dropdowns for primary navigation.
- Breadcrumbs are a `<nav>` with an ordered list; the current page is plain text, not a link. Keep labels short and recognizable.

## Tables and lists

- Use real `<table>` markup for tabular data with `<caption>`, `<th scope="col|row">`, and semantic sections. Do not build data tables from divs unless the stack offers no equivalent and you add full table semantics.
- Sortable headers are buttons inside `<th>` with `aria-sort` on the header cell. Announce the sorted column and direction visually and programmatically.
- Row actions have specific accessible names ("Edit invoice 1042"), not repeated "Edit" labels without context. Row selection uses checkboxes with a select-all control that exposes mixed state.
- Include loading, empty, error, and no-results states for data regions. Keep filters and search visible in empty states so users can recover.
- Lists use semantic `<ul>`, `<ol>`, or `<dl>` for key/value pairs. Each item should have one primary action area; avoid nested links and buttons inside another interactive wrapper.

## Dialogs and modals

- Use the native `<dialog>` element with `showModal()` when supported, or a well-tested dialog primitive from the stack. Supply an accessible name via `aria-labelledby` pointing at the title; use `aria-describedby` for the body when helpful.
- Expected states: closed, opening, open, submitting/pending, and error. Optional: destructive confirmation variant with explicit consequence text and a non-destructive default focus.
- On open: move focus to the dialog title, first meaningful control, or least destructive action. Do not focus the close control solely by default. Trap keyboard focus within the modal while open, or make background content inert.
- Close on Escape unless it is a blocking confirmation where cancel is clearly available; confirm button labels describe the action ("Delete 3 files"), not "Yes/No". Return focus to the trigger or logical next element, and restore scroll state. Avoid nested modals; prefer a drawer or inline expansion for secondary flows.
- Prevent background scroll, account for scrollbars to avoid layout shift, and keep the modal within the viewport with internal scrolling for long content. Do not let sticky headers or toasts obscure it.

## Toasts, alerts, and banners

- Use persistent inline messages for errors tied to page content or forms. Use banners for page-level status that remains relevant, and toasts for brief, non-critical confirmations.
- Announce dynamic messages with `role="status"` (polite) for confirmations and `role="alert"` (assertive) only for urgent errors. Ensure the live region exists before inserting text so it is announced reliably (WCAG 4.1.3).
- Toast states: entering, visible, dismissing, dismissed, and optional undo action. Auto-dismiss info messages only after enough time to read (commonly 8-10+ seconds; longer for text-heavy messages), pause on hover and focus, and never auto-dismiss errors or action-required messages.
- Toasts need a visible dismiss button with an accessible name, must not cover focused controls or primary mobile actions, and must be reachable by keyboard. Do not make a toast the only place where critical information appears.
- Banners support info, warning, danger, and success tones with text and icon cues, an optional action, and a dismiss control when appropriate. Keep focus order stable when banners appear.

## Tabs

- Use tabs only for switching views within the same context, not for primary page navigation. Follow the tabs pattern: `role="tablist"`, `role="tab"`, `role="tabpanel"`, with `aria-selected`, `aria-controls`, and `aria-labelledby`.
- Keyboard: Left/Right arrows move between tabs (Home/End jump to first/last), and Tab moves into the active panel. Use roving `tabindex`. Activation can follow focus for simple panels or require Enter/Space when switching triggers expensive work; be consistent.
- States: default, hover, focus-visible, selected, disabled (explain if unclear), and loading/empty/error inside panels. Keep tab labels short and stable; do not let selection shift layout.
- If panels load asynchronously, show a panel-level loading state and preserve the selected tab. Panel content should be reachable without reloading when practical.

## Cards

- A card is a container for related content, not automatically a click target. Give each card at most one primary action; secondary actions are separate, clearly labeled controls.
- Avoid wrapping a whole card in an `<a>` or click handler when it contains other interactive elements. To make a large area clickable, stretch the primary link over the card with CSS while keeping the link text meaningful and other controls positioned above it.
- Interactive cards need hover, focus-visible, active, and selected states if selectable. Do not rely on hover elevation alone to show clickability. Static cards need no hover effect.
- Keep card content scannable: title first, key metadata, short description, then action. Avoid nested cards and fixed heights that clip long content.

## Loading states

- Choose based on certainty and duration. Skeletons fit known layouts with short waits (often under a few seconds) and should mirror final element sizes; spinners fit small unknown waits; determinate progress bars fit measurable work.
- Show a loading state as soon as content would otherwise be misleading, but delay tiny spinners slightly (commonly around 300ms) to avoid flicker on fast responses.
- Skeleton screens are not content: expose loading status in text or via `aria-busy` on the region and announce completion when no result message appears. Do not use endless shimmer as the only signal.
- Prevent layout shift by reserving space. Respect `prefers-reduced-motion` by disabling shimmer and pulse animations.
- Do not replace usable stale content with a full-page spinner during small refreshes; use a local indicator and keep existing content reachable.

## Empty states

- Distinguish first-use empty (nothing created yet), no-results (filters or search), cleared empty (user completed items), permission-limited, and load failure. Each gets appropriate wording and actions.
- Include a plain explanation, one primary next action, and optional secondary help or link. For no-results states, keep search and filter controls visible and offer a clear-filters action.
- Use a concise illustration only if it helps comprehension; mark it decorative (`alt=""` or `aria-hidden="true"`). Do not use cute empty states to hide errors or missing permissions.
- Place the empty state in the same region the data will occupy, with headings that fit the surrounding document structure.

## Error and success states

- Local errors appear next to their cause; page-level errors appear as a summary or banner with recovery steps. Preserve user input and go beyond generic "Something went wrong"; include a retry or contact path when appropriate.
- If multiple errors occur, list them in a summary and link to each field. Use `aria-live` for errors that appear after submission, but avoid interrupting typing.
- Offline or timeout states need a retry option and a way to keep unsaved input. Distinguish authorization failures from validation failures so users know whether to fix input or contact an admin.
- Success states confirm what changed. Use a persistent message for important results (saved settings, submitted application) and transient toasts for minor ones. Never rely on color alone.
