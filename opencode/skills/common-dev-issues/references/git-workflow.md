# Git workflow

Use this file for Git state problems, merge/rebase conflicts, lost commits or branches, undoing commits safely, bisecting regressions, stashes, worktrees, and untracked or ignored files. For diagnosing the bug found by bisect, use `systematic-debugging`. For running tests after conflict resolution, use `test-workflow`.

## Safety rules

- Preserve user work above all else. Inspect state before changing anything.
- Never run `git reset --hard`, `git clean -fd`, `git clean -fdx`, or force-push (`git push --force`) unless the user explicitly requests it, understands the impact, and alternatives are insufficient.
- Prefer `git reset --soft`, stash, a new branch, or a worktree over destructive operations.
- Do not rewrite commits that are already pushed or shared without explicit consent. Amending and interactive rebasing on shared branches break collaborators.
- Do not commit secrets, `.env` files, private keys, or generated credentials. Check staged changes before committing.
- Do not delete user files or run `git clean` to "tidy" a repository. Ignored files such as local databases, `.env`, and build outputs may be unrecoverable.

## Inspect before acting

```sh
git status --short --branch
git diff                  # unstaged changes
git diff --cached         # staged changes
git log --oneline --graph --decorate -10
git stash list
git branch -vv
git worktree list
git remote -v
```

- Distinguish unstaged, staged, untracked, and ignored files before any operation; many "lost work" reports come from misreading `git status`.
- Check the current branch and upstream tracking (`git status -sb`, `git branch -vv`). Commits may be on the wrong branch or in detached HEAD state.
- If a merge, rebase, cherry-pick, or bisect is in progress, use `git status` to see its instructions and the operation to continue or abort.
- Use `git log --all --oneline --decorate --graph -- <path>` when searching history across branches.

## Stashes and worktrees

- Stash only when switching context is necessary; clearly name stashes: `git stash push -u -m "wip: reason"`. `-u` includes untracked files; confirm that is intended and no secrets are included.
- List and inspect before applying: `git stash list`, `git stash show -p stash@{0}`.
- Prefer `git stash apply` and drop the stash after verification (`git stash drop stash@{n}`) over `git stash pop`; `pop` can discard the stash after conflict or partial application. Resolve conflicts like any merge conflict.
- For substantial work that must continue on another branch, commit on a temporary branch or create a separate worktree:
  - `git worktree add ../<dir> -b <branch>` creates a new branch in a sibling directory.
  - `git worktree add ../<dir> <existing-branch>` checks out an existing branch.
  - `git worktree list` shows active worktrees.
- Remove a worktree only after its changes are committed or preserved, with `git worktree remove <path>`. Never use `--force` on a user's worktree; it discards uncommitted work.

## Conflict resolution

- Find conflicted files with `git status --short` or `git diff --name-only --diff-filter=U`.
- Conflict markers are `<<<<<<<`, `=======`, and `>>>>>>>`. Open the file in context and understand both sides; do not blindly delete markers or accept one side.
- `ours` and `theirs` semantics:
  - During a **merge**, `ours` is the current branch and `theirs` is the branch being merged in.
  - During a **rebase**, `ours` is the branch you are rebasing onto (upstream), and `theirs` is the commit being replayed. This is the reverse of merge semantics.
- To choose one side, `git checkout --ours -- <file>` or `git checkout --theirs -- <file>` selects the whole file; use only when wholesale selection is correct and verify semantics in rebase.
- Resolve each file by editing to the intended combined result, remove all conflict markers, then run a focused check (build, type check, or tests for the affected area) before staging.
- Continue with `git add <file>` and the operation's continue command:
  - Merge: `git commit` or `git merge --continue`
  - Rebase: `git rebase --continue`
  - Cherry-pick: `git cherry-pick --continue`
- Generated files and lockfiles: resolve by regenerating from the manifest with the project's package manager instead of hand-merging, then stage the regenerated file.
- If the conflict is too complex or wrong, abort instead of forcing a resolution.

## Aborting merge, rebase, or cherry-pick safely

```sh
git merge --abort
git rebase --abort
git cherry-pick --abort
```

- Abort returns to the state before the operation when possible. Inspect `git status` first: uncommitted pre-existing changes can make abort fail or refuse.
- If abort fails, do not retry destructive commands. Use `git status` and `git reflog` to identify the pre-operation commit and create a recovery branch from it.
- After aborting, verify with `git status` and `git log -1` that the expected branch and changes are restored.

