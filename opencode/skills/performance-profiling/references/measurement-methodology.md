# Measurement Methodology

Performance work is only as good as its measurements. This reference defines metrics, workload design, noise handling, profiling overhead, and the reasoning that keeps optimization focused.

## Start from the question and user-facing metric

- Tie measurement to what users or operators experience:
  - **Request latency:** time to complete an operation, reported as a distribution and percentile (p50, p95, p99, sometimes p99.9).
  - **Throughput:** completed operations per second at a stated concurrency and error rate.
  - **Resource use:** CPU, memory (RSS and heap), disk, network, and cost per operation.
  - **Frontend:** Largest Contentful Paint (LCP), Interaction to Next Paint (INP), Cumulative Layout Shift (CLS), plus diagnostic timings.
  - **Background work:** job duration, queue delay, startup time, and resource ceilings.
- Prefer a metric the user cares about over an implementation proxy. "Halve checkout p95 latency" is a goal; "reduce loop iterations" is only a hypothesis.
- Define the target and success criterion before changing code, including acceptable tradeoffs (CPU for memory, latency for freshness).
- State units and scope consistently: milliseconds, requests/second, bytes, per-request vs per-batch, whole endpoint vs single handler.

## Define a representative workload

- **Request mix:** real proportions of operations and code paths, including rare-but-important paths (errors, large payloads, cold keys).
- **Data:** representative size, cardinality, distribution, skew, and growth. A 100-row dev database hides quadratic behavior and missing indexes.
- **Concurrency:** realistic concurrent users/connections. Single-threaded latency does not predict behavior under contention or pool limits.
- **State:** warm vs cold caches, JIT, connection pools, page cache, and empty vs populated storage.
- **Environment:** CPU/memory limits, container quotas, runtime/JIT flags, GC settings, build flags (release vs debug), OS, network distance, and dependency versions.
- **Dependencies:** real or faithfully simulated downstream latency and failure rates.

Safety: never copy production data or call production services without explicit permission. Use anonymized/synthetic data with the same shape, or a safe staging environment. Protect secrets and personal data in captured traces and benchmark fixtures.

## Baseline and experiment design

- Measure before changing anything. Record commit, environment, commands, dataset version, and time.
- Change **one variable** at a time. If two things changed, a gain or regression cannot be attributed.
- Control the environment: same machine/container limits, no competing heavy jobs, stable power/thermal conditions, same runtime flags, same data, same workload generator.
- Warm up before steady-state measurement: JIT compilation, class loading, caches, connection pools, page cache, and lazy initialization can dominate early runs.
- Measure long enough to include realistic steady-state behavior, GC cycles, and periodic work; very short runs mostly measure startup noise.
- Repeat runs (commonly at least several, more for noisy environments), report all or aggregate them, and avoid reporting the single best run.
- If differences are small, interleave A/B runs to reduce drift from background load.
- Watch for **noisy neighbors**: shared CI runners, cloud vCPUs, containers on busy hosts, CPU throttling, and background scrapes can dominate results. Note these limits.
- Validate the measurement tool itself: ensure the load generator is not CPU-saturated, the profiler is not causing the bottleneck, and client and server are on appropriate network paths.

## Report distributions and percentiles

- Averages hide tail latency and outliers. Report p50, p95, p99 (and max only with sample count and awareness that extremes are unstable).
- Also report the sample count and error/timeout rate. A fast p50 with 5% errors is not an improvement.
- Show spread/variance (min/max range across runs, standard deviation, or confidence interval) and the comparison conditions.
- Percentiles need enough samples to be meaningful; very high percentiles (p99.9) can be noisy. Use histograms for the full shape.
- Throughput, concurrency, and latency are linked: **Little's Law** says concurrency ≈ throughput × latency (in consistent units). Use it to sanity-check load tests and size pools.
- Load generators that wait for each response before sending the next request can underestimate latency at high load (coordinated omission). Prefer open-loop/constant-arrival-rate tests or understand the limitation of your tool.
- Report cold vs warm behavior separately; merging them hides both.

## Noise, validity, and uncertainty

- Common noise sources: CPU frequency scaling/thermal throttling, shared hosts, garbage collection, JIT tier-up, cache state, background processes, network variability, and data variation.
- If the difference between baseline and change is within run-to-run variation, the effect is unproven. Collect more samples, reduce noise, or measure a more direct signal (CPU profile, call counts, trace spans).
- Do not optimize based on a single micro-benchmark when the real workload has different data, concurrency, or I/O.
- Watch for measurement artifacts: extra logging or tracing, instrumenting every call, debug builds, test-mode branches, or cache benefits from repeated identical inputs.
- Verify the same workload was used before and after, including concurrency and dataset.

## Profiling overhead

- Sampling profilers periodically capture stacks with relatively low overhead; still check overhead and validate that latency/throughput does not change drastically while profiling.
- Instrumentation that records every call or allocates per-event data can dominate runtime, inflate memory, and distort the hot path.
- Timers, tracing spans, and log statements have costs; enable sampling or targeted instrumentation first.
- Production profiling requires permission, care with overhead and user impact, and privacy review for captured stacks, payloads, or identifiers. Prefer staging reproduction where feasible.
- When reporting profile percentages, mention the profiling mode and note that the profile describes the profiled run, not necessarily the unprofiled system.

## Amdahl's law and focus

If a fraction `p` of total time is sped up by a factor `s`, the overall speedup is:

```text
S = 1 / ((1 - p) + (p / s))
```

- Speeding up 20% of runtime by 10x: `S = 1 / (0.8 + 0.02) ≈ 1.22x` overall.
- Speeding up 50% of runtime by 2x: `S = 1 / (0.5 + 0.25) ≈ 1.33x` overall.
- Even infinite speedup of 20% gives at most 1.25x (`1 / 0.8`).
- After a bottleneck shrinks, the remaining hotspot's share grows and another bottleneck may dominate. Re-profile after each significant change.
- Use percentages from a representative run as evidence, not as a permanent guarantee. Look for the largest repeated cost in the real workload rather than the most interesting-looking code.
- Pareto intuition: a few hot paths often dominate; fixing them in order beats spreading effort across many cold paths.

## Decision rules and record

Keep a change only when the improvement is repeatable, meaningful for the target metric, and worth its complexity and risk. Revert when it does not help, is within noise, or adds unmeasured cost elsewhere.

Record each experiment with:

- **Question / metric / SLO:** what is being improved and the target percentile or resource.
- **Workload and environment:** data, concurrency, hardware/container limits, runtime/build flags, warmup and run count.
- **Baseline:** p50/p95/p99, throughput, errors, resources, variance, sample count.
- **Bottleneck evidence:** profile or trace finding with percentages or timings.
- **Hypothesis and change:** one variable changed and predicted effect (Amdahl estimate optional).
- **After:** same metrics, sample count, variance, and side effects.
- **Correctness checks:** tests and behavioral edge cases verified.
- **Limits:** synthetic data, local hardware, missing production paths, and follow-up bottlenecks.
