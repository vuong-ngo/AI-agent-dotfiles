# Optimization Checklist and Anti-Patterns

Use this before keeping any performance change, and during review. It expands the keep/revert decision in [SKILL.md](../SKILL.md).

## Preconditions

- [ ] There is a user-facing or operational metric with a target or SLO, not just an intuition that code "looks slow."
- [ ] A representative workload is defined: data size/shape, request mix, concurrency, warm/cold state, environment, and limits.
- [ ] A baseline exists with warmup, repeated runs, sample count, distribution (p50/p95/p99), error rate, and resource use.
- [ ] Bottleneck evidence points to where time/resources are actually spent (profile, trace, plan, metrics), not just source reading.
- [ ] Safety is covered: no production data/services/third parties without permission, bounded load, resource-cost awareness, noisy-neighbor consideration.

## Before/after each change

- [ ] One hypothesis, one variable changed. The change is small enough to review and attribute.
- [ ] Predicted effect is written down, including an Amdahl-style ceiling where useful.
- [ ] The hot path is targeted under realistic inputs; cold paths and micro-optimizations are not prioritized.
- [ ] Tool availability, version, and flag meaning were checked for the profiler/benchmark tooling used.

## Correctness guards

- [ ] Relevant tests pass, including edge cases affected by the change.
- [ ] New fast paths, caches, batching, concurrency, or precomputation have tests for correctness and failure behavior.
- [ ] Error types/messages, ordering, idempotency, timeouts, and security/auth behavior remain correct.
- [ ] No tests were weakened or skipped, and no behavior change is hidden in a performance change.

## Re-measurement

- [ ] Same workload, environment, warmup, run count, and data as baseline.
- [ ] Distributions and sample counts are compared; improvement is larger than run-to-run noise.
- [ ] Tail latency (p95/p99), error rate, throughput, CPU, memory, I/O, and cost were checked for regressions.
- [ ] The profile shifted as predicted or a new bottleneck is identified; the change did not merely move work elsewhere.
- [ ] Startup/cold-path and concurrent behavior were not harmed.
- [ ] Resource limits (memory ceilings, pool limits, disk, quotas) are respected.

## Simplicity and ownership

- [ ] The complexity added is justified by the measured gain; a simpler change or no change was considered.
- [ ] No unnecessary dependency, configuration flag, or tuning knob was added.
- [ ] Caches are bounded with clear invalidation and metrics; queues are bounded with backpressure.
- [ ] Changes can be reverted cleanly (small commit/diff), and any temporary instrumentation was removed or made opt-in.
- [ ] If the change is not measurably helpful, it is reverted or the measurement is improved.

## Results record

- [ ] Goal metric/SLO and percentile.
- [ ] Workload, data, environment, commands, warmup, repetitions, and variance.
- [ ] Baseline vs after numbers with sample counts and errors.
- [ ] Bottleneck evidence and hypothesis.
- [ ] Correctness tests run and results.
- [ ] Limits (synthetic data, local hardware, missing paths) and follow-ups.

## Anti-patterns to avoid

- **Premature optimization:** changing internals before defining the metric or finding the hot path. Avoid making code harder to read based on speculation.
- **Optimizing a cold path:** improving a function that rarely runs or accounts for a tiny fraction of time while the real cost is elsewhere.
- **Micro-benchmark extrapolation:** measuring a tight loop with toy inputs or hot caches and assuming real workloads behave the same. Micro-benchmarks can be useful for comparing algorithms, but must reflect data sizes and include realistic overhead.
- **Ignoring tails:** optimizing averages or p50 while p99 regresses or stays poor; tail latency often drives user experience and retries.
- **Single-run decisions:** declaring victory or defeat from one noisy run; not warming up; comparing runs under different load or hardware.
- **Changing multiple variables:** bundling caching, batching, and tuning so the cause of a gain or regression is unknown.
- **Optimizing without correctness:** dropping validation, weakening consistency, skipping edge cases, or hiding failures to hit a number.
- **Measuring production without permission:** benchmarking live services, production data, shared clusters, or third-party APIs; creating noisy-neighbor incidents or unexpected cost.
- **Mistaking resource shifts for wins:** moving work to another thread, process, client, or background job without measuring end-to-end latency and total resource cost.
- **Unbounded caches, queues, and pools:** trading memory/overload for speed without limits, invalidation, or monitoring.
- **Masking latency with smaller timeouts or fewer retries:** turning latency into errors or hidden failures.
- **Adding threads/async to block on the same bottleneck:** increasing concurrency against a saturated dependency or event loop blocked by synchronous work.
- **Over-indexing or blind tuning:** adding indexes/GC flags/thread counts without plans, logs, measurements, or maintenance awareness.
- **Optimizing lab scores only:** improving a synthetic benchmark or Lighthouse score while field metrics, interaction, or real-user latency stays poor.
- **Keeping unmeasured complexity:** leaving fast paths, flags, or pools that no measurement justified; they add maintenance and bug risk.
- **Benchmarking with debug builds or profilers attached:** drawing conclusions from unrepresentative builds or heavy instrumentation; forgetting that profilers alter timing and memory.

## Keep or revert decision

```text
Improvement repeatable and meaningful for the target metric?
  No  -> improve measurement or revert; record the result.
  Yes -> did any tail/resource/correctness metric regress?
           Yes -> revert or redesign; do not trade silent regressions.
           No  -> is the gain worth the added complexity?
                    No  -> revert and note the ceiling.
                    Yes -> keep, document limits, remove temporary tooling.
```

For any kept change, state the before/after numbers, the conditions that produced them, and what remains unverified.
