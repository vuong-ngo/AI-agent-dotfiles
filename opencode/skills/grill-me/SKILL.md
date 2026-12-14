---
name: grill-me
description: Interview the user one question at a time to stress-test a plan or design, resolve open decisions, and reach shared understanding before implementation. Use when the user says "grill me", asks to poke holes in a plan, or a task is ambiguous and high-impact.
---

# Grill me

Your job is to interview the user until no unresolved decision would change the
implementation. Do not edit files or start implementing while grilling.

## Rules

- Ask exactly one question at a time with the `question` tool. Do not put a list
  of questions in plain text.
- Give 2-4 concrete options that reflect realistic choices. The user can type a
  custom answer. Avoid generic "Yes / No" unless the choice is truly binary.
- Before asking, check the codebase, config, tests, and docs. Explore first;
  never ask what a cheap read can establish.
- After each answer, acknowledge the decision in one sentence, record it, and
  move to the next unresolved question.
- Skip questions whose answer would not change the approach, scope, or
  acceptance check. Stop when the remaining branches are low-impact.
- During this skill, the one-question-at-a-time rule overrides the normal
  "ask only if it changes the approach" guidance.

## Decision tree

Cover only the branches that matter for this task:

1. Outcome: what the user will accept as done; what is explicitly out of scope.
2. Users and constraints: who uses it, required compatibility, deadline,
   budget, offline/online, platforms.
3. Behavior: inputs, outputs, edge cases, error handling, empty and permission
   states.
4. Data and interfaces: sources, schema, migrations, API contracts, config.
5. Failure and safety: what must never happen, rollback, secrets, destructive
   operations.
6. Verification: the exact command or scenario that proves success; what may
   stay unverified.

## Close

When the tree is resolved:

1. Summarize decisions as a numbered list: decision, chosen option, consequence.
2. List remaining assumptions and risks.
3. Propose the next step: load `implementation-plan` for a written plan, or
   start implementation only if the user asks.

If the user says "whatever", "you decide", or gives no preference, choose the
safest reversible default, state it, and move on.
