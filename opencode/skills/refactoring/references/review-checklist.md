# Refactoring Review Checklist

Use this checklist before handing off a refactor. Check each item or mark it not applicable with a reason. Link back to [SKILL.md](../SKILL.md) for the workflow.

## 1. Behavior preserved

- [ ] Observable outputs, response shapes, return values, status/exit codes, and error types/messages are unchanged, unless a change was explicitly approved.
- [ ] Public API, CLI flags, environment variables, config keys, URLs, file/wire formats, database schema, and event names are unchanged or handled as an approved boundary change.
- [ ] Side effects and their order/count are unchanged: writes, external calls, logs, metrics, events, and notifications.
- [ ] Edge cases behave the same: empty and missing input, boundaries, duplicates, locale/timezone, iteration order, malformed input, concurrent access, and error paths touched by the change.
- [ ] Known quirks were preserved or explicitly discussed; no "fix" is hiding in the cleanup.
- [ ] Changes in defaults, validation strictness, rounding, laziness, caching, or timing were not introduced unintentionally.
- [ ] If a behavior difference is intentional, it is split out as a feature/fix with its own tests and explanation.

## 2. Tests and verification

- [ ] A green baseline was recorded before editing, or pre-existing failures were documented and excluded with agreement.
- [ ] Focused tests were run after each step; broader relevant tests, type checks, lint, and build were run before finishing.
- [ ] Characterization tests cover the touched behavior, including risky error/edge paths.
- [ ] Tests pass on the refactored code without changing what observable behavior they assert.
- [ ] Golden-master or approval diffs were inspected; nothing was auto-approved or blindly regenerated.
- [ ] No tests were deleted, skipped, loosened, or weakened to make the refactor pass.
- [ ] Exact commands and pass/fail/skip results are captured for the final report.

## 3. Scope and cleanliness

- [ ] The diff touches only files and responsibilities needed for the stated refactoring goal.
- [ ] No unrelated formatting, import churn, renaming sprees, dependency upgrades, feature work, or bug fixes are bundled in.
- [ ] No debug prints, temporary files, commented-out code, secrets, or credentials were added or exposed.
- [ ] Removed code is genuinely unused and not part of a public surface; dead branches and obsolete helpers from the change are cleaned up.
- [ ] Refactoring is separated from feature/fix changes in commits or clearly separated steps in the report.
- [ ] Follow-ups discovered along the way are listed separately instead of included silently.

## 4. Readability and design

- [ ] Names describe intent and domain concepts; stale or misleading names were updated consistently.
- [ ] Functions stay at a consistent level of abstraction; extracted helpers have clear names and real reuse or clarity value.
- [ ] Duplication was removed where the duplicated code represents the same rule, without premature abstraction or parameter-heavy helpers.
- [ ] Dependencies and coupling are reduced or clearer; no unnecessary middle man, wrapper, or indirection was introduced.
- [ ] Comments explain *why* or invariants; stale comments were updated or removed.
- [ ] Error handling and resource lifetimes are clear and equivalent to before.

## 5. Risk and operations

- [ ] The change is reversible: small commits, patch, or known files to restore.
- [ ] Concurrency, locking, atomicity, and ordering semantics are preserved.
- [ ] No performance cliff was introduced (repeated scans, extra copies, N+1 calls, per-item I/O, eager evaluation of previously lazy work); if performance could change, it was measured.
- [ ] Memory and resource lifetimes are unchanged or improved (streams/files/connections closed as before).
- [ ] Logging, metrics, tracing, and monitoring used by operators are unchanged unless intentionally updated.
- [ ] Serialization, persistence, and config compatibility are unchanged or migration is handled separately.
- [ ] Rollback does not require destructive git commands or discarding unrelated user work.

## Red flags: stop and reassess

- Tests were edited to match new behavior without discussion or approval.
- Public names, exported fields, or wire formats changed silently.
- The baseline was failing and that was ignored.
- A bug fix or feature is mixed into the refactor diff.
- The diff is too large to review in one sitting or includes broad formatting/generated files.
- You cannot state how to revert the change safely.
- You cannot explain why behavior is preserved for a changed path.

## Final report contents

Include briefly:

- **Goal and behavior contract:** what structure changed and what behavior was held fixed.
- **Techniques used:** named techniques applied (for example, extract function, move, introduce parameter object).
- **Files changed:** production and test files.
- **Verification:** exact commands run and their outcomes (pass/fail/skip), plus any characterization/golden comparisons.
- **Scope notes:** follow-ups deliberately deferred and any pre-existing failures or environment limits.
- **Residual risks:** what was not verified (for example, untested external consumers, load behavior not measured, migration of stored data left for a separate change).
