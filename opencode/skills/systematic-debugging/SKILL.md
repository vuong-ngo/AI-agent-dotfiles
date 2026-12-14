---
name: systematic-debugging
description: Diagnose crashes, incorrect results, build failures, and failing tests. Reproduce the issue and verify the fix.
---

1. Record the smallest failing input, environment, expected behavior, and actual result. Redact credentials and personal data from quoted logs.
2. Reproduce safely. Find the first relevant error and follow the data to the earliest incorrect value. If reproduction fails, separate evidence from hypotheses and identify a test that could disprove the leading hypothesis.
3. If a fix was requested, make the smallest change that addresses the cause. Capture a failing regression test first when practical. Keep valid checks intact.
4. Repeat the original case and a nearby edge case. For timing or state issues, control the initial conditions and repeat the test.

Report the cause, changed files, and before-and-after results. State any blocker and what evidence is missing.
