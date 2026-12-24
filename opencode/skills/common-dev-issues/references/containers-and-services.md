# Containers and services

Use this file for Docker, Podman, and Compose problems: build failures, cache issues, volume permissions, container DNS, port publishing, logs and exec, healthchecks, orphaned containers, and database migrations run through containers. For host-level port and network diagnosis, see [network-and-ports](network-and-ports.md). For Dockerfile or application compile failures, see [build-and-compile](build-and-compile.md).

## Safety rules

- Never run `docker compose down -v`, `docker system prune -a`, `docker volume prune`, `docker volume rm`, or `podman system prune` without explicit user consent. These delete data or images and can destroy user databases and bind mounts.
- `docker compose down` removes containers and networks, not named volumes by default, but it still stops services. Ask before stopping live or shared services.
- Do not remove unknown containers, images, volumes, or networks just to free a port. Identify ownership first.
- Do not restart a database container with data you have not verified is backed up when diagnosing data-related failures.
- Never commit secrets from `.env`, `docker compose config`, or `docker inspect` output. Redact before quoting.

## Detect the runtime

```sh
docker version
podman version
docker compose version
docker-compose --version    # legacy Compose v1, if installed
podman compose version      # may delegate to docker-compose or compose provider
docker context show
echo "$DOCKER_HOST"
```

- Prefer the project's documented runtime and compose command. Do not assume `docker` exists; Podman uses compatible syntax for many commands.
- Note rootless vs rootful mode and remote contexts; bind mounts, ports, and volumes can differ from what a local rootful setup shows.
- Check whether the daemon or VM is running; connection errors such as "cannot connect to the Docker daemon" are runtime startup issues, not project errors.

## Basic inspection

```sh
docker ps -a
docker compose ps
docker inspect <container>
docker logs --tail 200 -f <container>
docker compose logs -f <service>
docker exec -it <container> sh
docker port <container>
```

- Prefer `docker compose` commands from the project directory so the correct project name and compose files are used. If multiple compose files are used, include the project's documented file flags and env file.
- `docker compose config` validates interpolation and shows the resolved configuration. It may print interpolated secrets, so avoid pasting full output.
- Inspect state and exit code:
  - `docker inspect -f '{{.State.Status}} exited={{.State.ExitCode}} oom={{.State.OOMKilled}}' <container>`
- `docker exec` fails if the image has no shell (distroless or scratch). Use the project's documented debug target or run a separate debugging container only with user consent; do not pull new images without approval.

## Build context and cache

- Build failures often come from the wrong context or missing files.
  - Check `.dockerignore`; without it, large directories (`.git`, `node_modules`, virtualenvs, secrets) inflate context and may leak into the image.
  - Verify the Dockerfile path and context directory in `docker build -f <file> <context>` or Compose `build.context` / `dockerfile`.
- Cache invalidation:
  - `COPY . .` before dependency installation invalidates dependency layers on every source change. Copy manifests/lockfiles and install first, then copy source. Follow the project's existing pattern.
  - A changed build argument or base image tag invalidates cache unexpectedly; inspect build output for cache-hit lines.
  - `--no-cache` is useful to test whether a cached layer is stale, but it is a diagnostic, not a permanent fix. Prefer fixing the Dockerfile layer or build argument.
  - Plain progress output helps read BuildKit logs: `docker build --progress plain ...`; use only when the runtime supports it.
- Compose build args and environment substitution come from `.env` or the shell; check variable presence by name, not value. Missing build args often produce empty values silently.
- Architecture mismatch during container builds (for example building amd64 on arm64 or vice versa) slows builds or fails when base images or binaries lack support. Check with `docker version` and `docker image inspect`.

## Volumes, mounts, and permissions

- Bind mounts map host paths directly; named volumes are managed by the runtime. A database stored in a named volume is not in your project directory.
- Permission denied inside the container usually means the container user's UID/GID differs from the host owner. Inspect:
  - `docker exec <container> id`
  - `ls -ln <host-path>`
- Fix options, in order of preference:
  - Use the image's intended non-root user and adjust host ownership only for the specific project path, with user consent.
  - Run a development service as the host user when the image supports it (`--user "$(id -u):$(id -g)"`), while acknowledging this can break images that expect their own user.
  - Change ownership deliberately; never run `chmod -R 777` or recursive `chown` on home directories or shared paths.
