# Testing edge cases

Verify solutions in layers: samples, targeted edge cases, brute-force stress tests on small random cases, then performance at maximum constraints. A solution that passes samples is not verified.

## Edge-case catalog

| Case | Why it breaks solutions |
| --- | --- |
| Empty or minimal input | n = 0, empty string, empty graph, no items; loops, prefix arrays, and base cases may assume at least one element. |
| Single element | n = 1 often triggers boundary code and skips loops that run while `l < r`. |
| All equal values | Duplicates in counting, deduplication, monotonic comparisons, and tie-breaking. |
| Sorted / reverse sorted / nearly sorted | Assumptions about ordering, pivot choice, and greedy tie-breaks. |
| Alternating / sawtooth values | Exposes sliding-window and monotonic-stack mistakes that simple inputs hide. |
| Negatives and zeros | Break sum-based sliding windows, DP minima initialized to 0, division by zero, and non-negative assumptions for Dijkstra. |
| Boundary values | Minimum and maximum allowed numbers, k = 0, k = n, k > n, n at maximum, value = 0, value = 1, value = 10^9 or 10^18. |
| Off-by-one ranges | Full range [0, n-1], empty range, prefix indices, 0-based vs 1-based input. |
| Multiple test cases | T = 1, T at maximum, sum of n at maximum, blank lines, trailing newline, reusing global state between cases. |
| Disconnected graph | Some vertices unreachable from the source; components must be processed from every unvisited vertex. |
| Cycles and self-loops | DFS needs cycle detection (colors or parent tracking); topological sort is impossible with a cycle; Dijkstra needs non-negative weights; DSU handles undirected cycles. |
| Parallel edges | Adjacency lists keep all edges; deduplicating by keeping only the lightest edge may change the answer for non-shortest-path problems. |
| Deep chains / large grids | Recursive DFS or flood fill on 2e5 nodes can hit the recursion limit or stack overflow. |
| Overflow | Sum of 2e5 values up to 1e9 is 2e14, beyond 32-bit; products, counts, and factorial intermediates overflow earlier. |
| Floating point | Exact equality comparisons, accumulated rounding, and binary search over reals; prefer integers or tolerance comparisons. |
| Tie-breaking | Multiple optimal answers; check whether the problem wants any, the earliest, the lexicographically smallest, or the k-th one. |
| Modulus cases | Negative subtraction, answer 0, n >= modulus, division by a non-invertible value. |

## Asking the right edge questions

- Is the input guaranteed to be non-empty? If not, handle n = 0 explicitly.
- Can the same value appear more than once, and are duplicates distinguished by index?
- Are values signed? Can weights be zero or negative?
- Is the graph connected, directed, acyclic, or simple?
- Must the result be exact, modulo m, or within an epsilon?
- If several valid answers exist, does the checker accept any, or is a tie-break specified?
- Is the total size over all test cases bounded, or only each case?
- How deep can recursion go, and can the call stack handle it?

## Brute-force stress testing

Write the simplest correct brute force (even O(n!) or O(2^n)) and a clean optimized solution. Generate many small random inputs, compare both answers, and print the first mismatch with its input.

```python
import random

def brute(data):
    ...  # direct definition, clearly correct for small inputs

def fast(data):
    ...  # optimized solution

rng = random.Random(12345)          # fixed seed: reproducible
for t in range(2000):
    n = rng.randint(0, 8)
    data = [rng.randint(-5, 5) for _ in range(n)]
    got, expected = fast(data), brute(data)
    if got != expected:
        print("MISMATCH", data, "got", got, "expected", expected)
        break
else:
    print("all ok")
```

- Make the generator respect the same constraints as the real problem, but stay small enough for brute force.
- Mix input shapes: uniform random, sorted, reverse sorted, all equal, few distinct values, extremes, and graph families (trees, cycles, disconnected, dense) as relevant.
- Keep the seed fixed so failures reproduce; when changing the generator, rerun with multiple seeds or a wider loop to catch rarer bugs.
- For optimization problems, compare the optimal value (and feasibility of the reconstructed solution); for counting, compare modulo the same modulus or exact small counts.
- On mismatch, minimize the input by hand or by repeatedly removing elements, then trace the failure; keep the minimized case as a regression test.
- For randomized algorithms, either use a deterministic variant or rerun with the same seed inside the solution.

## Performance and memory testing

- Generate a maximum-size worst-case input (deep chain, dense graph, all duplicates, sorted/reverse, or adversarial keys) rather than relying on random average inputs.
- Measure end-to-end time including input parsing, using the language timer or shell timing, and repeat a few times to reduce noise. Compare against the actual limit with margin; a solution near 100% of the limit on a fast machine may fail on a slower judge.
- Measure memory for large arrays and tables, not just runtime. In Python, watch millions of list elements and integer objects; in C++/Java, watch recursive frames and large object overhead.
- If performance is too slow, identify the hot loop first and reduce allocations or use built-ins before changing the algorithm; if asymptotically wrong, change the algorithm.
- Test with the maximum number of test cases and with a single large case, since each can stress different overheads.

## Determinism and reproducibility

- Seed all random generators in tests and any randomness inside solutions; avoid time-based seeds.
- Do not depend on hash-map iteration order for output or tie-breaking; sort keys explicitly when order matters.
- Initialize all arrays and state for each test case; do not leak state between cases.
- Keep input parsing and output formatting exact: line breaks, spaces, number of lines, and required casing for tokens such as YES/NO.

## Regression checklist

- [ ] All provided samples pass with exact output format.
- [ ] Minimal inputs (n = 0, n = 1, empty) and maximum inputs tested.
- [ ] Duplicates, negatives, zeros, sorted and reverse-sorted inputs tested.
- [ ] Graph cases (disconnected, cycle, self-loop, parallel edges, unreachable) tested when relevant.
- [ ] Integer width, overflow, modulo, and division cases checked.
- [ ] Tie-breaking and any-valid-answer rules verified.
- [ ] Brute-force stress test passed for hundreds to thousands of small cases with a fixed seed.
- [ ] Maximum-size performance and memory within limits with margin.
- [ ] Recursion depth bounded or converted to iteration.
- [ ] Solution explanation includes algorithm, complexity, assumptions, verification performed, and tradeoffs.
