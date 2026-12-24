# Wireframing

Wireframes validate flow, structure, and content priority before visual polish. Keep them low fidelity, fast to change, and tied to real user tasks.

## When to wireframe

- Before implementing a new flow, page, or significant layout change.
- When a request is ambiguous about steps, states, or screen order.
- When reviewing an existing flow and deciding what to restructure. Draw the current flow first, then the proposed one.

Do not invest in high-fidelity mockups or pixel-perfect layouts until the flow and content model are validated.

## Step 1: Define the user flow

Write the flow in plain steps before drawing screens. Identify:

- Actor and starting context: who is here, what do they know, and how did they arrive?
- Goal and definition of success: what changes when they finish?
- Entry points and exit points.
- Each step, decision, and branch, including empty, loading, error, permission, and cancel paths.
- What the system needs from the user and what feedback the user needs back.

```text
[Entry: email invitation link]
        |
        v
[Sign in or create account] -- error --> [Inline error + retry]
        |
        v
[Review workspace details] -- "Edit" --> [Edit form]
        |
        v
[Confirm join] -- pending --> [Success: workspace home]
                         \-- failure --> [Error banner + retry]
```

- Keep one primary goal per flow. Secondary tasks (help, settings) should not interrupt the main path.
- Number the steps and states so wireframes can reference them ("Screen 2, error state").
- Identify the fewest screens and steps needed. Remove steps that exist only because of internal org structure.

## Step 2: Start from content

- List the content for each screen before drawing boxes: headings, labels, values, help text, actions, links, and data sources. Write realistic copy lengths (including a long one) instead of lorem ipsum.
- Rank content by user priority: what must be seen immediately, what supports the decision, and what can be secondary or disclosed later.
- List the actions: one primary action, secondary actions, destructive actions, and navigation exits.
- List data and system states: empty, loading, partial, error, no permission, success. These are part of the wireframe, not an afterthought.
- Decide what content is static versus user-generated or localized, because those drive layout resilience.

## Step 3: Draw low-fidelity wireframes

- Use grayscale boxes, lines, and labels. Do not spend time on colors, photography, logos, shadows, or final icons.
- Show layout regions and hierarchy: header and navigation, page title, primary action, main content, supporting content, footer. Use size and placement to show priority.
- Draw the narrow (mobile) layout first when the product is responsive; it forces prioritization. Then draw wider layouts and show how regions reflow.
- Use real labels for buttons, headings, fields, and navigation. Placeholder text like "Title here" hides content problems.
- Mark images and icons as boxes with purpose labels ("product photo", "status icon"), not decorative art.
- Draw key states as separate panels or annotated variants: empty, loading, error, success, and at least one long-content case.
- Keep one wireframe per screen or state, with a short title and flow step number. Reuse common shell elements rather than redrawing navigation every time.

## ASCII wireframe example

```text
Desktop: Project list (step 2 of 4)
+------------------------------------------------------------------+
| Logo    Projects   Team   Billing                 [Avatar]      |
+------------------------------------------------------------------+
| Projects                                     [ + New project ]   |
| Search [__________________]   Status [All v]                    |
|                                                                  |
| +----------------------------+  +----------------------------+   |
| | Project Atlas              |  | Project Borealis           |   |
| | Updated 2 days ago         |  | Updated 5 days ago         |   |
| | [Open]  [More v]           |  | [Open]  [More v]           |   |
| +----------------------------+  +----------------------------+   |
| 12 projects                                   < 1 2 3 >         |
+------------------------------------------------------------------+
Notes: (1) "New project" is the only primary button. (2) Empty
state keeps search/filters and offers "Create your first project".
```

```text
Mobile: Project list (step 2 of 4)
+----------------------------+
| [Menu] Projects     [A]    |
+----------------------------+
| Projects      [+ New]      |
| Search [________________]  |
| Status [All v]             |
| +------------------------+ |
| | Project Atlas          | |
| | Updated 2 days ago     | |
| | [Open]       [More v]  | |
| +------------------------+ |
| ...                        |
+----------------------------+
Notes: Filters stay above the list; pagination becomes numbered
links or a "Load more" control below the list.
```

## Step 4: Annotate behavior

Annotate the wireframe with numbered callouts instead of hiding decisions in prose. Cover:

- Interactions: what each control does, where it leads, and what happens to the current view.
- Validation and errors: when validation runs, where messages appear, and how focus moves.
- States: loading, empty, error, success, disabled, and permission-limited behavior.
- Data: source, sorting and filtering defaults, truncation, and overflow rules.
- Responsive behavior: what stacks, collapses, hides, scrolls, or moves into a drawer at narrow widths.
- Accessibility: heading outline, landmark regions, keyboard order, focus target on entry and after actions, and accessible names for icon-only controls.
- Content rules: maximum lengths, required fields, formatting, and localization.
- Open questions and assumptions that need user or stakeholder confirmation.

Minimal HTML sketch (semantic structure, no visual polish):

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Projects</title>
</head>
<body>
  <a href="#main">Skip to main content</a>
  <header>
    <nav aria-label="Primary">Projects, Team, Billing</nav>
  </header>
  <main id="main">
    <h1>Projects</h1>
    <a href="/projects/new">New project</a>
    <form role="search" aria-label="Filter projects">
      <label for="q">Search</label>
      <input id="q" name="q" type="search">
      <label for="status">Status</label>
      <select id="status" name="status"><option>All</option></select>
    </form>
    <section aria-labelledby="list-heading">
      <h2 id="list-heading">All projects</h2>
      <ul><!-- project items: one primary link and a labeled actions menu --></ul>
    </section>
  </main>
</body>
</html>
```

## Validate before high fidelity

- Walk the flow with a colleague or representative user using the wireframes and annotations. Ask them to narrate what they would do at each step.
- Check task completion, confusing labels, missing states, unnecessary steps, and content gaps. Update the flow and wireframes before styling.
- Test the riskiest assumption first: the screen where users are most likely to hesitate or abandon.
- If you cannot access representative users, run a structured self-review against the task and a quick review with a teammate, and state that validation was limited.
- Move to visual design only when steps, content priority, actions, states, and responsive structure are settled.

## Mapping wireframes to implementation

- Regions map to semantic landmarks (`header`, `nav`, `main`, `footer`); repeated components map to existing project components or new ones only when reuse is clear.
- Priority guides the visual tokens: page title and primary action get the strongest hierarchy; annotations determine spacing, states, and breakpoints.
- Do not trace pixel positions from ASCII or sketches. Implement with the project's layout primitives, spacing scale, and tokens; a wireframe is a decision map, not a pixel spec.
- Convert annotations into acceptance checks: error text and focus behavior, empty-state copy, loading announcements, responsive changes, and keyboard order.
- If implementation reveals a flow problem, update the wireframe and flow first and re-check before patching visuals around it.
