# Combinatorics

Use this reference for counting, enumeration, and modular combinatorics. Always check whether the problem asks for an exact count, a count modulo m, or just one object, and estimate how large the answer or enumeration can grow before choosing a method.

## Basic counting rules

- **Sum rule:** if choices fall into disjoint cases, add the counts: |A or B| = |A| + |B| when A and B cannot both occur.
- **Product rule:** if a choice is made in independent stages, multiply the counts: |A and B| = |A| * |B|.
- **Complement:** count all objects minus those violating a condition, useful when "at least one" or "not" appears.
- **Bijection:** map objects to a simpler set that is easier to count; proving the map is one-to-one and onto is the core step.
- **Decide exact vs modulo:** Python integers are exact but grow; C++/Java need big integers (`boost::multiprecision::cpp_int`, `BigInteger`) for exact large counts, or modular reduction for counts modulo m. Never output a reduced answer when exact output is required.

## Permutations and combinations

| Selection | Ordered? | Repetition? | Count |
| --- | --- | --- | --- |
| k-permutations of n distinct items | yes | no | n! / (n-k)! = n(n-1)...(n-k+1) |
| sequences of length k from n choices | yes | yes | n^k |
| k-subsets of n distinct items | no | no | C(n, k) = n! / (k! (n-k)!) |
| multisets of size k from n types | no | yes | C(n + k - 1, k) |

- C(n, k) = 0 when k < 0 or k > n; C(n, 0) = C(n, n) = 1.
- Symmetry: C(n, k) = C(n, n - k), useful to keep k small when computing directly.
- Distinct permutations of a multiset with multiplicities c1, c2, ...: n! / (c1! * c2! * ...). Compute with exact integer division or modular inverses only when denominators are invertible mod m.

## Binomial coefficients and Pascal's triangle

Pascal recurrence: C(n, k) = C(n - 1, k - 1) + C(n - 1, k), with C(n, 0) = C(n, n) = 1.

- Build a 1D row in O(n) space or a full table in O(n^2) time/space; ideal when n <= a few thousand and the modulus is not prime.
- Row n can also be computed by multiplying by (n - k + 1) / k at each step; in Python exact integer division works at each step, while in fixed-width languages reduce with modular inverses or use big integers.
- When n is large and many queries share the same prime modulus p with n < p, precompute factorials and inverse factorials (see below).
- Avoid floating-point factorials beyond about 170! (they overflow to infinity) and avoid floating-point logs for exact counts.

## Inclusion-exclusion

For events A1, ..., An:

|A1 ∪ ... ∪ An| = sum |Ai| - sum |Ai ∩ Aj| + sum |Ai ∩ Aj ∩ Ak| - ...

Count objects that avoid all bad properties by total - union of bad properties. Typical uses: permutations with forbidden positions (derangements), numbers divisible by at least one of several primes, or placements avoiding forbidden cells.

- Complexity is O(2^n * cost of intersection) if you enumerate subsets of properties directly, so it fits small n or structured intersections.
- Derangements: D(n) = n! - C(n,1)(n-1)! + C(n,2)(n-2)! - ... = (n-1)(D(n-1) + D(n-2)), with D(0) = 1, D(1) = 0.
- Pitfalls: signs and the empty intersection; intersections must be countable; do not use inclusion-exclusion if a direct DP over properties is simpler.

## Stars and bars

Number of non-negative integer solutions to x1 + x2 + ... + xr = S is C(S + r - 1, r - 1) (equivalently C(S + r - 1, S)).

- Positive solutions (xi >= 1): substitute yi = xi - 1, giving C(S - 1, r - 1) for S >= r.
- Upper bounds xi <= ui: subtract solutions where some xi >= ui + 1 using inclusion-exclusion; each chosen violated bound shifts the sum.
- Each xi may have a different shift and coefficient; keep the signs and the residual sum consistent.
- Pitfalls: r = 0 (only S = 0 has one solution), S < 0, and large S with small r (compute C with exact big integers or modular inverses carefully).

## Generating subsets, permutations, and combinations

Enumeration is appropriate only when the number of output objects is itself within the problem's limits (for example n <= 20, or the output is filtered heavily). Otherwise count with DP or a formula.

Backtracking template:

```text
def backtrack(state, start):
    if goal(state):
        output(state)
        return
    for i in range(start, n):
        if pruned(state, i): continue
        state.push(i)
        backtrack(state, i + 1)
        state.pop()
```

- Subsets: at each index choose include or exclude; or iterate a start index with `i` increasing. With duplicate items, sort first and skip equal candidates at the same recursion level.
- Permutations: maintain a used array and skip used positions; for multiset permutations, skip equal unused values at each level. Swapping in place is another option when order does not need restoring.
- Combinations of size k: start index plus pruning `if n - i < k - len(state): break`; deduplicate as with subsets.
- Pruning: sort candidates when helpful, stop when the partial sum/size cannot reach the goal, and use current best bounds for optimization. Pruning must not discard valid solutions.
- Pitfalls: copying state into results (copy the list, not a reference); exponential output; recursion depth up to n; duplicate results from repeated input values.

