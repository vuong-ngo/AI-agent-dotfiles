---
name: implementation-plan
description: Plan a feature, refactor, or migration when scope, dependencies, and acceptance criteria need clarification.
---

Inspect representative files, configuration, and tests to establish current behavior. For new projects, label assumptions and distinguish proposed files from existing ones.

1. Describe the desired outcome and give an example the user can use to verify it.
2. Identify affected components, dependencies, and data. Explain tradeoffs when approaches differ materially in cost or compatibility.
3. Order the work into independently verifiable steps. Give each step a target file or component and a concrete check.
4. For changes that are hard to reverse, describe backup and recovery before implementation.

For a planning request, return the plan in the conversation. Ask a question only if the answer changes the approach or acceptance criteria.
