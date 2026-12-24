# Problem framing

Spend a few minutes here before writing code. Most wrong solutions come from a misunderstood constraint, an unstated invariant, or a missing edge case rather than from a hard algorithm.

## Restate the problem

Write a short specification in your own words:

- **Input:** what is given, types, sizes, ordering, and range of values. Note whether there are multiple test cases and whether bounds apply per case or to the sum.
- **Output:** exact value, count modulo m, lexicographically smallest object, or any valid object? Format details such as one line per test case matter.
- **Definitions:** clarify "subarray" (contiguous) versus "subsequence" (order preserved, not contiguous), distinct versus indexed duplicates, path versus simple path, and 0-based versus 1-based indexing.
- **Objective:** minimize, maximize, count, decide, or enumerate. "Number of optimal solutions" is different from "size of the optimal solution".

If you cannot restate the task in two or three sentences, re-read it before continuing.

## Input invariants and assumptions

List what is guaranteed and what is not. Treat every unguaranteed property as unknown.

| Question | Why it matters |
| --- | --- |
| What are the bounds on n, m, values, and number of test cases? | Sets the complexity budget and integer width. |
| Is input sorted, distinct, connected, acyclic, or positive? | Enables or forbids two pointers, greedy, DSU, Dijkstra, and similar tools. |
| Can values be zero or negative? | Breaks sliding-window monotonicity, Dijkstra assumptions, and some prefix-sum tricks. |
| Is a solution guaranteed to exist? | Decides whether to output -1, 0, or handle empty results. |
| Are there multiple test cases? Is the sum of n bounded? | Prevents per-case precomputation from exceeding the total budget. |
| Are duplicates distinguishable or counted once? | Changes counting formulas and deduplication logic. |
| Are weights non-negative? Can there be parallel edges or self-loops? | Changes graph algorithm choice and base cases. |
| Is input size or graph depth large? | Requires iterative traversal and bounded stack use. |

State your assumptions explicitly when the statement is silent. Do not silently assume that a graph is connected, that a sequence has no duplicates, or that answers fit in 32 bits.

## Constraints to complexity budget

Use the largest bounds to estimate how many operations are affordable. A rough guide, assuming a typical 1-2 second limit:

| n (per test or total) | Feasible target | Intuition |
| --- | --- | --- |
| <= 10 | O(n!), O(2^n * n) | Every permutation or subset fits. |
| <= 20-25 | O(2^n), O(2^n * n) | Subset DP; 2^25 is already about 3.3e7 states. |
| <= 100-500 | O(n^3), O(n^2) | Interval DP or all-pairs shortest paths. |
| <= 2,000-5,000 | O(n^2), O(n^2 log n) | Dense tables of a few million to 25 million cells. |
| <= 2e5 | O(n log n) | Sorting, heap, Fenwick tree, binary search. |
| <= 1e6-1e7 | O(n) or O(n log n) with small constants | Single or few passes with compact data structures. |
| values up to 1e18 | O(log value) | Binary search on answer, fast exponentiation. |

- n = 2e5 rules out O(n^2): 2e5 squared is 4e10 operations. It strongly suggests O(n log n).
- n = 2,000 allows O(n^2) (4e6) but not O(n^3) (8e9).
- n <= 20 signals exponential DP or meet-in-the-middle; n <= 10 may allow full permutation enumeration.
- When values are large but n is small, a DP indexed by value is impossible; compress coordinates or search over values.
- If the output requires listing all answers, its size may itself be exponential; check whether the problem really asks for a count.

These thresholds are heuristics. Constants depend on language, implementation, and time limit; confirm with a maximum-size timing test.

## Examples and counterexamples

Trace examples by hand before coding.

- Trace every provided sample, including the expected output, and note which branch of the algorithm each step follows.
- Build the smallest nontrivial input yourself: n = 0 or 1, one edge, one item, empty answer.
- Build discriminating cases: all equal values, strictly increasing, strictly decreasing, alternating, duplicates, negative values, disconnected graph, a single long chain, a cycle, and maximum values.
- Try to break your candidate idea on a small case before implementing it. For greedy ideas, look for a case where taking the locally best choice loses globally. For DP, check whether a state misses information needed for future transitions.
- For counting problems, enumerate all outcomes by hand for n = 3 or 4 and compare with your formula.

Record each nontrivial example with its expected answer; turn them into regression tests later.

## Ask one focused question when information is missing

Ask only when the missing detail can change the algorithm or the correctness of the answer. Typical decisive questions:

- "What is the maximum n (and the sum of n across test cases)?"
- "Should the count be exact or modulo a given number, and is that modulus prime?"
- "Can the input contain negative numbers, duplicates, or cycles?"
- "Is a solution guaranteed to exist?"

Ask one question, not a checklist of everything that could be inferred. If the task is a practice or contest problem, prefer stating a reasonable assumption and proceeding; if the assumption is wrong, the complexity or edge-case analysis will reveal it.

## Do not code before understanding

You are ready to implement only when you can answer all of these:

- [ ] Input, output, indexing, and output format are written down.
- [ ] Bounds and hidden invariants are listed, with assumptions explicit.
- [ ] The candidate algorithm is described in pseudocode, not just by name.
- [ ] Time and memory complexity fit the limits with margin.
- [ ] Edge cases and at least one counterexample attempt are considered.
- [ ] Hand-tracing the sample matches the expected output.
- [ ] Order of operations for modulo, division, and overflow is decided.

If any box is unchecked, keep thinking, ask one focused question, or choose a simpler correct algorithm that fits the constraints.
