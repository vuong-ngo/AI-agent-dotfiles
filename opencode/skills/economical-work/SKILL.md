---
name: economical-work
description: Use for complex, multi-step, or ambiguous coding tasks when you must understand the problem precisely, investigate with minimal context, and avoid wasted tokens.
---

# Economical work

Apply this protocol when a task is non-trivial, spans several files, or the
request is ambiguous. For a one-line answer, skip the protocol and answer directly.

## 1. Frame before acting

Before any tool call, write one short line:

- Goal: what outcome the user will accept.
- Scope: files, modules, or behavior in play; what is out of scope.
- Done when: the concrete check that proves success.

If one ambiguity changes the approach or the acceptance check, ask exactly one
focused question and stop. Otherwise state the assumption and proceed. Do not
ask for information that a quick read can establish.

## 2. Recon with the smallest evidence

- Start with `grep`/`glob` to locate the entry point, its callers, the config,
  and the test that covers the behavior.
- Read only the relevant range of a file (offset/limit). Prefer two precise
  reads over one whole-file dump.
- Cite `path:line` for every claim about the codebase. Mark anything you could
  not verify as an assumption.
- Never invent paths, APIs, versions, flags, or command output. If a tool
  fails, report the failure.
- If the task is broad, delegate read-only exploration to a subagent and keep
  the main context for decisions.

## 3. Spend context deliberately

- Batch independent tool calls; do not re-read files that have not changed.
- Keep tool output small: filter with `rg`, use `head`/`tail`, `git diff --stat`,
  and avoid printing entire files or logs.
- Summarize long results in 3-6 bullets instead of pasting them.
- Do not restate the user's prompt, narrate obvious steps, or dump full files.
  Show only the relevant hunk.
- Stop searching once the deciding evidence is found; do not explore the repo
  for completeness.

## 4. Change close to the problem

- Make the smallest correct change that matches surrounding style and patterns.
- Keep unrelated code untouched. Do not refactor, rename, or reformat outside
  the scope.
- Preserve existing behavior and tests unless the task requires changing them.
- For a bug, reproduce first, then trace to the first incorrect value rather
  than the last symptom.

## 5. Verify and report

- Run the project's real checks (test, typecheck, lint) and quote the exact
  commands and results.
- If a check cannot run, say why and what remains unverified.
- Separate verified facts from assumptions and from proposed changes.
- Final reply: what changed, why, which checks ran, what is still uncertain.
  Keep it short.

## 6. Stop rules

- Do not guess when one cheap read resolves the doubt.
- Do not ask more than one question per turn unless the answers are independent.
- Do not claim done without evidence; do not hide a failing check.
- Prefer free/local tools; ask before paid, destructive, or irreversible actions.
