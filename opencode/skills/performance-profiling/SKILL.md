---
name: performance-profiling
description: Measure and improve performance using evidence rather than guesses. Use when investigating slow responses, high resource use, memory growth, frontend lag, database slowdowns, or validating a performance change against a baseline.
---

# Performance Profiling

Use this skill when the goal is to make software faster or more resource-efficient and you need evidence for where time, memory, or other resources go. The loop is: define the metric, baseline a representative workload, profile to find the bottleneck, change one variable, re-measure under the same conditions, and guard correctness.

- Use `systematic-debugging` for crashes, wrong results, or failures unrelated to speed.
- Keep behavior-preserving structural cleanup separate from performance changes when practical; use `refactoring` for pure restructuring.
- Do not guess the bottleneck from source reading alone when you can measure it.

## Workflow

### 1. Define the user-facing metric and workload

- Choose what users or operators experience: request latency percentiles, interaction latency, startup time, throughput at fixed concurrency, error rate, memory ceiling, CPU/I/O cost, or a frontend metric such as LCP, INP, or CLS.
- State the target or SLO and time frame, including which percentile matters. Averages hide tail latency; p95 and p99 often matter more.
- Define the workload: representative request mix, data size and shape, concurrency, cache state, payload sizes, hardware or container limits, and configuration.
- Ask permission before using production data or production services for benchmarking. Prefer synthetic, anonymized, or staging data that preserves the important size and distribution.
- Check resource limits and ownership before running anything heavy. Avoid noisy-neighbor impact, unexpected cloud cost, and load against third-party services.

### 2. Establish a baseline

- Measure before changing code. Record the environment, commit, build flags, dataset, concurrency, warmup, run count, and exact commands.
- Warm up JIT, caches, connection pools, and page cache before measuring steady-state behavior, then run enough repetitions to see variance.
- Report distributions and sample counts (p50, p95, p99, throughput, errors), not a single run or a lone average.
- Separate cold-start from steady-state and single-request from loaded behavior; they have different bottlenecks.
- If the baseline is noisy or the effect size is near noise, improve the measurement before optimizing. See [measurement-methodology.md](references/measurement-methodology.md).

### 3. Locate the bottleneck with profiling or instrumentation

- Start with the cheapest evidence: request traces, timing breakdowns, system metrics, GC logs, slow-query logs, and browser performance panels.
- Choose an approach by suspected bottleneck:
  - CPU-bound work: sampling CPU profiler and flame graph, from [cpu-profiling.md](references/cpu-profiling.md).
  - Growth, allocation thrash, or pause issues: heap/RSS measurement and allocation profiling, from [memory-profiling.md](references/memory-profiling.md).
  - Waiting on I/O, RPCs, or round trips: blocking analysis and call counts, from [io-and-network.md](references/io-and-network.md).
  - Frontend loading or interaction lag: browser metrics, waterfall, and main-thread work, from [frontend-performance.md](references/frontend-performance.md).
  - Database time: query plans, round trips, locks, and pools, from [database-performance.md](references/database-performance.md).
- Treat tool names and flags in references as ecosystem examples. Verify the tool is installed and check its help output or local documentation for your version before running it.
- Account for profiling overhead. Sampling is usually cheaper than instrumenting everything; validate surprising profile results with a second signal.
- Find the hot path: time or allocations that repeat frequently under the real workload, not just the largest function in the codebase.

### 4. Form one hypothesis and change one variable

- Write the hypothesis as a testable statement, for example: "Most latency is spent waiting on serial per-item RPCs; batching will cut round trips by 10x."
- Estimate the ceiling with Amdahl's law: optimizing 20% of time by 10x gives at most about 1.6x overall speedup; see [measurement-methodology.md](references/measurement-methodology.md).
- Make one change at a time and keep it small enough to review. Avoid bundling refactors, dependency upgrades, caching, and tuning together.
- Prefer fixing the dominant cost over micro-optimizing cold code. If the profile shifts after a fix, re-profile instead of stacking speculative changes.
- Keep behavior and correctness intact; run relevant tests after each change. Add edge-case tests if the optimization adds caches, batching, concurrency, or fast paths.

### 5. Re-measure under identical conditions

- Repeat the same workload with the same warmup, repetition count, data, and environment. Compare percentiles and error rates, not just the best run.
- Check for regressions outside the target metric: tail latency, CPU, memory, I/O, cost, startup time, and correctness under concurrency.
- If the improvement is within noise, collect more samples or report that no clear improvement was shown.
- Revert changes that do not help or that add unjustified complexity. Record negative results briefly so the next attempt skips them.
- Use [optimization-checklist.md](references/optimization-checklist.md) before keeping a change.

### 6. Record result, limits, and follow-ups

- Report the metric and SLO, workload and environment, baseline and after distributions with sample counts, the bottleneck evidence, the change, correctness checks, and remaining limits.
- State what was not measured or what is environment-specific, for example, synthetic data, local hardware, single region, or warm cache.
- Note follow-up bottlenecks that became visible after the improvement.

## Safety and limits

- Do not run benchmarks or load tests against production data, production services, shared infrastructure, or third parties without explicit permission.
- Watch resource costs and noisy-neighbor effects: bound concurrency and duration, monitor the target and its dependencies, and stop if errors or latency spike.
- Do not weaken timeouts, retries, or security controls just to make a metric look better.
- Be careful with profiling in production: overhead, privacy of captured stacks and data, and retention rules. Prefer staging or sampling with permission.
- Clean up temporary data, load generators, feature flags, and profiling artifacts when finished.

## References

- [measurement-methodology.md](references/measurement-methodology.md) — metrics, percentiles, workload design, noise, profiling overhead, Amdahl's law.
- [cpu-profiling.md](references/cpu-profiling.md) — sampling vs instrumentation, flame graphs, ecosystem tools, hot-path analysis.
- [memory-profiling.md](references/memory-profiling.md) — leaks vs churn, RSS vs heap, snapshots, GC pauses, bounded caches.
- [io-and-network.md](references/io-and-network.md) — blocking I/O, batching, connection reuse, N+1, timeouts, caching.
- [frontend-performance.md](references/frontend-performance.md) — Core Web Vitals, waterfall, bundles, images and fonts, rendering, browser measurement.
- [database-performance.md](references/database-performance.md) — query plans, indexes, N+1, pools, locks, pagination, caching.
- [optimization-checklist.md](references/optimization-checklist.md) — keep/revert checklist and performance anti-patterns.
