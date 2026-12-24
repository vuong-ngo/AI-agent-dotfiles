# Runtime errors

Use this file for startup failures, crashes, exceptions caused by missing configuration or environment, log and error interpretation, type or encoding problems at process boundaries, timezone and locale mismatches, crash loops, and resource limits. For deep application logic defects (wrong results, broken state machines, data corruption), route to the `systematic-debugging` skill. For connection failures, see [network-and-ports](network-and-ports.md); for process startup inside containers, see [containers-and-services](containers-and-services.md).

## Evidence to capture

- Exact command, working directory, environment (development, production, test), and exit code (`echo $?` immediately after a failure on Unix-like shells).
- Complete error message and stack trace, not only the last line.
- Top frames in project code, the triggering request or job, and the timestamp in logs.
- Variable **names** that should be set (never values); recent config, dependency, or deployment changes.
- Whether the failure is deterministic, intermittent, data-dependent, or environment-dependent.

## Reading stack traces

- Python: traceback frames go from oldest to newest; the exception type and message are at the end. Find the deepest frame in project code, then inspect the exception chain (`During handling of...` and `The above exception was the direct cause...`).
- JavaScript/TypeScript: the top frame is where the error was thrown; tool wrappers add frames below. Async stack traces may be split across `await` boundaries. Ignore bundled runtime frames only after locating your source frame (use source maps when built).
- Java/Kotlin: read the exception and `Caused by:` chain; the first project frame after library frames usually locates the call. Compare line numbers with current source, since stale builds shift them.
- Go: panic output includes the panic message, goroutine ID, and stack; find the first frame in your module. Goroutine dumps also reveal deadlocks.
- C/C++/native: signals (`SIGSEGV`, `SIGABRT`) need a debugger or core dump; check for ABI mismatch, stale shared library, or OOM. Treat details as uncertain until reproduced.
- If frames do not match source, the running artifact is stale or from another environment. Rebuild or verify the launched path before debugging logic.

## Logging and verbosity

- Reproduce with verbose or debug logging scoped to the current command (`--verbose`, `LOG_LEVEL=debug`, debug env var), then inspect errors around the failing timestamp.
- Check which setting actually controls level: CLI flag, config file, or environment variable. An ignored `LOG_LEVEL` may mean the logger is configured elsewhere or the variable name differs.
- Note the stream: errors on stderr and normal output on stdout may be separated by a supervisor or CI system.
- Avoid enabling trace logging in production or pasting logs with request headers, tokens, cookies, or personal data.
- Swallowed exceptions often appear as a generic failure with an earlier warning; search logs for the first warning or error, not the final failure message.
- Do not permanently raise log levels or add noisy logs as a fix. Remove temporary instrumentation after diagnosis.

## Null, undefined, and missing values

- Signatures: `NoneType` has no attribute, `undefined is not a function`, `null pointer dereference`, `nil map`, `Caused by: NullPointerException`.
- Identify the value that is null and where it should have been populated: environment variable, config key, database row, API response, optional field, initialization order.
- For configuration-driven values, check missing variable names and defaults before adding fallback values in code.
- Do not mask nulls with broad defaults or optional chaining at the symptom site without understanding whether absence is valid.
- If the null arises from application data flow or business rules, switch to `systematic-debugging`.

## Types and coercion

- Environment variables are strings: `"false"` is truthy in many languages and `"0"` may be truthy or falsy depending on the language. Parse with explicit schema validation or typed config.
- JavaScript/TypeScript: strict equality (`===`), `NaN`, numeric strings, JSON numbers vs strings, `parseInt` without radix concerns, and truthy/falsy traps (`0`, `""`, `[]`, `{}`).
- Python: `bool("false")` is `True`; check `is None` vs falsy; validate with the project's schema tool.
- Numeric boundary issues: integer overflow, float precision for money or IDs, and IDs above JavaScript's safe integer range.
- When an external payload fails type validation, capture the failing field and payload shape (redact sensitive values) and fix the boundary or contract. If internal logic misuses types, use `systematic-debugging`.

## Encoding and locale

- Symptoms: `UnicodeDecodeError`, `UnicodeEncodeError`, mojibake, replacement characters, invalid byte sequence, broken filenames.
- Check locale variables (`LANG`, `LC_ALL`, `LC_CTYPE`) and runtime defaults; containers and minimal images often default to `C`/POSIX locale.
- Prefer explicit UTF-8 at file and network boundaries. Python can run with UTF-8 mode (`PYTHONUTF8=1`) as a diagnostic; do not rely on it as a hidden machine-wide fix.
- Check for BOMs in config or CSV files and CRLF line endings where parsers expect LF.
- Windows defaults may differ by system code page; verify the actual bytes or file encoding before changing parsing code.
- Fix data at the boundary or normalize explicitly; avoid broad transcoding of user files.