## Reflog recovery for lost commits and branches

```sh
git reflog
git show <commit-hash>
git branch recovered <commit-hash>
```

- `git reflog` records where `HEAD` and branches recently pointed. Find the commit before a bad reset, rebase, or branch deletion.
- Recover by creating a new branch from the commit (`git branch recovered <hash>`) rather than resetting current work. Inspect the commit with `git show` and verify it contains the expected changes.
- Deleted branch: its last commit is usually in `git reflog` or still referenced by the upstream remote (`git log --oneline <remote>/<branch>`). Recreate with `git branch <name> <hash>` after confirming.
- Detached HEAD commits: create a branch at the commit before switching away (`git switch -c rescue <hash>`, or `git checkout -b rescue <hash>` on older Git).
- Unreachable objects: `git fsck --unreachable` lists candidates; `git fsck --lost-found` writes dangling commits to `.git/lost-found`. Reflog is preferred because it preserves context.
- Do not run garbage collection (`git gc --prune=now`) while trying to recover commits; it can permanently remove unreachable objects.

## Bisect workflow

- Bisect finds the commit that introduced a regression by binary search; it requires a reproducible pass/fail test.
- Start from a clean working tree. If dirty changes exist, stash with `git stash push -u -m "before bisect"` or use a separate worktree.
- Basic flow:

```sh
git bisect start
git bisect bad                 # current commit is broken
git bisect good <known-good>   # a tag or commit that works
# Git checks out a midpoint; test it, then run:
git bisect good                # if this commit works
git bisect bad                 # if it fails
git bisect reset               # return to the original branch
```

- Automate with `git bisect run <script>` when the script exits `0` for good and non-zero for bad. The script must be self-contained and not modify the checkout.
- Skips: if a midpoint cannot be built or tested, `git bisect skip` tells Git to avoid that commit.
- Always finish with `git bisect reset`, then restore any stashed changes (`git stash list`, `git stash pop` after verification) and verify the tree state.
- Bisect checks out commits across history; be careful with untracked files and build caches from older commits. Clean only generated build outputs if needed, with consent.

## Undoing the last commit safely

- Keep changes staged: `git reset --soft HEAD~1`. The commit is removed from the branch, and its changes remain staged.
- Keep changes unstaged in the working tree: `git reset HEAD~1` (default `--mixed`).
- Undo on shared or pushed history: prefer `git revert <commit>` which creates a new commit and does not rewrite history.
- Amend a message or add a file only when the commit is local and unpushed, or the user explicitly agrees: `git commit --amend`.
- Never use `git reset --hard` to undo a commit; it discards the changes from the working tree.
- If a reset already happened, recover the original commit from `git reflog` by creating a branch at it.

## Force-push and history rewriting

- Avoid force-pushing, especially to shared branches. If the user explicitly requests it, explain that remote collaborators will need to reconcile rewritten history.
- Use `git push --force-with-lease` rather than `--force` so the push fails if the remote moved unexpectedly.
- Before pushing, confirm what will change: `git fetch`, then compare `git log --oneline <remote>/<branch>..<branch>` and the reverse range. Do not fetch if network access is disallowed; say you could not verify remote state.
- Never force-push to a default or shared branch without explicit, informed consent.

## Untracked and ignored files

- Inspect ignored and untracked files with `git status --short --ignored`. Explain why a file is ignored with `git check-ignore -v <path>`.
- Ignored files (`.env`, local databases, build outputs, credentials) are not tracked and may not be recoverable after deletion. Do not delete them as part of Git cleanup.
- To intentionally add an ignored file, use `git add -f <path>` only after confirming it should be tracked and contains no secrets.
- `git clean -n` performs a dry run and is safe to show what would be removed. Actual `git clean -fd` deletes untracked files and directories; never run it without explicit user request and a reviewed dry-run. Do not run `git clean -fdx` to remove ignored files.
- To untrack a file that is already committed while keeping your local copy: `git rm --cached <file>`, add it to `.gitignore`, commit, and verify the local file remains.

## Verification and reporting

- Check `git status` after every state-changing operation and confirm branch, upstream, and working tree match expectations.
- For conflict resolutions, run the affected build or tests before continuing; if tests fail, re-inspect the conflict rather than aborting immediately.
- Report the cause, the exact Git commands run, any branches or stashes created, where recovered commits live, and any remaining risk (for example, unrecovered work or a dirty working tree).
