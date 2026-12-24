# Design principles

Apply these principles before choosing a visual style. A design that looks modern but slows the task, hides state, or excludes users has failed.

## Hierarchy

- Every view and major region should have one clear primary action; secondary actions should be visually quieter. If two actions compete equally, the user cannot tell what happens next.
- Create hierarchy with position, size, weight, contrast, and whitespace before adding color or decoration. Test by squinting or viewing a grayscale screenshot: the intended path should remain obvious.
- Make the most important content visible first at both narrow and wide widths. Do not rely on hover or animation to reveal essential information.
- Use headings for structure, not just size. A page title, section heading, and card title should be distinguishable without guessing.

## Proximity and grouping

- Space belongs to relationships: keep related items close, and separate groups with clearly larger gaps than the gaps inside them.
- Place labels directly next to their controls, keep help text and errors adjacent to the field they describe, and keep an action near the content it affects.
- Avoid absolute positioning that places a visual label near the wrong control at some widths. Use DOM order and consistent layout primitives so grouping survives resizing.
- If a group needs a visible container to be understood, use one; otherwise whitespace is usually enough. Do not put a border around every section.

## Alignment

- Align most edges to a shared grid or spacing scale. Fewer alignment lines are easier to scan.
- Left-align body text and long labels for left-to-right languages; center only short headings, empty states, or symmetric content. Mirror layout concerns for right-to-left locales when supported.
- Prefer optical alignment for icons, badges, and numbers, but correct obvious baseline mismatches. Do not mix centered and left-aligned content arbitrarily within one region.

## Repetition and consistency

- Same meaning, same appearance and behavior. Buttons that look the same must act the same; destructive actions must look distinct everywhere.
- Reuse existing project components and tokens before adding a new variant. If a new pattern is necessary, name it and document where it applies.
- Keep placement predictable: navigation in a consistent region, page actions in the same spot, validation near fields, and empty states in the content area they replace.
- Consistent wording matters as much as visuals: use one term per concept across labels, headings, errors, and help text.

## Contrast

- Contrast drives both accessibility and hierarchy. Meet WCAG ratios and then use stronger contrast for primary information and actions, not random emphasis.
- Avoid pale gray body text, thin light text on images, and low-contrast placeholder-only labels. Contrast on hover, focus, and disabled states still matters.
- Do not rank every item at equal loudness. Reserve the strongest treatment for the primary action and keep supporting details quiet but readable.

## Affordance and signifiers

- Clickable things should look actionable; non-clickable things should not. Buttons perform actions, links navigate, and the visual treatment should match the semantics.
- Use familiar cues such as an underline on inline links, a button shape, or a clear icon with text. Avoid ambiguous cards that are entirely clickable with unknown targets.
- Hover is not a signal on touch devices. Ensure buttons, links, and selected items remain identifiable at rest.
- Disabled controls should look unavailable and explain why when the reason is not obvious. If the control cannot be made understandable, replace it with explanatory text or hide it until available.

## Feedback

- Every action receives visible feedback quickly: pressed state, pending indicator, inline confirmation, toast, or navigation change.
- Make the pending state specific ("Saving...") and prevent duplicate submissions without silently ignoring input. Keep the control's width stable to avoid layout jumps.
- Destructive or irreversible actions need confirmation that names the object and consequence, or an undo path. Avoid confirmation dialogs for reversible, low-risk actions.
- Do not rely on a toast as the only place where an error or important result appears. Persistent results belong in the page; transient notices can be toast-like.

## Progressive disclosure

- Show what users need for the current task first. Put advanced options, secondary settings, and long explanations behind a clearly labeled disclosure, drawer, or details section.
- Do not hide required information, pricing, obligations, or errors behind progressive disclosure. Prefer visible summaries with expandable detail.
- Remember disclosure state when it affects a flow, or reset it only with a clear reason. Keep controls for revealed content reachable by keyboard.

## Cognitive load

- Reduce choices per step and use sensible defaults. Chunk long forms and processes into meaningful groups with clear progress cues.
- Prefer recognition over recall: show context, keep selected filters visible, summarize inputs in review steps, and preserve entered data after errors.
- Use plain language, short sentences, and specific verbs. Explain unfamiliar terms once.
- Remove redundant decoration, repeated instructions, and duplicate actions. Every element should help the current task or build necessary trust.

## Empty, error, and edge states

- Design empty states before adding data: explain why the region is empty, what it will show, and the next useful action. Distinguish first-use empty, no-results, permission-limited, and failed-to-load states.
- Error states should say what happened, what it means, and how to recover, in the user's language. Never ship a blank region, raw stack trace, or dead end.
- Plan for long names, missing values, partial failures, slow networks, offline conditions, and large lists. Content must wrap, truncate with access to full text, or scroll deliberately rather than breaking layout.
- Loading placeholders should match the final layout closely enough to prevent jarring shifts.

## Trust and safety

- Be honest about pricing, limits, duration, data use, and side effects. Use clear opt-ins and neutral wording; avoid confirmshaming, preselected add-ons, fake urgency, and hidden costs.
- Show system status and ownership: who is acting, what will change, when it takes effect, and how to undo or contact support.
- Protect user input: do not discard form data on errors, avoid surprise navigation, and do not expose sensitive values in previews, screenshots, or logs.
- Explain unavailable features instead of removing them silently when users expect them.

## Avoid visual trend cargo-culting

- Glassmorphism, heavy gradients, oversized type, floating cards, decorative blobs, extreme rounding, and constant animation are tools, not defaults. Adopt them only when they serve the brand, content, or task.
- Every trend costs something: contrast, performance, clarity, touch precision, or implementation time. Check those costs before adopting it.
- Prefer conventions users already know for navigation, forms, and controls; reserve novelty for low-risk, brand-expressive moments.
- When copying a pattern from another product or a gallery, adapt it to this content, device mix, accessibility needs, and stack. Do not copy marketing-page patterns into task screens or dashboards.
- Validate with real content and real tasks. A treatment that only works with three-word labels and perfect data is not finished.

## Quick review questions

- Can a first-time user tell what this page is for and what to do next within a few seconds?
- Is there one obvious primary action, and are secondary actions clearly quieter?
- If colors and images were removed, would structure and grouping still read correctly?
- Does every interactive control have a clear label, state, and keyboard path?
- Would the layout survive 320px width, 200% zoom, long text, missing data, and a slow error?
- Does anything exist only because it looks trendy, or because the task and users need it?
