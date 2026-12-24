# Diagnostic commands

Use this file as a lookup for read-only diagnostic commands across Linux, macOS, and Windows (PowerShell unless noted). Start with the tools known to exist in the environment; if a command is missing, use the fallback rather than installing packages.

## Missing tools and safety

- Common tools that may be absent: `ss`, `ip`, `lsof`, `netstat`, `nc`, `dig`, `curl`, `rg`, `jq`, `fuser`. Minimal containers and Alpine/BusyBox images often omit most of them.
- Check availability with `command -v <tool>` (Unix) or `Get-Command <tool>` (PowerShell) before relying on a command.
- Do not install packages, pull images, or enable network services just to run diagnostics without user consent.
- Redact credentials, tokens, cookies, proxy URLs with passwords, and personal data from command output before quoting it.
- Read-only inspection first. Process signals, service restarts, and file changes require confirming ownership and intent.

## Environment and versions

| Purpose | Linux | macOS | Windows (PowerShell) | Notes |
| --- | --- | --- | --- | --- |
| OS and kernel | `uname -a` | `uname -a`, `sw_vers` | `[System.Environment]::OSVersion.VersionString` | `ver` in cmd.exe |
| Shell | `echo "$SHELL"` | `echo "$SHELL"` | `$PSVersionTable.PSVersion` | Bash/Zsh vs PowerShell syntax differ |
| Locate tool | `command -v tool`, `which -a tool` | same | `Get-Command tool` | cmd: `where tool` |
| Tool version | `tool --version` | same | `tool --version` | Some tools use `-v` or `version` subcommand |
| PATH entries | `echo "$PATH" \| tr ':' '\n'` | same | `$env:PATH -split [IO.Path]::PathSeparator` | Look for duplicate or missing entries |
| Env variable names | `env \| cut -d= -f1` | same | `Get-ChildItem Env: \| Select-Object -ExpandProperty Name` | Never print secret values |
| Single variable presence | `test -n "$VAR" && echo set \|\| echo unset` | same | `[bool]$env:VAR` | Avoid echoing values |
| Architecture | `uname -m` | `uname -m` | `$env:PROCESSOR_ARCHITECTURE` | Also check binary with `file` |
| Clock (UTC) | `date -u` | `date -u` | `Get-Date -AsUTC` (newer PowerShell) or `w32tm /query /status` | Large skew breaks TLS and caches |
| Limits | `ulimit -a` | `ulimit -a` | `Get-Process` handle counts | Windows has no direct `ulimit` equivalent |

## Processes and services

| Purpose | Linux | macOS | Windows (PowerShell) |
| --- | --- | --- | --- |
| List processes | `ps aux` or `ps -ef` | `ps aux` | `Get-Process` (cmd: `tasklist`) |
| Find by name | `pgrep -af name` | `pgrep -fl name` | `Get-Process -Name name` |
| Inspect PID | `ps -p <pid> -o pid,user,args` | same | `Get-Process -Id <pid>` / `Get-CimInstance Win32_Process -Filter "ProcessId=<pid>"` |
| Stop process gracefully | `kill <pid>` | `kill <pid>` | `Stop-Process -Id <pid>` (cmd: `taskkill /PID <pid>`) |
| Service status | `systemctl status <unit>` | `launchctl list \| grep <label>` | `Get-Service <name>` |
| Service logs | `journalctl -u <unit> -n 100 --no-pager` | `log show --last 5m` | `Get-WinEvent -LogName Application -MaxEvents 50` |

- Verify the PID belongs to the expected command before signaling it. `kill -9`, `taskkill /F`, and `Stop-Process -Force` skip graceful shutdown; avoid them unless necessary and agreed.

## Ports and sockets

| Purpose | Linux | macOS | Windows (PowerShell) |
| --- | --- | --- | --- |
| Listening TCP sockets | `ss -ltnp` (fallback `netstat -tulpn`, `lsof -nP -iTCP -sTCP:LISTEN`) | `lsof -nP -iTCP -sTCP:LISTEN` | `Get-NetTCPConnection -State Listen` (cmd: `netstat -ano`) |
| Specific port | `ss -ltnp 'sport = :3000'` | `lsof -nP -iTCP:3000 -sTCP:LISTEN` | `Get-NetTCPConnection -LocalPort 3000 -State Listen` |
| Kill by port | `fuser 3000/tcp` (may be absent) | `lsof -ti tcp:3000` | `Get-NetTCPConnection -LocalPort 3000` then inspect PID |
| UDP sockets | `ss -lunp` | `lsof -nP -iUDP` | `Get-NetUDPEndpoint` |
| Map PID to name | `ps -p <pid> -o args` | `ps -p <pid> -o command` | `Get-Process -Id <pid>` (cmd: `tasklist /FI "PID eq <pid>"`) |
| Test TCP connect | `nc -vz 127.0.0.1 3000` or `timeout 3 bash -c '</dev/tcp/127.0.0.1/3000'` | `nc -vz 127.0.0.1 3000` | `Test-NetConnection 127.0.0.1 -Port 3000` |