## Timezone and date-time handling

- Log timestamps with timezone offset. Compare the failing timestamp across application logs, database logs, and system logs.
- `TZ` changes local rendering; containers usually run UTC. A mismatch between the process, database, and client causes off-by-hours behavior.
- Distinguish naive/local timestamps from UTC or offset-aware timestamps; mixing them shifts results or throws errors.
- Check DST transitions for jobs and date arithmetic; date-only values parsed as midnight local time can shift a day after conversion.
- Do not change system timezone to fix an app bug. Fix conversion at boundaries or configuration for the process, and verify with a fixed `TZ` value plus the user's timezone.

## Async, concurrency, and race errors

- Symptoms: unhandled promise rejections, abandoned futures/tasks, deadlocks, timeouts under load, intermittent "already closed" or "database is locked" errors.
- Check that promises/futures are awaited or returned, that locks are released on error paths, and that concurrent requests do not share mutable state incorrectly.
- Connection pool exhaustion and thread pool exhaustion look like timeouts with idle CPU; inspect pool limits and connection leaks.
- Event loop blocking (long synchronous work in Node or Python async code) causes health check timeouts; verify with timing logs rather than guessing.
- Reproduce timing issues with controlled concurrency or repeated runs, and record whether failure correlates with load.
- If the race is in application state or business logic, use `systematic-debugging` with a repeatable test and controlled initial conditions. Environment-level causes (missing synchronization primitives, undersized limits, external service latency) stay here.

## Missing environment and configuration

- Symptoms: `KeyError` for an environment variable, `undefined` config value, `Could not find required config`, connection to default local service failing.
- Compare `.env.example` or documented required keys with the actual environment. List only variable names:
  - `env | cut -d= -f1 | sort`
  - Check for presence without echoing: `test -n "$VAR" && echo set || echo unset`
- Check the working directory: `.env` loaders often resolve relative to process cwd, not the script location.
- Check precedence: shell environment usually overrides `.env`, which overrides config defaults; some tools differ. Verify the tool's documented behavior.
- Do not print secret values. Do not commit `.env` files. If a secret is missing, ask the user to provide it through their normal secret mechanism.

## Port conflicts and startup failures

- `EADDRINUSE`, `Address already in use`, or `bind: address already in use` means another process owns the port or the bind address is invalid.
- Identify the owner and listening address with commands in [network-and-ports](network-and-ports.md) and [diagnostic-commands](diagnostic-commands.md). Do not kill an unknown process.
- A process that exits silently at startup often logs to a file or is killed by a supervisor; check exit code, signal, and service logs.

## Crash loops

- Collect the exit code or signal and the earliest crash logs, not the restarts. `137` often means SIGKILL (commonly OOM), `143` SIGTERM, `139` SIGSEGV on Unix-like systems.
- Supervisors and orchestrators restart with backoff; too many rapid restarts may hide the original error. Inspect restart count and previous logs.
- Common causes: missing required configuration, unhandled exception during startup, failed dependency health check, port already bound, unwritable data directory, migration state mismatch.
- Do not disable the restart policy to "fix" looping; find and fix the startup failure, or pause restarts with user consent if logs are being overwritten.
- For containers, inspect `docker ps -a`, container exit code, and logs; see [containers-and-services](containers-and-services.md).

## Resource limits

- Open files: "too many open files" (`EMFILE`). Inspect `ulimit -n` for the shell and for the service's supervisor; raise only for the process or session after consent, and fix leaks first.
- Memory: OOM killer kills processes with `SIGKILL` (`137`). Check kernel logs and container memory limits; reduce memory use or adjust limits only with user approval.
- Disk: full disk causes write failures, SQLite errors, log loss, and crashes. Check `df -h` and inodes `df -i`.
- CPU and process limits: cgroup throttling or process/thread limits under containers or systemd cause timeouts and spawn failures; inspect with `systemctl show` or cgroup files if available.
- Timeouts: distinguish startup timeout from request timeout and check whether the process is alive and slow vs exited.

## Routing to systematic-debugging

Switch to `systematic-debugging` when:
- The failure comes from incorrect application logic or data rather than environment or configuration.
- A stack trace points to a logic error in project code that is not caused by missing config, types, locale, or concurrency limits.
- A failing test exposes wrong behavior in code; write or run a focused regression test as part of that workflow.

Stay here when the cause is environment, invocation, configuration presence, encoding, timezone, resource limits, or process supervision.
