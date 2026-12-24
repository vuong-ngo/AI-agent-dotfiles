---
name: algorithms
description: Solve algorithmic and combinatorial programming problems rigorously, covering counting, enumeration, and optimization with complexity analysis, implementation, and brute-force verification.
---

# Algorithms and combinatorics

Use this skill for algorithmic or combinatorial programming tasks: counting, enumeration, optimization, graph or grid problems, dynamic programming, and contest-style or interview-style problems with explicit input and constraints. For ordinary application code (features, refactors, bug fixes inside a project), use the normal project workflow and other project skills instead.

## Workflow

1. **Formalize the problem.** Restate the input, output, constraints, indexing, and assumptions in your own words. Do not write code before the model and complexity budget are clear. If a constraint that changes the approach is missing, ask one focused question; otherwise state the assumption and proceed.
2. **Work small examples.** Trace two or three hand examples, including a minimal input and an adversarial edge case. Try to construct a counterexample to your first candidate approach.
3. **Derive the algorithm and choose data structures.** Start from brute force, identify repeated or wasted work, then apply a pattern or derive a recurrence. Justify why each structure fits the required operations.
4. **Bound complexity.** Give worst-case time and memory in Big-O, check them against the limits, and account for constants, recursion depth, and integer width.
5. **Implement carefully.** Prefer iterative code when depth can be large; keep randomness deterministic; watch indexing, overflow, and modular arithmetic.
6. **Verify.** Run the samples, hand edge cases, a brute-force stress test on small random inputs with a fixed seed, and a maximum-size performance test when feasible.
7. **Explain tradeoffs.** Report the algorithm, complexity, assumptions, what was verified, and a meaningful alternative with its cost.

## Safety rules

- Never run exponential or factorial brute force at production scale; use it only as a small-case oracle.
- Bound recursion depth explicitly or convert to an iterative stack or queue. Raise a recursion limit only with a proven bound.
- Use 64-bit or arbitrary-precision integers when values or sums can exceed 32 bits; use modular arithmetic when the answer is required modulo a number.
- Seed every random generator in tests and keep generated values inside the stated constraints.
- In counting formulas, watch intermediate overflow and division order, especially under a modulus.

## First move by problem shape

| Problem shape | First move | Reference |
| --- | --- | --- |
| Count objects or ways | derive a recurrence or closed form, then check overflow and modulus | [Combinatorics](references/combinatorics.md) |
| Enumerate all valid objects | estimate output size before backtracking | [Combinatorics](references/combinatorics.md) |
| Minimize or maximize | identify state and transition, or prove a greedy exchange | [Patterns](references/patterns.md) |
| Subarray or substring condition | two pointers, prefix sums, or sliding window | [Patterns](references/patterns.md) |
| Connectivity, reachability, ordering | BFS/DFS, topological sort, DSU | [Patterns](references/patterns.md) |
| Weighted paths or spanning tree | check edge weight signs, then pick shortest path or MST | [Patterns](references/patterns.md) |
| Range queries with updates | Fenwick or segment tree; static min/max suggests sparse table | [Data structures](references/data-structures.md) |
| Small n with many constraints | bitmask DP or meet-in-the-middle, not full enumeration | [Combinatorics](references/combinatorics.md) |
| Large n and monotone decision | binary search on the answer | [Patterns](references/patterns.md) |

## Complexity decision table

| Constraint signal | Typical target | Common tools |
| --- | --- | --- |
| n <= 10 | O(n!), O(2^n * n) | permutations, subsets, backtracking |
| n <= 20-25 | O(2^n * n), O(2^(n/2)) | bitmask DP, meet-in-the-middle |
| n <= 100-500 | O(n^3) or O(n^2) | interval DP, Floyd-Warshall |
| n <= 2,000-5,000 | O(n^2) or O(n^2 log n) | 2D DP, dense graph algorithms |
| n <= 2e5 | O(n log n) | sorting, heap, Fenwick/segment tree, two pointers on sorted data |
| n <= 1e6-1e7 | O(n) or O(n log n) with small constants | prefix sums, hash maps, monotonic stack |
| value up to 1e18 | O(log value) | binary search on answer, fast exponentiation |
| answer modulo a prime | polynomial in n | precomputed factorials and inverses, Pascal triangle |

These are heuristics, not guarantees. Operation counts, memory use, and language constants decide whether an approach passes; O(n sqrt n) can be fine for n = 2e5 in fast languages and too slow for n = 1e6.

## Correctness and explanation

Before finalizing, state why the algorithm is correct: an invariant, induction over states, a greedy exchange argument, or equivalence to the brute-force definition. Give worst-case time and auxiliary space, note assumptions, and mention one alternative with its tradeoff (for example O(n^2) DP versus O(n log n) with a segment tree).

## Common failure modes

- Coding before reading all constraints, multiple-test-case rules, or the output modulo.
- Assuming sorted input, connectivity, distinctness, or acyclicity that is not stated.
- Using recursive DFS on a path of length 2e5, or Python recursion without a raised, justified limit.
- 32-bit overflow in sums, products, counts, or binary-search midpoint calculations.
- Greedy without an exchange argument; exponential search where DP is required.
- Enumerating all paths or subsets without noticing the output itself is exponential.
- Relying on hash-map iteration order or unseeded randomness.

## Verification order

1. Run all samples and compare exact output.
2. Run hand-built edge cases from the catalog.
3. Run a brute-force stress test on small random inputs with a fixed seed.
4. Run a maximum-size performance test when the solution is close to the limits.
5. Re-run after any change and keep failing cases as regression tests.

## Reference map

- [Problem framing](references/problem-framing.md): restating tasks, input invariants, constraints-to-complexity budgets, examples, counterexamples, and when to ask.
- [Complexity](references/complexity.md): Big-O/Theta/Omega, amortized analysis, recurrences, space and stack limits, constants, and choosing between candidate algorithms.
- [Data structures](references/data-structures.md): operations, complexities, selection guidance, and language notes for arrays, hash maps, stacks, heaps, ordered trees, tries, DSU, Fenwick/segment trees, sparse tables, and graphs.
- [Patterns](references/patterns.md): two pointers, sliding windows, prefix sums, binary search on answer, greedy, monotonic stack, graph traversals, shortest paths, MST, DP, and divide and conquer.
- [Combinatorics](references/combinatorics.md): counting rules, permutations and combinations, binomial coefficients, inclusion-exclusion, stars and bars, enumeration with pruning, bitmask DP, modular arithmetic, and Catalan/Stirling numbers.
- [Testing edge cases](references/testing-edge-cases.md): edge-case catalog, brute-force stress testing, deterministic generators, performance timing, and a regression checklist.
