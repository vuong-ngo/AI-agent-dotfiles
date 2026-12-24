# Build and compile

Use this file when dependencies are installed but compilation, bundling, type checking, or packaging fails, or when output is stale or differs between local and CI. For install and dependency resolution failures, see [environment-and-deps](environment-and-deps.md). For runtime failures after a successful build, see [runtime-errors](runtime-errors.md).

## Evidence to capture

- Exact build command, working directory, and target or profile (for example debug vs release, `NODE_ENV`, `--configuration`).
- Toolchain versions: compiler, bundler, package manager, runtime version.
- Full output saved to a file or pasted with the first error intact. Do not summarize away the first error.
- Recent changes: `git status --short`, diffs in build config, manifest, lockfile, tsconfig, env files (names only), CI configuration.
- Whether the build previously worked, and what changed since (dependency update, toolchain upgrade, new file, OS, cache).

## First error vs cascade

- Compilers, linkers, and type checkers often emit one root error followed by dozens of secondary errors. Fix the first error first, then rebuild before chasing later messages.
- Distinguish errors from warnings and notes. Warnings about deprecated flags often explain a later failure.
- Look for the first "caused by", "root", or "originating from" line in wrappers and monorepo task runners.
- Do not apply broad suppressions (disable lint, `skipLibCheck`, ignore all errors, `--no-verify`) to hide a root failure.
- If output is truncated by a tool wrapper, rerun with verbose or plain output (`--verbose`, `--debug`, `--progress plain`) and capture to a file. Only use flags the project's tool documents.

## Stale caches and incremental builds

- Symptoms: fix did not take effect, deleted code still referenced, old types or assets served, only clean builds succeed.
- Likely locations are project build output and tool caches (`dist/`, `build/`, `target/`, `.next/`, `.nuxt/`, `.cache/`, `coverage/`, and language-specific object or bytecode caches).
- Inspect timestamps and clock skew first; a file with a future timestamp can confuse incremental compilers. Check with `date` and `ls -l` rather than changing system time.
- Prefer the project's documented clean or rebuild command, or remove only the specific build output directory inside the project after confirming with the user.
- Nested or duplicated build systems (an old compiled artifact committed in source, or two `tsconfig` files) can shadow the intended source; verify resolution and exclude rules.
- Watch for stale background processes serving earlier output; see [runtime-errors](runtime-errors.md).

## Generated files

- Many builds depend on generated code: protobuf/gRPC, GraphQL types, Prisma client, OpenAPI clients, parser tables, asset manifests, migration snapshots.
- Check whether generated files are ignored or committed. Missing generated files after a clean checkout usually mean a generation step was skipped.
- Run the project's generator command before the build; do not hand-edit generated output.
- If codegen produced stale output after a schema change, regenerate; if the generator itself fails, treat its first error as the root error.
- Confirm the generator version matches the manifest or lockfile; mismatches produce noisy diffs or incompatible APIs.

## Missing types and declarations

- TypeScript: `Cannot find module` or missing declarations often come from `tsconfig.json` `include`, `paths`, `baseUrl`, or missing `@types/*` packages. Check module resolution from the file that fails, and whether generated types exist.
- Use `tsc --noEmit` or the project's typecheck script. `--traceResolution` is useful for a single unresolved import but produces very long output; capture to a file.
- Do not fix missing type packages by setting `skipLibCheck` or `any` everywhere. It hides incompatibilities and leaves runtime failures.
- Python: missing stubs (`.pyi`) or untyped packages are typing-tool issues, not runtime `ModuleNotFoundError`. Check the interpreter used by the type checker (`.venv/bin/python`) and `py.typed` markers.
- Java/Kotlin and Go: annotation processors and codegen must run before compilation; missing symbol errors can stem from stale generated sources or wrong classpath/module cache.

## Include and link paths

- Compilers resolve includes relative to the working directory, source file, and configured search paths. Builds that work in an IDE but fail in the shell usually differ in working directory or flags.
- C/C++: inspect `-I`, `-L`, `-l`, `-isystem`, and `pkg-config` output. Missing shared libraries at **runtime** are loader issues: check `ldd <binary>` on Linux, `otool -L <binary>` on macOS, and reflect on `LD_LIBRARY_PATH`/`DYLD_LIBRARY_PATH`.
- Rust: link failures may come from missing system libraries or stale build scripts; inspect `RUSTFLAGS` and `cargo tree`.
- Java: classpath and module path entries, wrong JDK version, or stale build output in `target/` or `build/`.
- Paths containing spaces or non-ASCII characters break poorly quoted build scripts; test with a simple path only as a diagnostic.
- Cross-check whether an environment variable adds flags to the build; names like `CFLAGS`, `CXXFLAGS`, `LDFLAGS`, `NODE_OPTIONS`, `RUSTFLAGS`, `GOFLAGS` can alter behavior outside the repository.

