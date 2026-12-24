# Data structures

Choose a structure from the operations you need, not from habit. For each candidate, check required operations and their frequency, whether the data changes, the memory budget, and implementation risk.

## Quick selection table

| Need | Structure | Typical cost |
| --- | --- | --- |
| Indexed access, iteration, sorting | Array / dynamic array | O(1) index, O(n) insert/delete middle |
| Membership, frequency, grouping by key | Hash map / hash set | O(1) average, O(n) worst case |
| LIFO processing, undo, parsing | Stack | O(1) push/pop |
| FIFO processing, BFS, sliding window | Queue / deque | O(1) at ends |
| Repeated minimum or maximum | Binary heap / priority queue | O(log n) push/pop, O(1) peek |
| Ordered keys, predecessor/successor, range | Balanced BST / ordered map | O(log n) operations |
| Prefix lookup by characters or bits | Trie | O(length) per operation |
| Dynamic connectivity, Kruskal, cycle checks | DSU | O(alpha(n)) amortized |
| Point update and prefix aggregate | Fenwick tree | O(log n) |
| Range query and point/range update | Segment tree | O(log n) |
| Static range min/max/gcd | Sparse table | O(n log n) build, O(1) query |
| Sparse relationships, paths, connectivity | Adjacency list graph | O(V + E) space and traversal |
| Dense relationships, small V | Adjacency matrix | O(V^2) space, O(1) edge lookup |

## Arrays and dynamic arrays

- Operations: random access O(1), append O(1) amortized, insert/delete in the middle O(n), search O(n) unsorted, O(log n) sorted with binary search.
- Use for contiguous sequences, sorting, two pointers, prefix arrays, and DP tables.
- Python `list`; C++ `std::vector`; Java arrays and `ArrayList`. Preallocate when the final size is known to avoid repeated resizing.
- Pitfalls: mutating a list while iterating; off-by-one errors; removing from the front of a Python `list` or Java `ArrayList` is O(n); slicing copies memory.

## Hash maps and hash sets

- Operations: insert, delete, lookup expected O(1), worst case O(n) with pathological collisions; iteration O(n).
- Use for frequency counts, seen sets, grouping, prefix-sum lookup, memoization, and coordinate compression maps.
- Python `dict` and `set`; C++ `unordered_map`/`unordered_set` or ordered `map`/`set`; Java `HashMap`/`HashSet`.
- Keys need stable hashing and equality. Avoid mutable keys (lists, maps) in Python; use tuples, strings, and integers.
- Iteration order: Python `dict` preserves insertion order (guaranteed since Python 3.7), but C++ `unordered_map` and Java `HashMap` do not guarantee any order. Never depend on hash iteration order for output, tie-breaking, or determinism.
- Weaknesses: adversarial or poorly hashed keys can degrade to O(n); storing many small keys has memory overhead. If sorted order or predecessor queries are needed, use a balanced tree or sort offline.

## Stacks, queues, and deques

- Stack: push, pop, peek O(1); use for balanced parentheses, monotonic stacks, DFS, undo, and expression parsing. Python `list` works as a stack.
- Queue: enqueue at back, dequeue at front O(1); use for BFS and level-order traversal. Use `collections.deque` in Python; `ArrayDeque` in Java; `std::queue`/`std::deque` in C++. Avoid Python `list.pop(0)` (O(n)).
- Deque: O(1) push/pop at both ends; use for 0-1 BFS, sliding-window maxima, and monotonic deque problems.
- Pitfalls: forgetting to mark visited before enqueue; using a stack for BFS and expecting shortest paths; confusing LIFO and FIFO order.

## Heaps and priority queues

- Operations: peek O(1), push O(log n), pop O(log n), build from n elements O(n) via heapify.
- Use for Dijkstra, Prim, k-way merging, top-k, scheduling, and a running median with two heaps.
- Python `heapq` is a min-heap on lists; negate values for a max-heap or store tuples with a tie-break index. C++ `std::priority_queue` is a max-heap by default; Java `PriorityQueue` is a min-heap by default.
- Lazy deletion: push updated entries and skip stale ones when popped (check against the current best distance or version). Keep stale entries from growing without bound where possible.
- Pitfalls: comparing mutable objects without a total order; forgetting tie-breakers in tuples; mutating an item already in the heap breaks heap order, so push a new entry instead.

## Balanced trees and ordered maps

- Operations: insert, delete, lookup, predecessor, successor, lower/upper bound, and range iteration in O(log n).
- Use when keys must stay sorted under updates: ordered statistics, interval scheduling with deletions, sweep-line, and dynamic rank queries.
- C++ `std::map`/`std::set` (typically red-black trees); Java `TreeMap`/`TreeSet`. Python's standard library has no balanced BST: use `bisect` on a sorted list for static or few-update cases (insert/delete are O(n)) or an offline approach; third-party sorted containers are an option only when dependencies are allowed.
- Pitfalls: `bisect` insertion into a Python list is O(n), so repeated insertions can become O(n^2); C++ `map` operator[] inserts default values for missing keys; iterator invalidation rules differ from hash maps.

