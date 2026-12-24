# Network and ports

Use this file for port conflicts, connection refused, DNS failures, proxy or TLS issues, CORS errors, timeouts, and health check failures. For container-specific networking and service layout, see [containers-and-services](containers-and-services.md). For process, socket, and network commands across operating systems, see [diagnostic-commands](diagnostic-commands.md).

## Safety and evidence

- Do not expose services publicly or bind to `0.0.0.0` unless the user needs external access. Prefer `127.0.0.1` for local development.
- Do not disable TLS verification (`curl -k`, `rejectUnauthorized: false`, `verify=False`) as a permanent fix or in shared configuration. Use it only as a temporary local diagnostic and state the risk.
- Do not change firewall rules, proxies, or hosts files without explaining the change and getting consent.
- Capture: client command and error, target scheme/host/port/path, server listening address and process, whether both sides run on the same host or in containers, and recent changes to config or environment.
- Redact authorization headers, cookies, query tokens, proxy credentials, and private keys from commands and output.

## Port in use

Inspect who is listening before stopping anything:

```sh
ss -ltnp 'sport = :3000'          # Linux, newer iproute2
lsof -nP -iTCP:3000 -sTCP:LISTEN  # Linux and macOS
netstat -tulpn                    # Linux with net-tools installed
```

- `ss -ltnp` may omit process names for sockets owned by other users unless run with sufficient privilege; do not escalate without a reason.
- Windows PowerShell: `Get-NetTCPConnection -LocalPort 3000 -State Listen`, or `netstat -ano | findstr :3000` and `tasklist /FI "PID eq <pid>"`.
- Confirm the PID belongs to the expected service with `ps -p <pid> -o pid,user,args` before signaling it. Never kill an unknown process.
- Stop a service through its supervisor or gracefully rather than `kill -9` unless it is unresponsive and the user agrees.
- Choose another port through the project's documented env variable or config for a local workaround; do not edit hard-coded ports across the codebase.
- Servers that bind IPv6 `::` and IPv4 separately can produce misleading `EADDRINUSE` or connection failures; check the actual listening address family.

## Bind addresses and hostnames

- `127.0.0.1` accepts connections only from the same network namespace; `0.0.0.0` all IPv4 interfaces; `::` IPv6 (often dual-stack depending on OS settings).
- `localhost` may resolve to `::1` first while the server listens only on `127.0.0.1`. Test with an explicit address (`curl http://127.0.0.1:<port>`) to isolate the issue.
- Inside a container, `localhost` is the container itself, not the host or sibling containers.
- Container-to-host access:
  - Docker Desktop and Podman Desktop commonly expose `host.docker.internal` (Podman also `host.containers.internal`).
  - On Linux, Docker requires `--add-host=host.docker.internal:host-gateway` or the equivalent Compose `extra_hosts` entry.
- Host-to-container access uses the **published host port**, not the container port; container-to-container uses the service name and the container's internal port on a shared user-defined network. See [containers-and-services](containers-and-services.md).
- Do not use a hard-coded external IP or `0.0.0.0` in client config to reach local services.

## DNS and hosts

```sh
getent hosts api.internal         # Linux
dscacheutil -q host -a name api.internal  # macOS
nslookup api.internal             # cross-platform fallback; dig if installed
```

- Windows PowerShell: `Resolve-DnsName api.internal`.
- Check for typos, trailing dots, and whether the client uses a search domain or a fully qualified name.
- Inspect local overrides: `/etc/hosts` on Unix-like systems, `C:\Windows\System32\drivers\etc\hosts` on Windows.
- VPN split-DNS can resolve internal names in a browser or host shell but not in a container or service; test from the same network namespace as the failing client.
- For container DNS failures, inspect `/etc/resolv.conf` inside the container and test with `getent hosts <service>` in the container.
- For a single HTTP test against a known IP without changing hosts, `curl --resolve host:port:ip URL` overrides resolution for that request only.

## Proxy and no_proxy

- Show proxy variable names and redacted values carefully; proxy URLs often embed credentials. Check only names first:
  - `env | cut -d= -f1 | grep -i proxy`
  - `env | grep -i '^no_proxy='` is usually safe, but review before printing.