- Without `ss` or `netstat`, `/proc/net/tcp` on Linux lists sockets in hex, but mapping inode to process needs extra steps; prefer `lsof` or host-level inspection.
- In containers, run checks from the same container or from the host depending on the layer; `localhost` differs between them.

## Disk, memory, and file system

| Purpose | Linux | macOS | Windows (PowerShell) |
| --- | --- | --- | --- |
| Disk space | `df -h` | `df -h` | `Get-PSDrive -PSProvider FileSystem` |
| Inode usage | `df -i` | `df -i` | Not applicable in the same form |
| Directory size | `du -sh <dir>` | `du -sh <dir>` | `Get-ChildItem <dir> -Recurse \| Measure-Object Length -Sum` |
| Memory | `free -h` | `vm_stat`, `top -l 1 -s 0 \| head` | `Get-CimInstance Win32_OperatingSystem \| Select-Object FreePhysicalMemory,TotalVisibleMemorySize` |
| CPU count | `nproc` | `sysctl -n hw.ncpu` | `$env:NUMBER_OF_PROCESSORS` |
| Mount options | `findmnt -T <path>` | `mount` | `Get-Volume` |
| Kernel OOM evidence | `dmesg \| tail`, `journalctl -k \| grep -i -E 'oom\|killed process'` | Console.app / `log show` | Event Viewer (System) |
| File details | `ls -l`, `ls -ln` | same | `Get-Item <path>` |

- `du` over a large directory can be slow. Target the project build output or cache directory specifically.
- Reading kernel logs may require privilege; if unavailable, report that OOM evidence could not be verified.

## Network and DNS

| Purpose | Linux | macOS | Windows (PowerShell) |
| --- | --- | --- | --- |
| IP addresses | `ip addr` (fallback `ifconfig`) | `ifconfig` | `Get-NetIPAddress` |
| Routes | `ip route` | `netstat -rn` | `Get-NetRoute` (cmd: `route print`) |
| DNS lookup | `getent hosts <host>`, `dig +short <host>` | `dscacheutil -q host -a name <host>`, `dig +short <host>` | `Resolve-DnsName <host>` |
| DNS fallback | `nslookup <host>` | `nslookup <host>` | `nslookup <host>` |
| HTTP status and timing | `curl -sv -o /dev/null -w '%{http_code} %{time_total}\n' <url>` | same | `Invoke-WebRequest -Uri <url> -Method Head` |
| TLS handshake | `openssl s_client -connect <host>:443 -servername <host> </dev/null` | same | `Test-NetConnection <host> -Port 443` |
| Proxy variable names | `env \| cut -d= -f1 \| grep -i proxy` | same | `Get-ChildItem Env: \| Where-Object Name -match 'proxy'` |
| Static headers with GET | `curl -s -D - -o /dev/null <url>` | same | `Invoke-WebRequest -Uri <url> -Method Get` |

- `curl` may not exist on Windows PowerShell as the native binary; `Invoke-WebRequest` is built in. In PowerShell, `curl` can be an alias, so call `curl.exe` if needed.
- If `nc` is missing, test a port with `curl --connect-timeout 3 -v telnet://<host>:<port>` or a language runtime's socket client.

## Logs and files

| Purpose | Linux | macOS | Windows (PowerShell) |
| --- | --- | --- | --- |
| Follow file log | `tail -n 200 -f <file>` | same | `Get-Content <file> -Tail 200 -Wait` |
| Search errors in file | `rg -n 'ERROR\|Exception' <file>` (fallback `grep -nE`) | same | `Select-String -Path <file> -Pattern 'ERROR\|Exception'` |
| System logs | `journalctl -n 200 --no-pager` | `log show --last 10m` | `Get-WinEvent -LogName System -MaxEvents 100` |
| Current user and groups | `id` | `id` | `whoami /groups` |
| Resolve symlink | `readlink -f <path>` | `readlink <path>` | `Get-Item <path> \| Select-Object LinkType,Target` |

## Git

Git commands are largely identical across platforms. Use `git --version` to confirm prerequisites; older Git may lack `git switch` (fall back to `git checkout`).

| Purpose | Command |
| --- | --- |
| Working tree state | `git status --short --branch` |
| Unstaged diff | `git diff` |
| Staged diff | `git diff --cached` |
| Recent history graph | `git log --oneline --graph --decorate -15` |
| Find commits touching a path | `git log --oneline -- <path>` |
| Blame a line range | `git blame -L <start>,<end> <file>` |
| Stashes | `git stash list` |
| Reflog | `git reflog` |
| Worktrees | `git worktree list` |
| Conflicted files | `git diff --name-only --diff-filter=U` |
| Ignored files | `git status --short --ignored` |
| Why a file is ignored | `git check-ignore -v <path>` |
| Clean dry run | `git clean -n` |

- Git commands are safe to run from subdirectories of the repository; `git rev-parse --show-toplevel` shows the repository root.
- Do not run state-changing Git commands (`reset`, `clean`, `checkout`, `rebase`) as diagnostics; see [git-workflow](git-workflow.md).
