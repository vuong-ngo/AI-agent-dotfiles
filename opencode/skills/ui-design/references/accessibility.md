# Accessibility (WCAG 2.2 AA)

Treat accessibility as part of the definition of done. This reference summarizes practical AA requirements for web interfaces; it is not a replacement for the official success criteria or legal requirements. State which checks were run and which were not.

## Semantics and structure

- Prefer native HTML elements: `<button>`, `<a href>`, `<input>`, `<select>`, `<textarea>`, `<table>`, `<dialog>`, `<details>`, and headings. Native elements provide role, states, and keyboard behavior.
- Set `<html lang="...">`, a unique descriptive `<title>`, and one `<main>` landmark. Use `<header>`, `<nav>`, `<main>`, `<footer>`, and `<aside>` for regions; give multiple `<nav>` landmarks distinct names.
- Keep headings sequential and meaningful: one `<h1>` per page, then `<h2>`, `<h3>`, and so on. Do not pick heading levels for visual size; style them with CSS (WCAG 1.3.1, 2.4.6).
- Preserve a logical reading and DOM order. CSS visual reordering (`order`, absolute placement) must not contradict the reading order (1.3.2, 2.4.3).
- Give tables a `<caption>` and `<th scope>`. Give iframes a `title`. Use lists for lists.
- Add a skip link as the first focusable item that jumps to main content. Keep it visible on focus.

## Keyboard and focus

- Every interactive function must be operable with a keyboard alone (2.1.1). Test with Tab, Shift+Tab, Enter, Space, arrow keys, Home/End, and Escape as appropriate.
- No keyboard trap (2.1.2): users can always leave a component with standard keys. A modal may contain focus while open if Escape closes it or focus is deliberately returned.
- DOM order determines tab order; avoid `tabindex` greater than 0. Use `tabindex="-1"` only for programmatic focus targets. Composite widgets use roving `tabindex`.
- Focus order follows meaning and operation (2.4.3). After dialogs, menus, deletions, or client-side route changes, move focus to a logical heading or trigger, not the top of the DOM unless appropriate.
- Visible focus (2.4.7 AA): every keyboard-focusable element shows a clear focus indicator. Style `:focus-visible` with an outline or equivalent ring that has at least 3:1 contrast against adjacent colors; do not remove outlines without a replacement.
- Focus not obscured (2.4.11 AA, new in WCAG 2.2): when a component receives keyboard focus, it must not be entirely hidden by author-created content such as sticky headers, footers, banners, chat widgets, or overlays. Add scroll padding and avoid covering focused elements.
- Hover or focus content such as tooltips must be dismissible, hoverable, and persistent until dismissed or no longer relevant (1.4.13 AA). Do not put essential information only in a tooltip.
- Avoid keyboard shortcuts that conflict with assistive technology, or single-character shortcuts that cannot be remapped, turned off, or limited to focused components (2.1.4 A).

## Color and contrast

- Text contrast (1.4.3 AA): at least 4.5:1 for normal text and 3:1 for large text (at least 24px regular or 18.66px bold). This includes error text, readable placeholder text, and text on images.
- Non-text contrast (1.4.11 AA): UI component boundaries and states needed to identify a control, focus indicators, and meaningful graphics need at least 3:1 against adjacent colors. Disabled controls are exempt but should remain understandable.
- Do not use color alone to convey meaning (1.4.1 A). Add text, icons, patterns, underline, shape, or other cues for links, errors, status, charts, and selected states.
- Ensure hover, focus, and selected states remain distinguishable for users with low vision or color-vision differences. Check both light and dark themes if supported.
- Avoid text in images (1.4.5 AA); render real text where possible. If an image of text is essential, provide the same text in its accessible name or adjacent alternative.

## Forms, labels, and errors

- Every form control needs an accessible name. Use a visible `<label for>` where possible; `aria-label` is a fallback for icon-only controls and must match or include the visible label (2.5.3 A, Label in Name).
- Do not use placeholder as the only label. Keep instructions and required indicators visible before the field and programmatically associated with `aria-describedby`.
- Identify errors in text (3.3.1 A): mark the field with `aria-invalid="true"`, describe the error in adjacent text linked by `aria-describedby`, and summarize errors at the top for longer forms. Focus the summary or first invalid field after submission.
- Provide labels or instructions for input expectations (3.3.2 A), and suggest corrections when known (3.3.3 AA). Do not rely on memory, puzzles, or cognitive tests for authentication (3.3.8 AA, new in 2.2); allow paste and password managers, and avoid forcing recall or transcription.
- Use `autocomplete` tokens for personal data fields (1.3.5 AA): `name`, `email`, `tel`, `postal-code`, `street-address`, `current-password`, `new-password`, and similar.
- Preserve user input after errors (3.3.7 A, new in 2.2: redundant entry). Do not clear fields unnecessarily across steps. Avoid unexpected context changes on input (3.2.2 A), and provide review or confirmation for important submissions (3.3.4 AA).
- Provide enough time (2.2.1 A) and let users extend or turn off time limits. Avoid session timeouts that discard work silently.
- Status messages (4.1.3 AA): confirmations, errors, and progress that update without a focus change must be announced through `role="status"` / `aria-live="polite"` or `role="alert"` for urgent errors, with the live region present before text is inserted.

## Target size and pointer input