- Both uppercase and lowercase variants exist (`HTTP_PROXY`/`http_proxy`, `HTTPS_PROXY`/`https_proxy`, `NO_PROXY`/`no_proxy`). Different tools honor different casings.
- Ensure `NO_PROXY` includes `localhost`, `127.0.0.1`, `::1`, and internal hostnames that must not go through the proxy.
- Bypass the proxy for one local command: `curl --noproxy '*' http://127.0.0.1:<port>/health`.
- Check per-tool proxy config: `git config --get http.proxy`, npm/pip/container runtime config. A stale shell proxy or per-tool config causes tool-specific failures.
- Do not export or persist proxy variables without telling the user what changed and how to unset them.

## TLS and certificates

- Symptoms: `SSL certificate problem`, `self-signed certificate`, `unable to get local issuer certificate`, hostname mismatch, expired certificate, `SSL_ERROR`.
- Inspect the connection and chain:

```sh
openssl s_client -connect example.internal:443 -servername example.internal </dev/null
curl -vI https://example.internal/
```

- Check the system clock (`date -u`). Large skew makes valid certificates appear expired or not yet valid.
- For a local development CA or self-signed certificate, trust it through the specific tool's supported CA variable or the OS trust store, scoped to the project if possible. Never commit private keys or disable verification for all users.
- Check certificate hostname/SAN coverage against the hostname actually used by the client, including SNI virtual hosts.
- Verify whether TLS terminates at a proxy or load balancer; a certificate error from the proxy differs from the backend certificate.

## Firewalls and network reachability

- First determine scope: same-host works but remote fails, or everything fails. Test with `curl` from the same host and from the client location when available.
- Firewall checks are read-only first: `ufw status` (may require privilege), `firewall-cmd --state`, `nft list ruleset`, or Windows Defender Firewall status.
- Cloud security groups, network policies, and corporate firewalls are outside local config. Report suspected rules; do not modify them without explicit authorization.
- A service bound to `127.0.0.1` is unreachable from another machine even when the firewall allows the port.

## CORS

- CORS is enforced by browsers, not by `curl`. If `curl` succeeds but the browser fails with a CORS message, the server must allow the page's origin.
- Inspect the browser error, request `Origin` header, and the preflight `OPTIONS` response (`Access-Control-Allow-Origin`, `-Methods`, `-Headers`, `-Credentials`).
- Fix server CORS configuration with an explicit allowlist of origins. Avoid reflecting arbitrary origins or combining wildcard origin with credentials.
- Distinguish CORS from TLS, proxy, DNS, and mixed-content errors (HTTPS page calling HTTP API).

## Timeouts and health checks

- Distinguish connection timeout (unreachable or dropped packets), connect refusal (host reachable, nothing listening), read timeout (connected, server slow), and DNS timeout.
- Measure phases with curl:

```sh
curl -sv -o /dev/null -w 'code=%{http_code} connect=%{time_connect} total=%{time_total}\n' \
  --connect-timeout 5 --max-time 15 http://127.0.0.1:8080/health
```

- Check proxy read timeouts, reverse proxy limits, and client timeouts separately from server processing time.
- Health check fails inside a container while host curl succeeds: verify the check binary exists, uses the correct bind address and port, and targets the right container or service name.
- Distinguish liveness (process alive) from readiness (dependencies ready); a dependency still starting is not fixed by restarting the application.
- Do not raise timeouts permanently to mask a deadlock or slow query; note the timing and investigate the cause.

## curl diagnostics

- `curl -v URL` shows request and response headers plus connection details; `-s` silences the progress meter.
- `curl -I URL` sends `HEAD`; some endpoints reject it, so use `curl -s -D - -o /dev/null URL` to inspect headers with `GET`.
- `curl -w` timing format is useful for latencies; keep secrets out of URLs and headers when sharing output.
- Exit codes narrow the layer: `6` name resolution, `7` failed to connect, `28` timeout, `35` TLS handshake, `56` connection reset/empty reply, `60` certificate verification.
- For connection testing without HTTP, use `nc -vz host port` if available, or `curl -v --connect-timeout 3 telnet://host:port` as a fallback.
- Avoid posting commands containing tokens; redact header values before quoting output.

## Verification and exposure review

1. Re-run the original failing client command.
2. Run an adjacent check: `curl` the health endpoint, resolve the DNS name from the failing namespace, or inspect the listening socket.
3. Confirm the service is bound only where intended (usually `127.0.0.1` for dev) and no firewall or proxy change widened access.
4. Report the root cause, exact config or command change, verification results, and any remaining external dependency (DNS, proxy, corporate firewall) that could not be verified locally.
