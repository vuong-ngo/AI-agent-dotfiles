# Memory Profiling

Use memory profiling when memory grows without bound, containers get OOM-killed, garbage collection consumes CPU or adds latency pauses, or caching/allocation dominates resource use. Memory is a first-class resource: improvements must consider throughput and latency, not only peak bytes.

## First questions

- Is memory actually growing over time, or high but stable (expected working set or cache)?
- Does it return to baseline after the workload stops and GC has run, or after idle? A leak retains memory that is no longer needed; churn allocates and frees rapidly; a cache or high-water mark plateaus.
- Did the workload or data size change? Compare memory per request or per stored item, not only raw total.
- Is the pressure in the managed heap or off-heap/native memory? They require different tools.

## Key distinctions

- **RSS (resident set size):** physical memory being used by the process right now. Includes heap, stacks, JIT code, native libraries, buffers, shared memory, and page-cache-backed mappings.
- **Virtual size (VSZ):** address space reserved; can be large without physical usage. Do not use it alone as a leak signal.
- **Managed heap:** objects allocated by the runtime and reclaimed by GC. Heap usage may look fine while RSS grows due to native buffers, threads, or fragmentation.
- **Off-heap/native:** direct buffers, compression/IO buffers, native libraries, thread stacks, class metadata, memory-mapped files, allocator fragmentation. Heap profilers may miss these.
- **Retained vs allocated:** allocation profiles show where memory is created; retained/live profiles and heap snapshots show what is still reachable and why.
- **Fragmentation and allocator behavior:** freed memory may remain reserved by the allocator/runtime and not immediately return to the OS. Distinguish inability to reuse from unbounded growth.
- **Container view:** for processes in cgroups, use the container memory metrics and limits; an OOM kill depends on cgroup usage including page cache and shared memory, not just one process's heap.

## Workflow

1. **Measure baseline over time.** Track RSS and, where available, runtime heap usage during representative load, at idle, and after load stops. Record GC activity if the runtime exposes it.
2. **Classify the pattern:**
   - Repeated load cycles with memory climbing and not recovering after GC → leak or unbounded growth candidate.
   - Sawtooth returning to a stable baseline → expected allocation churn or GC cycles.
   - Step up then plateau → cache, pool, or working-set sizing; verify the plateau is bounded and intentional.
   - Slow steady climb independent of workload → possible accumulation in registries, queues, listeners, or native memory.
3. **Separate heap from non-heap.** If heap is stable but RSS climbs, inspect native allocations, image/buffer pools, threads, maps, or unclosed resources.
4. **Profile allocations and live objects.** Capture allocation profiles to find hot allocation sites and heap snapshots/live profiles to find dominant retainers and reference paths.
5. **Compare at equivalent states.** Take snapshots after the same warmup/GC/load phase, then repeat a load cycle to see which objects are retained across cycles.
6. **Fix ownership and bounds:** release references, cancel timers/subscriptions, close native resources, bound caches/queues.
7. **Re-measure** over a longer run with the same workload; check CPU/GC time, latency, and correctness, not just peak RSS.
8. **Record limits:** workload duration, data size, container limit, GC settings, and remaining headroom.

## Allocation churn

- High allocation rates trigger frequent minor GCs and promotion, consuming CPU and causing latency spikes even if live heap is small.
- Measure allocation volume/rate per request or per operation and identify the top sites (temporary collections, string concatenation, boxing, serialization copies, retry loops).
- Reduce temporary allocation by reusing buffers deliberately, streaming instead of building intermediate collections, and avoiding unnecessary copies. Pooling can reduce allocation but increases resident memory and complexity; use it only when measurement shows it helps.
- Some runtimes optimize short-lived allocations (escape analysis, generational collectors); confirm with profiling rather than assuming.
- Watch throughput/latency tradeoffs: retaining buffers or caches to cut allocations raises memory ceiling and can increase GC promotion if lifetimes grow.

