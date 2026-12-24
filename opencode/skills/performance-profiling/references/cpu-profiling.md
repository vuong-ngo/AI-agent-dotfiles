# CPU Profiling

Use CPU profiling when work is limited by processor time: high CPU use, latency that grows with CPU load, hot parsing/serialization/compression/loops, or container CPU throttling. If wall time far exceeds CPU time, the bottleneck may be waiting, locks, I/O, or the database; see [io-and-network.md](io-and-network.md).

## Sampling vs instrumentation

- **Sampling profilers** periodically capture call stacks (often via timer/signal, kernel perf events, or runtime sampling). Low overhead, statistical view of where CPU time goes. Short-lived or inlined functions may be missed or attributed to callers; results depend on sample count.
- **Instrumentation** wraps functions or records events/timers for every call. Deterministic call counts and per-call timings, but overhead can distort hot paths, allocate memory, or change inlining; code outside instrumented functions is invisible.
- **Tracing/off-CPU profiling** captures blocking, scheduling, syscall, or lock waits rather than on-CPU time. Use it when threads spend most wall time waiting; a CPU profile will look idle or misleading.
- Start with sampling. Use targeted instrumentation or counters to confirm a specific hypothesis (for example, call count per request, bytes processed, allocations) rather than instrumenting everything.

## Reading a CPU profile

- Distinguish **self time** (work attributed to a frame) from **inclusive/total time** (frame plus callees). Sorting by self time finds where CPU is actually spent; inclusive time reveals expensive subtrees.
- Look for repeating call paths under the real workload, not just the single largest number in a dev run.
- Check sample count and sample quality. Too few samples produce misleading hot spots.
- Ensure builds are representative: optimized/release builds with symbols and frame pointers or unwinding info. Debug builds and missing symbols make runtime/library frames dominate.
- In managed runtimes, user code may sit under interpreter, JIT compiler, GC, or allocator frames. Separate runtime overhead (GC, compilation, safepoints) from application hot spots.
- Multi-threaded profiles aggregate samples across threads. Identify which threads/workers contribute; one busy background thread can skew an aggregate.
- CPU time is not end-to-end latency. Parallel work, queueing, waits, and scheduling delays belong to wall-clock/off-CPU analysis.

## Flame graphs

- Width represents the proportion of samples (cost), not elapsed time. Height shows stack depth. The root is at the bottom, callees stack above it.
- The x-axis is **not chronological**; frames are ordered to merge identical stacks, not by time. Do not read left-to-right as execution order.
- Wide frames high in the stack (near the top/leaves) point to work done directly in that function or its callees, depending on width; wide leaf frames indicate self time in that leaf. Wide towers show a frequently used call subtree.
- Click/zoom to focus a subtree; search for a function to highlight all its occurrences across stacks.
- Compare before/after flame graphs (or differential flame graphs where tooling supports them) to see whether the target hotspot shrank and a new one appeared.
- Inverted or icicle graphs flip the root to the top; they are often used for memory or off-CPU stacks. Confirm the orientation before reading "top" and "bottom".
- Flame graphs do not show call order/time or blocked time unless built from off-CPU/wall-clock samples, and they do not show call counts.

## Tools by ecosystem (examples; verify availability and flags)

Tool names below are starting points, not guarantees for your environment. Check that a tool is installed, verify its version and flags with `--help` or local docs, and confirm permissions.

- **Linux (native, C/C++, Rust, many runtimes):** `perf` (`perf record`, `perf report`, `perf stat` for counters). Kernel/perf_event permissions and container capabilities may block or restrict sampling; symbols may need debug info. eBPF-based tools exist but require privileges and setup.
- **Python:** standard-library `cProfile` with `python -m cProfile ...` and `pstats` for deterministic per-function stats; `py-spy` as an external sampling profiler (no code change; attaching may need permissions). Profile each worker process separately; the GIL means thread profiles can differ from multiprocessing behavior; C extension time may appear as native code.
- **Node.js:** `node --cpu-prof` writes a `.cpuprofile` file that can be opened in Chrome DevTools; `--inspect` plus DevTools Profiler is interactive. Worker threads and native addons may produce separate or unsymbolized frames.
- **Go:** `runtime/pprof` or `net/http/pprof` for CPU profiles; `go test -cpuprofile` for tests; inspect with `go tool pprof`. Go also provides goroutine/block/mutex profiles for waits and contention, which CPU profiles do not show.
- **Java/JVM:** JDK Flight Recorder via `jcmd` (`jcmd <pid> JFR.start`, `jcmd <pid> JFR.dump`) or `-XX:StartFlightRecording`; analyze in JDK Mission Control or the `jfr` tool where available. JFR also captures allocation, GC, and latency events. JIT inlining hides small methods; async-profiler is a third-party sampling option if adopted by the project.
- **.NET and other runtimes:** use the platform/runtime profiler (`dotnet-trace` or runtime diagnostics tooling, platform sampling profilers). Verify it is installed and supported for your version.

## Workflow

1. Reproduce a representative workload and warm it up so JIT, caches, and pools are in steady state.
2. Capture a profile long enough to gather enough samples for the target path; note sampling frequency and dropped samples if reported.
3. Find the dominant cost: inspect top self-time frames and inclusive subtrees; map frames to source lines and understand callers.
4. Validate the target against the workload: is this hot path executed frequently per request or with costly inputs?
5. Write one hypothesis and predict the expected effect (use Amdahl's law from [measurement-methodology.md](measurement-methodology.md)).
6. Implement one minimal change; keep behavior identical and run focused tests.
7. Re-run the same workload and re-profile. Confirm the hotspot moved or shrank, check end-to-end latency distribution, and watch for new hotspots or regressions in tails, memory, or correctness.
8. Record before/after profiles or summary percentages and any limits.

## Pitfalls

- Optimizing a cold path or a function that looks complex but takes a tiny share of time.
- Trusting a single tiny micro-benchmark with unrepresentative input or warm cache.
- Profiling debug/unoptimized builds or missing symbols; runtime internals can dominate.
- Ignoring container CPU limits/throttling: CPU usage may look moderate while the process is being throttled.
- Overlooking off-CPU time: locks, I/O waits, GC pauses, and scheduling are invisible or under-represented in CPU profiles.
- Acting on one profile with very few samples or ignoring sampling bias against short/inlined functions.
- Moving work to another thread or process and calling it faster without measuring end-to-end latency and resource cost.
- Instrumenting everything, thereby changing the performance you are trying to measure.
- Comparing profiles taken under different workloads, warmup, or builds.
- Expecting CPU optimization to fix a queueing or downstream bottleneck; re-profile after each change.
