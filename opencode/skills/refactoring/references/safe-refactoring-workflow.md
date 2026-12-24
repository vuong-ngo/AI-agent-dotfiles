# Safe Refactoring Workflow

Use this loop to keep refactoring behavior-preserving, reviewable, and reversible. It expands the short workflow in [SKILL.md](../SKILL.md).

## Preconditions

- The behavior contract is written down or confirmed: what must not change and what is explicitly out of scope.
- A test or verification method exists for the code you will touch. If the area is untested, add characterization tests before changing production code.
- You know how to undo the last step: an authorized small commit, a patch, or a saved snapshot of your own edits.
- You have checked for pre-existing user changes with version-control status and diff. Never overwrite or discard work you did not create.
- The target is small enough to describe in one sentence and verify with concrete tests.

## The step loop

1. **Orient.** Read the target code and its tests/callers. Identify the smallest technique that moves toward the goal.
2. **Prepare.** Confirm tests are green immediately before editing. If the working tree already has unrelated changes, avoid mixing your edits with them.
3. **Apply one step.** Use one named technique or one mechanical change. Keep it small enough to review as a single diff. Do not add features, fix bugs, reformat files, or upgrade dependencies in the same step.
4. **Compile and check.** Resolve local type, import, and syntax errors immediately. Fix them as part of the same mechanical step, not by broadening scope.
5. **Run focused tests.** Run the smallest relevant tests around the changed code. Treat failures as blockers: diagnose the cause. If the step caused them, revert the step and split it smaller.
6. **Inspect the diff.** Check for unintended edits, renamed files, generated noise, behavior drift, and leftover debug code.
7. **Checkpoint.** When commits are authorized, commit the green step as a refactoring-only commit; otherwise mentally and textually mark the step boundary so the final report can separate it from other work.
8. **Repeat or stop.** Re-evaluate the next small step. Stop when the goal is reached, the diff is becoming hard to review, or the risk has risen.

## Git discipline

- Check state before editing: `git status` and `git diff` show user work and unrelated changes. Do not stash, revert, reset, or overwrite those changes.
- Prefer a dedicated branch or worktree for a larger refactor when the repository is shared. Create it with `git switch -c <branch>` (or `git switch --create <branch>`) only when branch creation is acceptable; do not disturb the user's current branch unexpectedly.
- Commit only when the user asked for commits or the project workflow expects it. Each refactor commit should contain one intention and leave the code green.
- Keep refactors separate from behavior changes in history when commits are used:
  - `refactor(pricing): extract tax calculation` for structural-only changes.
  - `fix(auth): handle expired token` or `feat(checkout): add coupon limits` for behavior changes, committed separately.
- If a refactor reveals a needed bug fix or feature, restore or record the refactor state, then make the behavior change in its own diff/commit, and continue the refactor afterward.
- Do not bundle broad formatting, import reordering, generated-file updates, or dependency upgrades with a refactor unless they are required by the technique; if required, isolate them in their own reviewed step.
- Avoid rewriting shared history (`git rebase`, force-push, amend of shared commits) to clean up refactoring commits unless the user explicitly asks.
- In repositories without version control, keep your edits narrow and keep a copy of originals or a diff if available. Do not store copies containing secrets or sensitive data in shared temporary locations.

## Rollback

- **Last step failed:** revert only that step's edits. With authorized commits, `git revert <commit>` preserves history. For uncommitted work, undo your specific edits by hand or restore the last saved copy of the files you changed; do not discard unrelated changes.
- **Destructive commands:** `git reset --hard`, `git checkout -- .`, and `git clean -fd` can delete user work. Use them only with explicit confirmation that the working tree changes to be discarded are yours and expendable.
- **Partial progress:** if a larger technique (for example, extracting a class across callers) cannot finish in one green step, keep the old interface delegating to the new structure so the change stays shippable, or revert and split the technique.
- **Uncommitted work plus a bad step:** if you cannot separate your step from user edits cleanly, stop instead of using bulk revert commands. Ask or report the conflict.
- **Rollback plan in the report:** state how the change can be reverted (small commit(s), patch, or files) so reviewers know the recovery path.

## Stopping rules

Stop and reassess instead of pushing through when:

- Tests fail and the fix is not obviously part of the current mechanical step.
- The change requires touching public APIs, serialized formats, database schema, configuration keys, or external repositories that were not in scope.
- Behavior is undocumented or nondeterministic and characterization does not cover the path you are changing.
- Scope keeps expanding ("while I'm here...") or the diff grows beyond what can be reviewed in one sitting.
- You cannot explain why the behavior is preserved.
- Tests must change to match the new code, rather than to assert the same observable behavior at a stable interface.
- Performance or concurrency semantics might change and you have not measured them.

When stopping, report what changed so far, what is green, what is uncertain, and the options forward.

## Handling test changes

- Keep tests passing without edits when they assert observable behavior through stable interfaces.
- If a test reaches into private structure that the refactor removes, rewrite it to assert the same observable behavior through a public or stable boundary, or pin behavior with a characterization test first.
- Do not delete assertions, loosen tolerances, skip tests, or auto-approve snapshots to make a refactor pass. Any test change needs a behavior-preservation rationale in review.
- If an existing test encodes a bug that the refactor would "fix," preserve the current behavior in the refactor and raise the bug separately.

## Finishing checklist

- The stated goal is achieved and the behavior contract is intact.
- No behavior changes slipped in; unrelated edits were reverted or recorded as follow-ups.
- Focused tests passed after every step; the broader relevant suite, lint/type checks, and build passed at the end.
- Characterization, golden-master, or approval outputs match and their diffs were inspected.
- Diff is minimal, readable, and free of debug code, stray files, and secrets.
- Commit boundaries are logical if commits were made; otherwise the report describes the distinct steps.
- The final report lists files changed, techniques used, exact verification commands and outcomes, and residual risks.

## Example small cadence

1. Run focused tests plus a characterization test for the target response; all green.
2. Extract a helper function inside one module; run focused tests; inspect diff; checkpoint.
3. Rename the helper to express intent; run tests; inspect diff; checkpoint.
4. Move the helper into the owning class and update callers; run focused tests and full suite; inspect diff.
5. Run the broader checks and review against [review-checklist.md](review-checklist.md).