## Bitmask DP

Represent a subset of up to n items as an integer mask. dp[mask] or dp[mask][last] stores the best/count for that subset.

- Complexity: O(2^n * n) states/transitions for subset DPs, O(2^n * n^2) for TSP-style last-element DPs; O(3^n) when iterating all submasks of every mask. Practical for n <= 20-25; 2^25 is about 3.35e7 masks, and multiple values per mask multiply memory and time.
- Iterate masks in increasing numeric order; adding a bit always produces a larger mask, so this is a valid topological order for forward transitions.

```text
INF = ...
dp = [[INF] * n for _ in range(1 << n)]
for i in range(n):
    dp[1 << i][i] = 0              # or a fixed start
for mask in range(1 << n):
    for u in range(n):
        if dp[mask][u] == INF or not (mask >> u) & 1: continue
        for v in range(n):
            if not (mask >> v) & 1:
                nm = mask | (1 << v)
                dp[nm][v] = min(dp[nm][v], dp[mask][u] + cost[u][v])
```

- Pitfalls: off-by-one on bit positions; forgetting the base case; memory blow-up from 2^n rows; verify transitions iterate unset bits correctly.

## Modular arithmetic

- Keep residues in [0, m) after every operation. In Python, `%` returns a non-negative result for positive m; in C++/Java, `(a - b) % m` can be negative, so use `((a - b) % m + m) % m`.
- **Fermat's little theorem caveat:** if p is prime and a is not divisible by p, then a^(p-1) = 1 mod p, so a^(-1) = a^(p-2) mod p. This fails when p is not prime or when a is divisible by p. For composite moduli, use extended GCD only when gcd(a, m) = 1, or avoid division entirely.
- Precompute for a prime modulus p: fact[0..N], invfact[N] = fact[N]^(p-2) mod p, then invfact[i-1] = invfact[i] * i mod p downward. C(n, k) = fact[n] * invfact[k] * invfact[n-k] mod p in O(1) after O(N) precomputation. This works only while N < p; if n >= p, factorials contain a factor p and are 0 mod p, so inverse factorials do not exist (use Lucas' theorem or compute differently).
- Fast exponentiation: O(log e) time by repeated squaring, reducing after every multiplication. In C++/Java, a product of two residues below 1e9 fits in a 64-bit integer; for moduli near 1e18 use 128-bit intermediate arithmetic or big integers (C++ `__int128`, Java `BigInteger`, Python native).
- Division in counting formulas must happen before modular reduction or through modular inverses; never apply integer division after taking a modulus.

## Overflow and count-size awareness

- Counts grow exponentially: 2^60 is about 1.15e18 (near the signed 64-bit limit of about 9.22e18), and 2^100 is far beyond any 64-bit type.
- If the output is exact and may exceed 64 bits, use arbitrary-precision integers; if the output is modulo m, reduce at every step and keep intermediates within the chosen integer width.
- Binomial coefficients can overflow long before n! does; compute C(n, k) via the multiplicative recurrence with exact division (Python) or modular inverses (prime modulus), and keep k = min(k, n-k).
- Watch products of two values near 1e9 (about 1e18, fitting in signed 64-bit) and sums of many such products (not fitting).
- When the problem asks for a count modulo m, check whether m is prime, whether n can reach or exceed m, and whether negative or zero answers are possible.

## Catalan and Stirling numbers

- **Catalan numbers:** C_n = C(2n, n) / (n + 1), counting balanced parentheses strings, binary trees with n nodes, monotone lattice paths that do not cross a diagonal, and triangulations of a convex polygon. Recurrence: C_0 = 1, C_n = sum_{i=0}^{n-1} C_i * C_{n-1-i}. Compute by recurrence in O(n^2) or by formula when division is safe; modulo p, dividing by n + 1 requires the inverse, so if p divides n + 1 use the recurrence instead.
- **Stirling numbers of the second kind:** S(n, k) counts partitions of n labeled items into k non-empty unlabeled blocks. Recurrence: S(n, k) = k * S(n - 1, k) + S(n - 1, k - 1), with S(0, 0) = 1, S(n, 0) = 0 for n > 0, and S(n, n) = 1. Bell numbers B_n = sum_k S(n, k) count all partitions.
- **Stirling numbers of the first kind:** unsigned c(n, k) counts permutations of n items with exactly k cycles. Recurrence: c(n, k) = c(n - 1, k - 1) + (n - 1) * c(n - 1, k).
- **Derive vs recall:** recall a named formula only when the object matches its definition exactly and the constraints allow the computation. If unsure or the modulus/predicates are nonstandard, derive the recurrence from the combinatorial decomposition, verify the first 4-6 values by hand or brute force, and evaluate with DP.