## Memory and disk during builds

- Exit code `137` on Linux usually means `SIGKILL`, often the OOM killer. Check kernel logs (`dmesg | tail` or `journalctl -k | grep -i -E 'oom|killed process'` if permitted).
- Node: V8 heap exhaustion (`JavaScript heap out of memory`) can be adjusted per command with `NODE_OPTIONS=--max-old-space-size=<MB>` only if the machine has memory; prefer reducing concurrency or fixing runaway code.
- Reduce build parallelism when memory-bound (for example `make -j2`, Gradle workers, Cargo jobs); use only flags the tool supports.
- Check disk and inode exhaustion: `df -h` and `df -i` on the build volume and temporary directory. Full `/tmp` or tmpfs breaks compilers and packagers in non-obvious ways.
- Clean only build artifacts in the project, with user consent, to reclaim space. Never delete shared caches or other projects to make room.
- Container builds need memory and disk on the container runtime host or VM; a container may see limits different from the host.

## Cross-compilation and architecture

- Symptoms: `Exec format error`, wrong CPU instructions, linker architecture mismatch, native module built for another platform.
- Check host architecture (`uname -m`), binary architecture (`file <binary>`), and target value in build config.
- On macOS arm64, tools running under Rosetta or x64 shells produce x64 artifacts. Verify the shell and runtime architecture with `uname -m` and runtime-specific output.
- Container builds may default to the host platform or a different target; specify the intended platform explicitly in the build command or config when required.
- Linux libc differences (glibc vs musl, such as Alpine) break prebuilt native binaries; use a matching base image or build from source with the needed toolchain on the target.
- Do not "fix" cross-compilation errors by copying host binaries into a different architecture environment.

## Configuration and environment variance

- Builds read configuration from files, environment variables, profiles, and CLI flags. Precedence differs by tool; check the project's documented order.
- `.env` files may load only from the working directory or only in development mode. Missing `.env` usually shows up as missing variable warnings or `undefined` values, not always as an error.
- Frontend bundlers inline public variables at build time; changing them at runtime has no effect until rebuild. Secret variables must never be exposed to client bundles.
- Case-sensitive imports fail on Linux when developed on macOS or Windows. Check filename casing and filesystem case sensitivity.
- Line endings (CRLF vs LF) can break shell scripts, config parsers, or tests. Check `.gitattributes` and editor settings; normalize only files the project expects normalized.
- Locale and encoding can affect compiler messages and file parsing; see [runtime-errors](runtime-errors.md).

## CI vs local differences

- CI usually starts from a clean checkout with pinned tool versions and no ignored local files. Compare:
  - Runtime and tool versions (version files, CI image, package manager version).
  - Lockfile drift; CI uses frozen lockfile installs.
  - Missing ignored files such as generated source or local config, and environment variables or secrets set only in CI.
  - OS differences: case-sensitive filesystem, available system libraries, shell, path separators.
  - Cache state: CI caches may be empty or stale. A failure that disappears when the cache is cleared points to caching keys or outputs.
- Read CI logs from the first failing step, not only the final error. Reproduce locally with the same command and environment when possible, or in the same container image if available.
- Do not add `continue-on-error` or loosen checks to make CI green; fix the cause or report the environment mismatch.

## Safe clean steps

1. Identify the exact artifact directory or cache belonging to this project.
2. Confirm it is generated output, not source, user data, or a directory containing untracked work (`git status --short --ignored` helps).
3. Ask the user before deleting anything outside a documented build output directory. Never run `git clean -fdx` or delete parent directories.
4. Prefer the project's clean script or rebuild from the build tool if one exists.
5. Delete the narrowest path only, then rerun the original build.

## Verification

- Re-run the original failing build command to success.
- Run an adjacent check: type check, lint, package output inspection (`file`, execute the built binary, start the server briefly), or a smoke test of the produced artifact.
- Confirm the fix does not depend on a hidden cache: if practical, clean the specific artifact directory once and rebuild.
- Report the root error, the change, the verification commands and outcomes, and any environment difference that remains (for example, a CI-only failure that could not be reproduced locally).
