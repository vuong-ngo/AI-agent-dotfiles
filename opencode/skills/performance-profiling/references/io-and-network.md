# I/O and Network Performance

Use this reference when wall-clock latency far exceeds CPU time, threads are blocked on reads/writes/network/syscalls, request traces show most time in dependencies or queues, or throughput saturates before CPU does.

## Locate the wait first

- Build a latency breakdown per request: application CPU vs filesystem vs database vs cache vs DNS vs network vs pool/queue wait vs downstream processing.
- Use existing traces, metrics, and logs first. On Linux, syscall tracing tools such as `strace` or eBPF tooling can reveal call counts, blocking patterns, and syscall latency when permitted and appropriate; check tool availability and overhead.
- Count operations per request, not just total time: number of queries/RPCs, bytes read/written, syscalls, DNS lookups, and round trips. A fast call repeated many times can dominate.
- Check for queueing and saturation: connection pool waits, thread pool queues, event-loop lag, disk queue depth, retransmits, downstream rate limits. Little's Law (concurrency ≈ throughput × latency) helps estimate required pool/concurrency sizes.
- Distinguish three patterns: one slow call, many small serial calls, or queueing under contention. Each needs a different fix.

## Blocking I/O and concurrency

- Blocking I/O ties up a thread while waiting. Increasing threads can improve throughput up to a point, then adds context switching, memory, and contention.
- Async/event-loop models handle many waiting connections cheaply, but one blocking call or CPU-heavy task on the event loop stalls everything. Keep blocking work off the loop and size worker pools from measurement.
- More concurrency does not fix a slow downstream; it can overload it and worsen tail latency. Bound concurrency to protect both sides (semaphores, pools, rate limits) and apply backpressure.
- Unbounded queues convert overload into unbounded memory, latency, and timeout failures. Bound queues and decide rejection or shedding behavior with tests.
- Parallelize independent calls only when downstream capacity allows and when measured p95/p99 improves; fan-out multiplies load on dependencies.

## Batching and coalescing

- Group small independent calls into batch/bulk APIs (batch RPC, bulk query, multi-get) or use set-based database queries to cut round trips and syscall overhead.
- Tradeoff: waiting to accumulate a batch adds latency. Bound maximum wait time and batch size; measure tail latency.
- Batch failure handling is harder: partial failures, retries, and ordering must be defined and tested. Do not turn non-idempotent operations into batches without idempotency handling.
- Keep batches within memory and downstream payload limits. Over-large batches can cause GC pressure, timeouts, or one bad item failing many.

## Connection reuse and pools

- Reuse connections through pools; avoid creating a new client or TLS connection per request. Reusing connections amortizes TCP/TLS handshake and DNS costs.
- Size pools to measured concurrency and downstream capacity, not arbitrarily. Too small causes queueing; too large exhausts the server or memory; serverless instances multiply pool count.
- Monitor pool wait time, active/idle counts, timeouts, and leaked connections. Always return connections on error paths (use scoped helpers or `finally`/defer equivalents).
- Configure idle timeouts, max lifetimes, and health checks to avoid stale connections; preserve keep-alive semantics where supported.
- HTTP/2 or newer protocols can multiplex requests where supported, but check whether the bottleneck is connection setup, head-of-line blocking, or server capacity before changing protocols.

## N+1 calls and chatty interfaces

- Detect N+1 patterns with query logs, APM spans, or call counters: one call per item in a loop (ORM lazy loading, per-item RPC, per-key cache miss, N+1 HTTP fetches).
- Fix with join/aggregate queries, bulk/ID-list fetches, prefetching/DataLoader-style batched loaders, or caching. Denormalization is an option with consistency tradeoffs.
- Batching must preserve filters, ordering, duplicates, pagination, authorization, and error semantics. Test edge cases such as empty lists, missing rows, and partial failures.
- Also watch N+1 at the service layer: one RPC per item to a downstream that has a batch endpoint, or one lock/acquisition per element.

## Serialization and payload size

- Measure serialization/deserialization CPU and bytes on the wire. Avoid converting objects to an intermediate format twice or deep-copying large structures for transport.
- Choose formats based on compatibility and measurements (text JSON vs binary/columnar formats). Do not change wire formats without treating it as an API change with versioning and tests.
- Return only required fields; avoid over-fetching, giant payloads, and recursive object graphs. Stream or paginate large responses instead of buffering them whole.
- Compression trades CPU for bandwidth: enable when payload size and network conditions justify it; respect content negotiation and avoid recompressing already-compressed bodies or tiny payloads. Measure CPU impact under concurrency.
- Do not leak large payloads into logs, traces, or error messages; that costs I/O, memory, and privacy.

## Timeouts, retries, and circuit breaking

- Every network call needs a bounded timeout. Where supported, distinguish connect, read/write, and total deadline timeouts; propagate deadlines across hops and cancel abandoned work.
- Retry only transient, retryable failures on safe/idempotent operations or with idempotency keys. Usually prefer exponential backoff with jitter and a retry cap or budget.
- Retries amplify load during outages and can cause retry storms. Add circuit breakers/load shedding only with clear behavior and tests; do not retry non-idempotent writes blindly.
- Do not shorten timeouts just to make latency metrics look smaller; that converts latency into errors and fallback work. Measure failure rate, fallback behavior, and user impact together.
- Ensure timeouts and cancellations release connections, threads, and buffers.

## Caching semantics and invalidation

- Define exactly what is cached (object, query result, rendered fragment, DNS, connection), the cache key (tenant, user, locale, version, auth context, parameters), and the allowed staleness.
- Every cache needs TTL or explicit invalidation on writes/events, a size bound, and metrics (hit ratio, evictions, size). Handle cache stampedes with single-flight/coalescing or stale-while-revalidate where appropriate.
- Never serve private or user-specific data from a shared/public cache keyed incorrectly. Check authorization and variance headers; test cache keys for collisions.
- Invalidate or version on deploy when response formats change. Test invalidation paths, not just cache hits.
- Cache negative results and failures carefully; unbounded negative caching can hide recovery, while no negative caching can amplify load.
- Caching hides a slow dependency; clarify whether the goal is reduced load or lower latency, and measure hit ratio and downstream load after adding it. Bounded memory applies (see [memory-profiling.md](memory-profiling.md)).

## Filesystem and storage

- Batch small writes, use buffered writes where durability semantics allow, and avoid `fsync` per record unless required. Stream large files instead of loading them fully; clean up temporary files.
- Measure disk latency, throughput, and queue depth; network filesystems add latency and failure modes. Do not assume page cache makes reads free under memory pressure.
- Watch directory scans, tiny random reads, and lock contention on shared files. Keep locks short and avoid holding them during network calls.
- Logging is I/O too: excessive synchronous debug logging on the hot path can dominate latency. Sample or make logging asynchronous with bounded buffers.

## Safety and measurement

- Do not load-test third-party services or shared production infrastructure without explicit permission. Bound concurrency and duration, monitor the target and dependencies, and stop on errors or latency spikes.
- Compare before and after under the same concurrency, data, network distance, and cache state. Record latency percentiles and error rates, not a single request time.
- Localhost or loopback measurements hide network latency, packet loss, TLS handshakes, and proxy behavior; test over representative network paths where possible.
- Check both client and server: the load generator/client may saturate CPU or connection limits before the server does.
- Verify caching and retry changes with tests for correctness, failure injection, and idempotency; clear temporary test data and fixture services afterward.
