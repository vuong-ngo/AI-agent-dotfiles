# Testing and Characterization for Refactoring

Refactoring needs an oracle. When existing behavior is undocumented, tests that pin current observable behavior let you change structure without guessing. This reference covers characterization tests, seams, golden-master and approval tests, and coverage caveats.

## Why tests come before refactoring

- Existing code, however messy, is a de facto specification. A refactor must preserve that specification unless the user approves a behavior change.
- Characterization tests describe what the code **currently does**, not what it ideally should do. Name or mark them so future maintainers know they document current behavior.
- If characterization reveals something that looks like a bug, record that suspicion. Pin the current behavior for the refactor, and fix the bug separately with its own test and approval.
- Without a test or other oracle (golden output, manual verification plan, type guarantees), large refactors become unverifiable rewrites.

## Choosing a seam

A **seam** is a place where you can observe or substitute behavior without editing the code at that point. Pick the highest-level seam that reliably captures observable behavior, not the most convenient private helper.

- **Object seam:** replace a collaborator through constructor/parameter injection, a factory, or a module-level dependency. Good for isolating external services and clocks.
- **Module/package seam:** call the public function or class of a module and replace its dependencies at the package boundary. Good default for library code.
- **Process, HTTP, or CLI seam:** invoke the real handler, CLI, or service endpoint. Highest fidelity for request/response, parsing, exit codes, and error formatting; slower than unit tests.
- **Persistence seam:** run against a disposable local database or temporary directory that matches production schema/config closely enough to be representative.
- **Build/link/preprocessor seam:** relevant mainly to legacy compiled systems; use only when other seams are unavailable.

For each seam, write down:

- Inputs you control (request, arguments, files, environment, clock, random seed).
- Observable outputs to assert (return value, response body/status, exit code, emitted files, messages).
- Side effects to assert or deliberately stub (writes, emails, external calls, logs).
- Nondeterminism to normalize or inject.

## Characterization test procedure

1. Choose a seam and a realistic call path. Do not test private helpers unless no higher seam exists.
2. Prepare representative inputs plus edge cases: empty and missing values, boundaries, duplicates, unexpected whitespace, locale/timezone variations, error paths, and malformed input where accepted.
3. Run the code at its current commit and capture actual results. Generate expected values from observation rather than from assumptions.
4. Assert the smallest set of observable facts that matter: exact outputs/formats where callers depend on them, error types and messages where observable, and key side effects.
5. Mark the test clearly, for example `characterizes_legacy_invoice_formatting` or a comment stating it pins current behavior.
6. Confirm the test passes on the unchanged code. Then refactor; the same test must continue to pass without edits (unless only its import path moved).
7. Keep the characterization tests until equivalent, intentional specification tests replace them.

Illustrative shape:

```text
test_characterizes_current_discount_rounding():
    # Current behavior: rounds each line, then sums, not the total.
    result = quote(Line(price="10.005", qty=1), Line(price="10.005", qty=1))
    assert result.total == "20.00"
```

If you are unsure whether an observed value is intentional, pin it and note the uncertainty rather than silently encoding a different expectation.

## Golden master tests

Use a golden master when output is large, structural, or hard to write assertions for by hand (generated reports, parsers, renderers, formatted exports).

- Collect a corpus of representative inputs, including errors and edge cases. Keep the corpus small enough to review but diverse enough to cover the contract.
- Capture the current output as the approved baseline. Normalize only genuinely volatile parts: timestamps, request IDs, temp paths, memory addresses, and unordered collections where order is not part of the contract.
- Compare new output to the baseline with a readable diff so reviewers can inspect changes.
- Store fixtures with the tests and version them with code. Keep the normalization deterministic.
- Regenerate a golden file only deliberately, and always inspect its diff before accepting it.
- Be careful with nondeterminism (concurrency, timing, random values, floating-point platform differences, locale). Normalize or control it; if it cannot be controlled, assert invariants instead of exact bytes.

## Approval tests

Approval testing compares produced output against a previously approved human-readable file.

- The test writes a "received" output and compares it with the "approved" file; a mismatch fails and opens or points to a diff.
- A human reviews the diff and approves intentionally. Never configure the test run to auto-approve or auto-update expected files.
- Works well for text, tables, emails, HTML, logs, and structured documents. Use a stable serializer and line endings.
- Keep approval files in version control and review changes like code. Large unexplained approvals hide behavior changes.

## Controlling nondeterminism

- Inject clocks, ID generators, and random seeds; fix timezone and locale for tests.
- Stub outbound network calls and replace external services with local fakes; record/replay fixtures when needed.
- Sort unordered sets before comparison only if order is not observable to consumers. If order is observable, assert exact order.
- Replace sleeps with explicit synchronization hooks or polling helpers with bounded timeouts.
- For inherently noisy behavior (timings, concurrent ordering), characterize invariants, allowed sets, bounds, or invariants plus a tolerance rather than exact values.

## Coverage caveats

- Line or branch coverage says code ran; it does not say anything was asserted. High coverage with weak assertions can miss changes.
- Coverage of the lines you refactor is a useful smoke check, not proof of behavior preservation.
- Untested error paths, permission checks, retries, timeouts, and edge cases are common regression sites; add characterization there when the refactor touches them.
- Do not chase a coverage percentage. Cover the observable contract and the risky paths.
- Mutation testing can indicate assertion strength, but requires tooling and time; treat it as optional evidence, not a gate. Verify tool availability before suggesting it.
- Legacy code with no seams or hard-to-instantiate dependencies may need a small, behavior-preserving seam first (wrap the dependency, inject a clock) before meaningful tests are possible. Keep that seam itself minimal and tested.

## Tests that assert internals

- Refactoring often removes private methods or changes data structures that tests reach into. Before refactoring, consider rewriting such tests against a stable boundary while preserving their assertions' intent.
- Do not delete tests or weaken assertions to get green. If a test is truly obsolete (it duplicates another at a more stable boundary), explain why in review.
- Snapshot or approval updates require the same diff review as production code.
- When tests must change in the same step as code, stop and verify that the same observable behavior is still asserted. Ideally split "pin behavior at stable boundary" and "refactor" into separate steps/commits.

## Characterization checklist

- [ ] Behavior contract is written or confirmed.
- [ ] Existing tests run and are green before editing.
- [ ] A seam is identified at the highest practical level.
- [ ] Characterization tests cover normal, edge, and error paths touched by the refactor.
- [ ] Nondeterminism is controlled or normalized.
- [ ] Golden-master/approval baselines are captured before code changes and stored in version control.
- [ ] Tests will pass on old and new implementation without assertion changes.
- [ ] Coverage gaps and untested risky branches are acknowledged in the final report.