- SELinux on Linux may require `:z` or `:Z` labels on bind mounts. Verify the system's SELinux state before changing labels; `:Z` relabels the content exclusively.
- On Docker Desktop, host file sharing and performance limitations affect bind mounts; check File Sharing settings if paths outside allowed folders appear empty.
- Verify what is actually mounted without dumping secrets:
  - `docker inspect -f '{{json .Mounts}}' <container>` may reveal host paths; review before sharing.

## Container DNS and port publishing

- Container names and Compose service names resolve via DNS on user-defined networks (including the default Compose network). The default `bridge` network on Docker does not provide automatic service-name DNS without links or explicit network setup.
- Inside a container, `localhost` refers to that container only. Use the service name and container port for sibling services.
- `host.docker.internal` resolves on Docker Desktop and via Podman's `host.containers.internal`; on Linux Docker, add `--add-host=host.docker.internal:host-gateway` or Compose `extra_hosts`.
- Test DNS from inside the failing container: `docker exec <container> getent hosts <service>`; inspect `/etc/resolv.conf`.
- Port publishing: `-p 127.0.0.1:8080:80` exposes only on host loopback; `-p 8080:80` binds all host interfaces. Prefer loopback in development. Container-to-container traffic uses the internal port, not the published host port.
- "Port is already allocated" on `up`: find the host process or existing container using the port. Do not remove unrelated containers; stop the specific owner after confirming with the user. See [network-and-ports](network-and-ports.md).

## Logs, shell, and healthchecks

- Logs of stopped containers remain available with `docker logs <container>` until the container is removed. For Compose, `docker compose logs <service>`.
- Crash loops: inspect restart count, exit code, OOMKilled flag, and logs from the start of the failure, not only the latest restart.
- Health status: `docker inspect --format '{{json .State.Health}}' <container>`. Healthcheck commands run **inside** the container; tools like `curl` or `wget` may be absent, and `localhost` means the container itself.
- Compose readiness ordering: `depends_on` with `condition: service_healthy` waits for health. Check that the healthcheck interval, retries, and start period match how long the dependency actually takes to start.
- A healthcheck that fails only under load or after deploy may be a resource limit, timeout, or bound address problem; check exit code and health log output.
- `docker exec` command not found: use the binary paths present in the image, or the project's documented tooling. Do not install packages into a running container as a durable fix.

## Orphaned and stale containers

- List project containers: `docker compose ps -a` and `docker ps -a --filter label=com.docker.compose.project=<project>`.
- Stale containers can hold published ports or volumes and confuse traffic. Confirm they belong to the user's compose project before proposing removal.
- Removing a stopped container (`docker container rm <id>`) leaves named volumes and bind-mounted data intact, but still requires clear identification and user consent.
- `docker compose up --remove-orphans` removes containers for services not defined in the current compose file. It can remove containers from another compose file or an older project layout; explain the effect before using it.
- Prefer `docker compose down` only for the user's project and only with consent. Never escalate cleanup to system-wide prune commands or volume deletion.

## Database migrations in containers

1. Confirm which database instance and environment the container points to (container service name, host, database name). Do not run migrations against a shared or production database as a diagnostic.
2. Ensure the database is healthy first (`docker compose ps`, health status, and a simple connection test with the project's client).
3. Back up data before destructive or irreversible migrations, or ask the user to confirm a recent backup exists.
4. Run the project's documented migration command, typically one-off:
   - `docker compose run --rm <service> <migration-command>`
   - or `docker exec <running-container> <migration-command>`
   - Compose `run` does not publish service ports by default unless configured.
5. Run migrations from one process, not from every replica at startup. Check whether the compose configuration and entrypoint already handle migrations before running manually; avoid running twice.
6. Verify migration status with the project's status command, then start or restart the application only after the database is ready.
7. If a migration failed halfway, capture the exact migration ID and error. Do not edit migration version tables or drop the database without explicit user direction.

## Local services and verification

- For non-container supervisors (systemd user or system services, launchd, Windows services), check status and recent logs rather than killing processes blindly: `systemctl status <unit>`, `journalctl -u <unit> -n 100 --no-pager`.
- After any fix, re-run the original command and an adjacent check:
  - `docker compose ps` shows expected services healthy/running.
  - `docker compose logs --tail 100 <service>` shows no new startup errors.
  - A direct health request or database query succeeds from the expected network location.
- Report the cause, changes made (files or compose overrides), verification, and whether data, volumes, or live services were touched (ideally they were not).