- Target size (2.5.8 AA, new in 2.2): pointer targets must be at least 24x24 CSS px, except when spacing makes the effective area meet the size, an equivalent control exists on the same page, the target is an inline link in a sentence, the size is determined by the user agent and not modified, or a particular size is essential.
- Prefer 44x44 CSS px or larger for standalone touch controls, especially primary actions and icon buttons. Measure the actual clickable or hit area, including pseudo-elements, not just the visible icon.
- Keep controls distinguishable from each other: do not place 16px icon buttons edge to edge. Ensure single-pointer alternatives exist for dragging movements (2.5.7 AA, new in 2.2), and avoid path-based gestures unless an alternative exists (2.5.1 A).
- Do not lock orientation; content works in both portrait and landscape unless a specific orientation is essential (1.3.4 AA).

## Reflow, zoom, and text spacing

- Reflow (1.4.10 AA): content must work at 320 CSS px width without two-dimensional scrolling, which is equivalent to 400% zoom at a 1280px-wide window. Content scrolls in one direction; data tables, maps, code, and video may scroll in two dimensions where their layout is essential.
- Resize text (1.4.4 AA): text can be resized up to 200% without loss of content or functionality and without assistive technology. Test browser zoom at 200%, not only the OS font setting.
- Text spacing (1.4.12 AA): do not block or clip content when users increase line height, paragraph spacing, letter spacing, or word spacing (for example line height 1.5, paragraph spacing 2em, letter spacing 0.12em, word spacing 0.16em).
- Do not disable zoom in the viewport meta tag. Avoid fixed-height text containers and clipped overflow. Use `rem`/`em` units so text scales.
- Test at roughly 320px width and at 200% zoom; also test landscape mobile and 400% zoom for reflow.

## Motion, media, and animation

- Honor `prefers-reduced-motion: reduce` for non-essential animation, parallax, auto-scrolling, and decorative movement. Provide an in-app way to reduce motion when animation is prominent.
- Moving, blinking, or scrolling content that starts automatically and lasts more than 5 seconds must have a pause, stop, or hide control (2.2.2 A), and auto-updating content must be pausable, stoppable, or frequency-controlled. This applies to carousels, tickers, and looping animations.
- Avoid content that flashes more than three times per second (2.3.1 A), and avoid abrupt full-screen transitions that can disorient.
- Media: prerecorded video with audio needs captions (1.2.2 A). Prerecorded audio-only needs a transcript (1.2.1 A). Prerecorded video with visual information needed to understand it needs audio description or a media alternative (1.2.3 A and 1.2.5 AA). Live audio needs live captions where required (1.2.4 AA).
- Images need meaningful `alt` text, or `alt=""` when decorative. Complex charts or infographics need a text summary or data table. Icons that carry meaning need an accessible name; decorative icons use `aria-hidden="true"`.

## ARIA and accessible names

- Prefer semantic HTML over ARIA ("no ARIA is better than bad ARIA"). Use ARIA only when native markup cannot express the component or state.
- ARIA changes accessibility semantics, not appearance or behavior. A `role="button"` needs keyboard handlers for Enter and Space, focusability, and state attributes; a native `<button>` provides these for free.
- Every interactive element needs an accessible name and role. Buttons, links, fields, and regions should make sense in a screen reader's element list. Avoid vague names like "Click here" or repeated "Edit" without context (2.4.4 A, 2.4.6 AA).
- Use `aria-expanded`, `aria-controls`, `aria-selected`, `aria-current`, `aria-pressed`, `aria-haspopup`, and `aria-modal` only where the matching interaction behavior exists. Keep state in sync with the visual state.
- Hide decorative or duplicated content with `aria-hidden="true"` or `inert` only when it is truly not needed. Never hide focusable controls from assistive technology while leaving them focusable.
- Manage dynamic content: after client-side navigation, move focus and update the document title; after deleting a row, focus the next logical item or heading. Do not let focus fall back to `<body>` unexpectedly.

## Compact manual test procedure

Run these checks in a browser or renderer when available; otherwise perform static code review and label it as such.

1. **Keyboard pass.** Starting at the top, press Tab through the page. Confirm logical order, visible focus at every stop, no traps, the skip link works, menus and custom widgets respond to Enter, Space, arrows, and Escape, and dialogs return focus.
2. **Zoom and width pass.** Set a 320px viewport width (or 400% zoom on a 1280px window) and test 200% text zoom. Check for clipped text, lost functionality, and two-dimensional page scrolling outside essential data regions.
3. **Focus visibility pass.** Check focus rings on buttons, links, inputs, checkboxes, custom controls, and light/dark surfaces. Confirm sticky headers, footers, and banners do not fully hide the focused element.
4. **Contrast pass.** Inspect text, placeholders, borders, icons, focus rings, disabled controls, and status colors in all supported themes. Confirm 4.5:1 text contrast, 3:1 large-text and UI contrast, and non-color cues.
5. **Forms pass.** Submit empty, invalid, and valid data. Confirm labels, error text, error summary, focus placement, preserved input, pending state, and success announcement.
6. **Dynamic states pass.** Trigger loading, empty, error, success, toast, and dialog states. Check live-region announcements, no duplicate focus stops, and no loss of focus or data.
7. **Motion and media pass.** Emulate `prefers-reduced-motion`, pause or hide auto-moving content, and verify captions, transcripts, and alt text for available media.
8. **Names pass.** Inspect the accessibility tree or use a screen reader (for example NVDA on Windows or VoiceOver on macOS/iOS) to confirm roles, names, states, headings, landmarks, and table headers.
9. **Record results.** Note each pass or fail, the browser or tool used, widths and zoom levels, and any unverified criterion.
