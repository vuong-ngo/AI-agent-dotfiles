# Patterns

Use these patterns as starting points, not templates to force onto a problem. For each, check the signals, complexity, pitfalls, and pseudocode against your formalized problem and constraints.

## Two pointers

- **Signals:** sorted data with pair/triple sums, merging sorted arrays, palindrome checks, removing duplicates, or fast/slow pointers on a linked list.
- **Complexity:** O(n) time, O(1) extra space on arrays.
- **Pitfalls:** pair-sum logic requires sorted order; decide whether pointers may meet (`l <= r`) or not (`l < r`); skip duplicates when unique answers are required; fast/slow pointers use two speeds and meet inside a cycle.

```text
l = 0; r = n - 1
while l < r:
    s = a[l] + a[r]
    if s == target: report(l, r); break
    if s < target: l += 1
    else: r -= 1
```

## Sliding window

- **Signals:** longest/shortest subarray or substring satisfying a constraint, fixed-size window of k, or counting windows with a property.
- **Complexity:** O(n) time with a hash map of counts (average); O(1) extra for a fixed alphabet or counters.
- **Pitfalls:** validity must be monotone as the left edge advances; negative values can break sum windows; shrink while invalid and update the answer after shrinking; handle empty windows.

```text
l = 0; best = 0; counts = {}
for r in range(n):
    add a[r] to counts
    while not valid(counts):
        remove a[l] from counts
        l += 1
    best = max(best, r - l + 1)
```

## Prefix sums and difference arrays

- **Signals:** many range-sum queries, range add followed by final readout, subarray sum equals k, or 2D rectangle sums.
- **Complexity:** O(n) build, O(1) range sum; difference array O(1) per range add and O(n) to materialize; subarray sum count O(n) average with a hash map.
- **Pitfalls:** 0-based vs 1-based prefixes; difference array needs size n+1; integer overflow in prefix sums; subarray sum with negatives needs a prefix-frequency map initialized with `{0: 1}`; 2D prefix sums use inclusion-exclusion.

```text
pref[0] = 0
for i in range(n): pref[i + 1] = pref[i] + a[i]
range_sum(l, r) = pref[r + 1] - pref[l]    # inclusive [l, r]
# difference array for add x on [l, r]:
diff[l] += x; diff[r + 1] -= x
prefix = 0
for i in range(n): prefix += diff[i]
```

## Binary search on answer

- **Signals:** minimize/maximize a value with a monotone feasibility predicate, search over a large numeric range, capacity/speed/allocation problems, or searching a sorted structure.
- **Complexity:** O(log(range) * cost(feasible)); each feasibility check must be faster than brute force.
- **Pitfalls:** prove the predicate is monotone; make sure the answer lies inside `[lo, hi]` and hi is feasible; use `lo + (hi - lo) // 2` (or `lo + (hi - lo + 1) // 2` for a maximum) to avoid overflow; handle the final boundary case.

```text
lo, hi = lower_bound, upper_bound   # answer in [lo, hi]
while lo < hi:
    mid = lo + (hi - lo) // 2
    if feasible(mid): hi = mid
    else: lo = mid + 1
return lo
```

## Sorting and greedy exchange

- **Signals:** interval scheduling, deadlines, pairing tasks, minimizing/maximizing a quantity where a local choice seems safe, or canonical coin systems.
- **Complexity:** O(n log n) for sorting plus an O(n) scan; sometimes a heap adds another log factor.
- **Pitfalls:** greedy requires a proof by exchange argument; the sort key and tie-break matter; greedy fails for non-canonical coin systems and many overlapping-interval variants; when in doubt, stress-test against brute force and use DP if no proof exists.

```text
sort intervals by right endpoint ascending
last_end = -infinity; chosen = []
for (l, r) in intervals:
    if l >= last_end:
        chosen.append((l, r)); last_end = r
```

## Monotonic stack

- **Signals:** next or previous greater/smaller element, largest rectangle in a histogram, trapping rain water, stock span, daily temperatures, or removing digits.
- **Complexity:** O(n) amortized time (each index pushed and popped once), O(n) space.
- **Pitfalls:** strict vs non-strict comparison for duplicates changes the answer; decide whether to store values or indices; use a sentinel or flush the stack at the end; for circular arrays iterate 2n positions with modulo.

```text
stack = []   # indices with decreasing values
for i in range(n):
    while stack and a[stack[-1]] < a[i]:
        j = stack.pop()
        next_greater[j] = i
    stack.append(i)
```

## BFS, DFS, and topological sort

