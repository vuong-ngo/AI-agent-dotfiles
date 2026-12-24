---
name: common-dev-issues
description: Diagnose common development-environment and workflow problems in setup, dependencies, builds, runtime failures, networking and ports, containers and services, and Git recovery or conflicts, rather than application logic bugs.
---

# Common development issues

Use this skill when a project fails for environment, tooling, configuration, or workflow reasons: installation and dependencies, compilation, startup and runtime configuration, networking and ports, containers and local services, or Git recovery and conflicts.

Do not use this skill for application logic bugs, incorrect data flow, or failing tests that point at code behavior. Route those to the `systematic-debugging` skill. Use `test-workflow` to select or run the project's test suite.

## Safety rules

- Never print secrets, tokens, private keys, cookies, or full environment values. Show variable names and redact values.
- Never run destructive Git commands (`reset --hard`, `clean -fd`, `clean -fdx`, force-push) unless the user explicitly requests them and you explain the impact first.
- Never delete volumes, bind-mounted data, user files, lockfiles, or `.env` files. Do not run `docker compose down -v`, `docker system prune -a`, or `docker volume rm` without explicit consent.
- Preserve user work: prefer branches, stashes, worktrees, backups, and reversible edits over cleanup or resets.
- Ask before restarting, stopping, migrating, or reconfiguring live or shared services and databases.
- Keep fixes smallest and reversible. Prefer configuration changes for the current session over machine-wide edits.
- Do not perform network actions or install tools without need and consent. Do not disable TLS verification as a persistent fix.
- Avoid exposing local services publicly; bind to `127.0.0.1` unless remote access is required.

## Workflow

1. **Capture minimal evidence.** Record OS, architecture, shell, relevant tool versions, the exact command, working directory, full error text, and recent changes (`git status --short`, lockfile/config diffs). Note environment variable names only, never secret values.
2. **Reproduce safely.** Run the original failing command with the smallest input, ideally in the same shell and directory. Capture full output to a file when it is long, then inspect the first error. If it cannot be reproduced, state the gap instead of guessing.
3. **Classify by layer.** Use the routing table below. Confirm the layer with one cheap check (version, exit code, listening socket, container state, Git status) before editing.
4. **Apply the smallest reversible fix.** Change one thing at a time: a config value, a lockfile-consistent install, a port, a path, a Git branch operation. Do not rewrite unrelated files.
5. **Verify.** Repeat the original failing command, then run an adjacent check such as import, build, health check, type check, or smoke test. Confirm no new warnings or unintended diffs appeared.
6. **Report.** State the cause, what changed (files, commands), verification results, and remaining uncertainty. If evidence is incomplete, list the next diagnostic step.

## Routing table by symptom

| Symptom | Likely layer | First check | Reference |
| --- | --- | --- | --- |
| `command not found`, wrong runtime version, `PATH` confusion | Environment | `command -v tool`, version files, shell init | [environment-and-deps](references/environment-and-deps.md) |
| Install fails, lockfile conflict, peer dependency error, native module build | Dependencies | Manifest vs lockfile, package manager, compiler headers | [environment-and-deps](references/environment-and-deps.md) |
| Permission denied on install or cache, proxy or certificate errors during fetch | Dependencies | Ownership, prefix, proxy variables, CA trust | [environment-and-deps](references/environment-and-deps.md) |
| Compile or link error, missing declarations, stale build output | Build | First error, include or link path, build cache | [build-and-compile](references/build-and-compile.md) |
| Build runs out of memory or disk, works locally but fails in CI | Build | Exit code, disk and memory, clean checkout differences | [build-and-compile](references/build-and-compile.md) |
| Stack trace, startup crash, missing config variable, crash loop | Runtime | First project frame, env names, exit code, logs | [runtime-errors](references/runtime-errors.md) |
| Wrong types, encoding or locale errors, timezone mismatch, race conditions | Runtime | Input coercion, `LANG`/`TZ`, repeatability | [runtime-errors](references/runtime-errors.md) |
| `EADDRINUSE`, connection refused, `localhost` vs container host | Network | Listening address and PID, bind host | [network-and-ports](references/network-and-ports.md) |
| DNS failure, proxy bypass, TLS or certificate error, CORS, timeout | Network | DNS resolution, `no_proxy`, certificate chain, preflight | [network-and-ports](references/network-and-ports.md) |
| Container build fails, volume permission denied, service DNS fails | Containers | Build context, mount ownership, compose network | [containers-and-services](references/containers-and-services.md) |
| Container exits, fails healthcheck, port conflict, migration error | Containers | Exit code, logs, health state, DB readiness | [containers-and-services](references/containers-and-services.md) |
| Merge or rebase conflict, wrong branch state, lost commit or branch | Git | `git status`, `git log`, `git reflog` | [git-workflow](references/git-workflow.md) |
| Undo last commit, find regression with bisect, ignored files | Git | Staged vs unstaged diff, clean tree before bisect | [git-workflow](references/git-workflow.md) |
| Need OS-specific commands or the usual tool is missing | Diagnostics | Available commands and fallbacks | [diagnostic-commands](references/diagnostic-commands.md) |
| Wrong results, data corruption, failing test exposing logic bug | Application logic | Reproduce and trace earliest incorrect value | `systematic-debugging` skill |

## Reference files

- [Environment and dependencies](references/environment-and-deps.md): runtimes, version managers, virtual environments, lockfiles, peer dependencies, native toolchains, permissions, proxy and certificate issues, safe clean installs.
- [Build and compile](references/build-and-compile.md): first error vs cascade, stale caches, generated files, declarations, include and link paths, resources, cross-compilation, configuration variance, CI differences, safe clean steps.
- [Runtime errors](references/runtime-errors.md): stack traces, logging, null and type issues, encoding, timezone, async errors, missing config, crash loops, limits, and routing logic bugs.
- [Network and ports](references/network-and-ports.md): port ownership, bind addresses, container hostnames, DNS, proxies, TLS, firewalls, CORS, timeouts, health checks, `curl` diagnostics.
- [Containers and services](references/containers-and-services.md): Docker, Podman, Compose, build cache, volumes, container DNS, logs and exec, healthchecks, orphaned containers, migrations.
- [Git workflow](references/git-workflow.md): status and diff inspection, stashes, worktrees, conflict markers, safe aborts, reflog recovery, bisect, safe undo, ignored files.
- [Diagnostic commands](references/diagnostic-commands.md): cross-platform tables for environment, processes, ports, disk, network, logs, and Git, with fallbacks for missing tools.

## Boundaries

- **Application logic bugs:** wrong output, off-by-one errors, bad state transitions, broken business rules. Switch to `systematic-debugging`.
- **Failing tests:** if the failure depends on code behavior or data flow, use `systematic-debugging`; if it depends on setup, tooling, environment, or how tests are invoked, stay here.
- **Planning or feature design:** use `implementation-plan`.
- **Reviewing uncommitted changes:** use `read-only-review`.
- **Library or version-specific behavior:** use `docs-research` or Context7 before asserting flags, versions, or defaults.