## Tries

- Operations: insert and query a string of length L in O(L), memory O(total characters stored) for sparse children (or O(alphabet * nodes) for dense arrays).
- Use for prefix matching, autocomplete, dictionary lookup, word break, and XOR tries for maximum XOR pair queries (bitwise trie over the value bit width).
- Pitfalls: clearing a full child array per node is costly; estimate nodes = total characters + 1; recursion depth equals key length; for XOR tries decide the bit width from value bounds.

## Disjoint set union (DSU)

- Operations: `find(x)` with path compression and `union(a, b)` with union by size/rank gives O(alpha(n)) amortized per operation, effectively O(1); initialization O(n).
- Use for dynamic connectivity in undirected graphs, Kruskal's MST, cycle detection, and grouping components.
- Maintain `parent`, `size` (or rank), and optionally component aggregates (count, min/max, weight) updated on union.
- Pitfalls: forgetting path compression or union by size gives O(log n) or worse; union must attach the smaller root to the larger; DSU does not support deletion or directed reachability.

## Fenwick tree (binary indexed tree)

- Operations: point add O(log n), prefix sum query O(log n), range sum via two prefix queries; 1-indexed internally.
- Build: O(n log n) by repeated adds or O(n) by copying the array and accumulating into parents.
- Use for prefix sums with updates, inversion counting with coordinate compression, and difference-array range add / point query.
- Requires an invertible or subtractable aggregate; it is not a general range-min structure.
- Pitfalls: 0-based/1-based indexing; updating index 0 loops forever; coordinate compression when values are large; range update plus range query needs two BITs.

## Segment tree

- Operations: point update O(log n), range query O(log n), range update with lazy propagation O(log n); memory O(n) (iterative tree size 2N) or O(4n) recursive.
- Use for range min/max/sum/gcd with updates, range assignment/add, and queries that Fenwick cannot express.
- Iterative bottom-up segment tree is compact and fast for associative operations: leaves at `size + i`, combine children upward, query by walking both boundaries.
- Lazy propagation applies to range updates: store a pending tag, push it down before recursing or before partial queries.
- Pitfalls: non-commutative operations require correct left/right accumulation order; choose the neutral element carefully; lazy tag composition order; recursion depth O(log n) is safe.

## Sparse table

- Build O(n log n) time and memory; each range query O(1) for idempotent operations (min, max, gcd, AND/OR).
- Use for static arrays with many range queries and no updates. For range sum without updates, prefix sums are simpler (O(1) query, O(n) memory).
- Query [l, r] with k = floor(log2(r - l + 1)): combine table[k][l] and table[k][r - 2^k + 1]; overlap is fine only because the operation is idempotent.
- Pitfalls: memory n log n can exceed limits for large n; not suitable for non-idempotent operations or updates; precompute a log table.

## Graphs and grids

- Adjacency list: O(V + E) space, iterate neighbors of u in O(deg(u)); best for sparse graphs and traversals. Python: list of lists; C++: `vector<vector<int>>`; Java: `List<List<Integer>>`.
- Edge list: O(E) storage, convenient for Kruskal, Bellman-Ford, and input processing before building adjacency.
- Adjacency matrix: O(V^2) space, O(1) edge existence check, O(V^2) traversal; useful for dense graphs, Floyd-Warshall, and small V.
- Grids: implicit graphs; each cell has up to 4 or 8 neighbors. Use direction arrays, check bounds before access, and avoid recursion on large grids.
- Pitfalls: forgetting to handle disconnected components; directed edges need only one direction; parallel edges and self-loops; 1-indexed vs 0-indexed nodes; storing weights as 32-bit when path sums exceed it.

## Language-specific notes

- Python: `dict`/`set` average O(1); string hashing is randomized per process unless `PYTHONHASHSEED` is fixed, so do not rely on hash order. Integers are arbitrary precision. `list` is a dynamic array; `deque` for ends; `bisect` for sorted lists; `heapq` min-heap; `sys.setrecursionlimit` only with a justified depth bound.
- C++: `int` is commonly 32-bit and `long long` 64-bit; use `long long` for large sums/products. `std::unordered_map` uses node-based storage with overhead; `std::map` keeps sorted order. `std::priority_queue` defaults to max-heap. Reserve hash containers when the size is known.
- Java: `int` is 32-bit and `long` 64-bit; `ArrayList`, `ArrayDeque`, `HashMap`, `TreeMap`, and `PriorityQueue` are standard. Boxed generics cost memory and time; use primitive arrays for large DP tables and dense graphs. Recursion depth is constrained by stack size.
