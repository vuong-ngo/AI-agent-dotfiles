---
name: refactoring
description: Improve internal code structure without changing observable behavior. Use when restructuring code, reducing duplication or coupling, paying down technical debt, or preparing existing code for a change while keeping behavior and tests green.
---

# Refactoring

Use this skill when the goal is to improve internal code structure without changing observable behavior. Refactoring changes how code is organized, not what users, callers, or integrations observe.

- If behavior must change, split that work out as a feature or bug fix. Use `systematic-debugging` for failures and `test-workflow` for test selection.
- Use `performance-profiling` when the goal is speed and the change is justified by measurements; keep structural cleanup separate from behavior-affecting performance changes.
- When scope is large or legacy code is untested, plan an incremental path using [legacy-and-strangler.md](references/legacy-and-strangler.md).

## Workflow

### 1. Confirm the behavior contract and scope

- Define what must stay unchanged: return values, errors and error types, exit codes, logs and metrics, wire and file formats, ordering, timing assumptions, side effects, public API, CLI flags, configuration, and stored data.
- Name the entry points, callers, and modules in scope, and list explicit non-goals.
- Preserve known quirks unless the user explicitly approves changing them. A refactor that "fixes" behavior is a behavior change, not a refactor.
- Check who depends on names before renaming: public exports, serialized keys, reflection, string-based lookups, config files, docs, and downstream repositories.
- If the contract is ambiguous or external consumers are unknown, stop and ask before editing.

### 2. Establish a green baseline

- Find the project's real test, lint, type-check, and build commands from docs, CI configuration, scripts, and lockfiles; inspect scripts before running them.
- Run the focused tests around the target first. If the baseline already fails, record the failures and agree what to do before changing code.
- Where behavior is untested, add characterization tests at a seam before refactoring (see [testing-and-characterization.md](references/testing-and-characterization.md)).
- Prefer tests at observable boundaries over tests that mirror private structure. Control time, randomness, locale, network, and filesystem state.
- Capture golden-master or approval output when exact formatting, ordering, or bulk behavior matters.
- Do not change application code and tests in the same step unless the test change only restores coverage of existing behavior.

### 3. Choose a target with a clear payoff

- List candidate smells and locate them in code; treat each smell as a signal to investigate, not a defect to erase (see [code-smells.md](references/code-smells.md)).
- Prioritize code that changes often, blocks the requested work, is hard to test, or has a history of defects.
- Combine signals: a smell in a rarely changed file may cost more to refactor than it saves.
- Write a one-sentence goal, for example: "Move pricing rules out of the HTTP handler without changing request or response behavior."
- If you cannot describe how you will verify the goal, improve the tests or narrow the scope first.

### 4. Apply small, reversible steps

- Pick one named technique from [behavior-preserving-techniques.md](references/behavior-preserving-techniques.md) per step and keep each step compiling and green.
- Prefer mechanical, tool-assisted operations when available (rename symbol, move, extract function), then inspect the generated diff instead of trusting it.
- Keep refactoring separate from feature work, bug fixes, formatting sweeps, and dependency upgrades. Commit them separately when commits are authorized; otherwise keep the changes logically separable and report them separately.
- Follow the step loop and git discipline in [safe-refactoring-workflow.md](references/safe-refactoring-workflow.md).
- Do not expand scope into adjacent "while I'm here" cleanup; record it as a follow-up.
- If a step grows beyond a small reviewable diff, split it or revert and retry.

### 5. Verify after every step

- Run the focused tests after each step, not only at the end. Capture the exact commands and outcomes.
- Run the broader suite plus configured type checks, linters, and builds before handing off.
- Re-run golden-master and approval comparisons and inspect the diff rather than assuming equality.
- Watch for subtle drift: error messages, logging, iteration order, floating-point results, lazy evaluation, caching, and concurrency timing.
- Treat any unexpected test or output change as a behavior change until proven otherwise.

### 6. Review and report

- Review the full diff against [review-checklist.md](references/review-checklist.md): behavior preserved, tests adequate, scope contained, readability improved, risk understood.
- If the refactor exposes a real bug or a needed behavior change, stop, restore a green state, and report the finding for separate work.
- Report changed files, techniques used, commands run with pass/fail results, and any remaining risks or follow-ups.

## Safety and limits

- Never touch production data, live services, credentials, or secrets as part of a refactor.
- Do not discard or overwrite unrelated user changes. Check version-control status and existing diffs before editing, stashing, or reverting.
- Avoid destructive resets or history rewrites; prefer reverting a small commit, restoring a patch, or redoing the last step.
- Do not weaken, skip, or auto-approve tests to make a refactor pass.
- If behavior-preserving confidence is low (undocumented consumers, untestable side effects, vague contract), stop and present options rather than guessing.
- For large legacy modernization, avoid a big-bang rewrite; migrate incrementally behind seams as described in [legacy-and-strangler.md](references/legacy-and-strangler.md).

## References

- [code-smells.md](references/code-smells.md) — smell catalog with signals, likely harm, and cautions.
- [safe-refactoring-workflow.md](references/safe-refactoring-workflow.md) — step loop, git discipline, rollback, and stopping rules.
- [behavior-preserving-techniques.md](references/behavior-preserving-techniques.md) — named techniques with preconditions and before/after examples.
- [testing-and-characterization.md](references/testing-and-characterization.md) — characterization tests, seams, golden master, approval tests, coverage caveats.
- [legacy-and-strangler.md](references/legacy-and-strangler.md) — strangler fig, branch by abstraction, seams, and incremental migration.
- [review-checklist.md](references/review-checklist.md) — final diff review checklist and report contents.
