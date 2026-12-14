---
name: test-workflow
description: Select and run tests, lint, and type checks, or write regression tests and use test-driven development for specified behavior.
---

Read project guidance, CI configuration, scripts, and lockfiles to identify the right commands and package manager. Inspect scripts before running them. Avoid deployments, live data resets, and unintended snapshot updates.

- For verification only, start with the smallest relevant check and expand based on impact. Leave application code unchanged.
- When adding tests, cover observable behavior, the main path, and a meaningful edge or failure case. Use local fixtures and control time or randomness where needed.
- For test-driven development, verify the new test fails for the expected reason before implementing the change. Run it again after the fix and after refactoring.
- If no suite exists, use available tools for a minimal check. Avoid adding a framework just to run a check.

Report actual commands, pass, fail, and skip counts when available, and any gaps. Distinguish environment failures from product failures.