## Tools by ecosystem (examples; verify availability and flags)

These are starting points; verify the tool and version in your environment. Snapshots and heap dumps can pause the process and contain sensitive data; handle them accordingly.

- **Browsers / Node.js:** browser DevTools Memory panel (heap snapshots, allocation timeline, comparison view); Node.js can be inspected via `--inspect` and Chrome DevTools, and supports heap snapshots. Snapshots can be large and expensive; do not run heavy snapshotting in production without permission.
- **Python:** standard-library `tracemalloc` snapshots and statistics for Python allocations; `gc.get_stats()` and `gc.get_objects()` for GC/object inspection (object enumeration can be expensive). Third-party tools exist; verify availability before use.
- **Go:** heap profiles from `runtime/pprof` or `net/http/pprof` inspected with `go tool pprof`; compare `inuse_space`/`inuse_objects` (live memory) against `alloc_space`/`alloc_objects` (allocation churn). `GODEBUG=gctrace=1` emits GC traces (verify against your Go version docs).
- **Java/JVM:** `jcmd <pid> GC.heap_dump <file>` for heap dumps; analyze with JDK tools such as JDK Mission Control or Eclipse MAT; JFR records allocation and GC events; `-Xlog:gc*` shows GC logs (verify syntax for your JDK). Heap dumps are large and pause/slow the process.
- **Linux/OS:** RSS via `ps` or `/proc/<pid>/status`; mapping breakdown via `smaps`/`pmap`; cgroup memory counters for containers. Native allocation tools exist for C/C++/Rust and may require build flags or privileges.
- **.NET/others:** use the runtime's diagnostic tools (for example `dotnet-counters`, `dotnet-dump` if installed). Verify availability.

## GC pauses and tuning

- GC overhead shows up as CPU time, latency spikes, and tail-latency regressions. Separate young-generation pauses from full collections and large-object allocations.
- Bigger heaps are not automatically better: they can delay collection and increase pause lengths; smaller young generations may cause more promotion. Tradeoffs depend on workload and collector.
- First reduce allocation rate and retained set. Only then tune GC settings (collector choice, heap limits, region size) with GC logs and measurements before/after.
- In containers, ensure runtime heap limits align with the cgroup limit while leaving room for off-heap memory, stacks, JIT code, and metadata. An OOM kill can happen even when heap usage seems below its maximum.
- Validate tuning under representative load including burst and steady state, and check p99/p99.9 latency and CPU cost, not only average pause.

## Caches and bounded memory

- Every cache needs a bound: maximum entries, maximum bytes/weight, per-tenant quota, or both, plus an eviction policy (LRU/LFU/TTL or runtime-provided bounded cache).
- Define TTL/invalidation and maximum staleness; bound negative caching and error caching.
- Track hit ratio, size, evictions, and entry lifetime. An unbounded cache keyed by user input, URL, tenant, or request ID is a common leak.
- Avoid keeping whole request/response objects or closures alive longer than necessary; strip large payloads or store compact values.
- A cache is not a fix for memory pressure: adding one can raise resident memory and GC promotion. Measure its effect and keep a ceiling.

## Pitfalls

- Profiling tools themselves inflate memory or pause the process; avoid drawing conclusions from a heavily instrumented run.
- Taking a single snapshot instead of comparing snapshots at equivalent points across load cycles.
- Looking only at managed heap while native/off-heap memory leaks; or vice versa.
- Treating high RSS as a leak without a time trend; treating stable heap as proof that total memory is fine.
- Forgetting common leak sources: growing caches/maps, global registries, event listeners and subscriptions, timers, thread locals, queues, session/token stores, unclosed streams/connections, accumulating logs/history.
- Not testing long enough: slow leaks need repeated load cycles and time.
- Using snapshots/dumps containing user data without privacy approval and secure storage; leaving temporary dumps behind.
- Optimizing peak memory while worsening CPU, latency, or correctness (for example, spilling/logging data or recomputing everything).
