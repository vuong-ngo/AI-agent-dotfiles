---
name: read-only-review
description: Review code, configuration, or Git changes for defects, regressions, and missing tests without editing files.
---

For a specific file, inspect the file and its direct callers. For current changes, use `git status --short`, `git diff --no-ext-diff --no-textconv`, and `git diff --cached --no-ext-diff --no-textconv`. Check relevant untracked files separately. Skip sensitive files. If Git is unavailable and no scope was supplied, request a path or diff.

Trace inputs, state transitions, error paths, compatibility, and boundary conditions. Check assumptions against callers and existing tests. Do not edit files or execute project code.

Order findings by impact. For each finding, include the file and line when known, trigger, consequences, and a verification step or suggested fix. Skip stylistic preferences. If there are no concrete defects, describe the scope reviewed and any remaining risks.
