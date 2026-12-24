# Complexity analysis

Complexity tells you whether an idea can pass before you spend time implementing it. Report worst-case time and auxiliary space, and state what n, m, or V and E mean.

## Big-O, Big-Omega, Big-Theta

- **O(f)** is an upper bound: the cost grows no faster than f asymptotically, up to constants. Saying "O(n^2)" for a linear algorithm is technically true but misleading; aim for the tightest useful bound.
- **Omega(f)** is a lower bound: the cost grows at least as fast as f.
- **Theta(f)** is a tight bound: both O(f) and Omega(f).
- In practice, "O(n log n)" means worst-case Theta(n log n). Always name the variable: O(n log n) in n, O(V + E) in graph size, O(log W) in a value bound W.
- Drop constants and lower-order terms for asymptotics, but keep them in mind for real limits: 3 passes over 2e5 elements is fine; 100 passes with hash maps may not be.
- Average case and worst case differ. Hash maps are O(1) average but O(n) worst case per operation; some quicksort implementations degrade to O(n^2) on adversarial input.

## Growth rates and operation counts

Useful reference points (log is base 2):

| n | log2 n | n log2 n | n^2 | 2^n |
| --- | --- | --- | --- | --- |
| 10 | 3.3 | 33 | 100 | 1,024 |
| 20 | 4.3 | 86 | 400 | ~1.05e6 |
| 100 | 6.6 | 664 | 1e4 | ~1.27e30 |
| 1,000 | 10 | 1e4 | 1e6 | huge |
| 2e5 | 17.6 | 3.5e6 | 4e10 | impossible |

Reading the table:

- 2e5 with O(n log n) is a few million operations and is comfortable in most languages.
- 2e5 with O(n^2) is 4e10 operations and is not feasible under a time limit.
- 1e6 with O(n^2) is 1e12 operations; O(n) or O(n log n) is required.
- 2^25 is about 3.35e7; a bitmask DP with an extra factor of n becomes roughly 8e8 transitions, so n <= 20 is the usual comfortable range.
- Loops that halve their range are O(log n); loops with two independent indices are O(n^2); three are O(n^3).

## Amortized analysis

Amortized analysis averages the total cost of a sequence of operations, not the cost of one lucky call. An expensive operation can be O(n) worst case while the amortized cost is O(1).

- Dynamic array append: resizing copies elements when capacity is exhausted, but sizes double, so total copying over n appends is O(n), giving O(1) amortized per append.
- Monotonic stack: each index is pushed once and popped at most once, so the entire loop is O(n) even though one iteration may pop many elements.
- Two pointers: the left and right pointers move only forward, so the total work is O(n).
- DSU with path compression and union by size/rank: O(alpha(n)) amortized per operation, effectively constant for realistic n.
- Hash map operations: O(1) average, O(n) worst case; an amortized argument does not protect against adversarial hash collisions.

When you see a nested loop, ask whether the inner pointer or stack pop is bounded by the total moves of an outer variable. If yes, the total complexity is usually linear.

## Recurrences and the Master theorem

Divide-and-conquer and recursive DP costs are often written as recurrences. For T(n) = a * T(n / b) + O(n^d), with a >= 1, b > 1, d >= 0, let c = log_b(a):

| Relation | Result | Example |
| --- | --- | --- |
| d > c | T(n) = O(n^d) | T(n) = 2T(n/2) + O(n^2) = O(n^2) |
| d = c | T(n) = O(n^d log n) | merge sort: a=2, b=2, d=1 = c -> O(n log n) |
| d < c | T(n) = O(n^c) | T(n) = 3T(n/2) + O(n) -> O(n^log2 3) |

- Binary search: T(n) = T(n/2) + O(1), a=1, b=2, d=0, c=0, so O(log n).
- Naive recursive Fibonacci: T(n) = T(n-1) + T(n-2) + O(1) = O(2^n); memoization reduces it to O(n).
- The Master theorem requires equal subproblem sizes and polynomial combine cost. For uneven splits or T(n) = T(n-1) + O(n), expand or sum costs directly (here O(n^2)).
- For a one-parameter DP recurrence, count states and transitions instead: states * work per state.

## Space, stack, and memory limits

- Report auxiliary space separately from input and output. An O(n) extra array is fine at n = 2e5; an O(n^2) table at n = 2e5 is impossible (4e10 cells).
- Recursion uses stack space proportional to depth. Merge sort depth is O(log n), but DFS on a chain or naive recursion over n items can reach depth n.
- CPython's default recursion limit is typically 1000 frames. C++ and Java stacks are also limited (often a few thousand to tens of thousands of frames, depending on frame size and settings). A recursive DFS on 2e5 nodes can crash; use an explicit stack or queue.
- Reducing DP memory: if row i depends only on row i-1, use two rolling rows; if dp[i][j] depends only on previous values in the same row and the previous row, a single 1D array updated in the right direction may suffice. For 0/1 knapsack, iterate capacity downward; for unbounded knapsack, upward.
- Compact storage matters in Python: a list stores pointers and integer objects add overhead; 10 million Python integers can cost hundreds of MB. Prefer arrays of the right size and avoid storing all paths when only counts are needed.
- In C++ and Java, watch typed sizes: int is usually 32-bit, long long (C++) / long (Java) usually 64-bit. Sums over 2e5 values up to 1e9 reach 2e14 and need 64-bit storage.

## Practical limits and language constants

Typical judge limits are around 1-2 seconds of time and 256-512 MB of memory, but they vary; check the problem statement if limits are given. Rough rules of thumb, not guarantees:

- C++ and Java: order 1e8 simple operations per second is often feasible in optimized loops; memory-intensive and object-heavy code is slower. Java collections box integers, so prefer primitive arrays in tight loops.
- Python: interpreted operations are commonly 10-50x slower than equivalent C++ loops; 1e6-1e7 simple Python operations per second is a practical planning range, with built-ins much faster. An O(n log n) built-in sort on 2e5 elements is fine; an O(n^2) Python loop at n = 5e3 may already be slow.
- Built-ins written in C can change the constant dramatically: sorting, `sum`, `bisect`, `heapq`, and `collections` helpers can beat hand-written Python loops, while repeated dict lookups and function calls cost time.
- Input parsing can dominate: for very large input, read all bytes and parse with `split()` or use buffered I/O rather than line-by-line prompting.
- Python arbitrary-precision integers grow slower as values grow; C++/Java fixed-width overflow is silent, so choose the type before implementing.

When a solution is close to the limit, measure with a worst-case input instead of guessing. Optimize the algorithm first, constants second.

## Choosing between candidate algorithms

1. Eliminate candidates that exceed the complexity budget at maximum constraints.
2. Among feasible ones, prefer the simpler and safer: easier to prove, fewer edge cases, lower memory.
3. Compare constants and memory in the target language; O(n log n) with a heavy tree may lose to O(n log n) sorting at 2e5.
4. Check worst-case behavior, not only typical inputs: adversarial hash inputs, sorted or reverse-sorted data, duplicate keys, disconnected graphs, and deep chains.
5. If two candidates are both acceptable, implement the one you can verify fastest, and keep the other as a brute-force oracle for small tests.

Example: for range minimum with point updates, a segment tree gives O(log n) query and update with O(n) memory; a sparse table gives O(1) query but O(n log n) memory and build with no updates; block decomposition gives O(sqrt n) per operation with simple code. Choose based on the query/update mix and the limits.