- **Signals:** unweighted shortest paths, connected components, cycle detection, reachability, dependency ordering, flood fill, or multi-source spreading.
- **Complexity:** O(V + E) time and O(V + E) space for adjacency lists (O(V) auxiliary for visited/queue); a grid has at most 4 or 8 neighbors per cell.
- **Pitfalls:** mark visited when enqueuing in BFS, not when dequeuing; loop over all vertices for disconnected graphs; recursive DFS can overflow on a chain of 2e5 nodes; a topological order exists only for a DAG, and `len(order) == V` is the cycle check.

```text
dist = [-1] * n; dist[s] = 0; q = deque([s])      # BFS
while q:
    u = q.popleft()
    for v in adj[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1; q.append(v)

indeg = [...]; q = deque(v for v in range(n) if indeg[v] == 0)
order = []                                         # Kahn
while q:
    u = q.popleft(); order.append(u)
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0: q.append(v)
```

## Shortest paths

- **Signals:** shortest distance or path in a weighted graph; check edge direction and weight signs first.
- **Algorithms:** Dijkstra for non-negative weights, O((V + E) log V) with a binary heap; 0-1 BFS for weights 0 and 1, O(V + E); Bellman-Ford for negative edges, O(VE), with one extra pass to detect a negative cycle; Floyd-Warshall for all pairs, O(V^3) time and O(V^2) space.
- **Pitfalls:** negative edges break Dijkstra; 0-1 BFS uses `appendleft` for weight 0 and `append` for weight 1; Bellman-Ford relaxes all edges V-1 times and can stop early when nothing changes; choose INF larger than any possible path and check for unreachable vertices before arithmetic; Floyd-Warshall's outer loop must be `k`.

```text
dist = [INF] * n; dist[s] = 0; pq = [(0, s)]
while pq:
    d, u = heappop(pq)
    if d != dist[u]: continue
    for v, w in adj[u]:
        nd = d + w
        if nd < dist[v]:
            dist[v] = nd; heappush(pq, (nd, v))
```

## Minimum spanning tree

- **Signals:** connect all vertices with minimum total edge weight, or reason about the minimum bottleneck edge; the graph must be undirected.
- **Algorithms:** Kruskal sorts edges and uses DSU, O(E log E); Prim grows a tree with a heap, O((V + E) log V), or O(V^2) without a heap on dense graphs.
- **Pitfalls:** an MST exists only for connected graphs; check that `used == V - 1`; ignore self-loops and handle parallel edges by weight; an MST is not a shortest-path tree.

```text
sort edges by weight ascending
dsu = DSU(n); total = 0; used = 0
for (w, u, v) in edges:
    if dsu.union(u, v):
        total += w; used += 1
        if used == n - 1: break
# connected iff used == n - 1 (for n > 0)
```

## Dynamic programming

- **Signals:** optimal substructure plus overlapping subproblems, counting ways/paths, sequential choices with constraints, or "minimum cost to reach state".
- **Method:** define the state precisely, write the transition from smaller states, set base cases, choose an evaluation order, and identify the final answer. Complexity = number of states * work per transition; memory can often be reduced with rolling rows.
- **Variants:** 1D (stairs, house robber, LIS in O(n^2) or O(n log n)); 2D grid/string (edit distance, LCS, O(nm)); knapsack (O(nW); iterate capacity descending for 0/1, ascending for unbounded; large weights need a different state); interval DP (dp[l][r] by increasing length, O(n^3) splits); tree DP (postorder, merge children; rerooting for all roots); bitmask DP (n <= 20-25, O(2^n * n)).
- **Pitfalls:** missing a state dimension (index, capacity, last choice, parity, mask); wrong iteration order in 1D knapsack; initializing minima with 0 instead of INF; forgetting modulo in counting; overflow; reconstructing the answer without parent pointers when required.

```text
dp = [0] * (W + 1)                  # 0/1 knapsack
for i in range(n):
    for c in range(W, w[i] - 1, -1):
        dp[c] = max(dp[c], dp[c - w[i]] + v[i])
```

## Divide and conquer

- **Signals:** a problem splits into independent subproblems of similar size and can be combined efficiently; merge sort, inversion counting, closest pair, or binary exponentiation.
- **Complexity:** given by its recurrence (see [complexity](complexity.md)); merge sort is O(n log n), binary exponentiation is O(log e).
- **Pitfalls:** base cases; balanced splitting; extra copying in the combine step; for very large n, an iterative bottom-up merge avoids recursion overhead; verify that subproblems are truly independent.

```text
def solve(lo, hi):                 # merge sort + inversion count
    if hi - lo <= 1: return 0
    mid = (lo + hi) // 2
    inv = solve(lo, mid) + solve(mid, hi)
    merge sorted halves, counting right elements taken before left
    return inv
```
