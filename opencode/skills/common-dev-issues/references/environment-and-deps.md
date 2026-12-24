# Environment and dependencies

Use this file for installation failures, interpreter or runtime version mismatches, `PATH` problems, virtual environments, package managers, lockfiles, peer dependencies, native build toolchains, filesystem permissions, and proxy or certificate failures during dependency fetch. For compiler errors after dependencies are installed, see [build-and-compile](build-and-compile.md).

## Evidence to capture first

- OS, architecture, shell, and relevant runtime versions.
- Exact install or run command, working directory, and full error text.
- Package manager and version: `npm`, `pnpm`, `yarn`, `pip`, `uv`, `poetry`, `go`, `cargo`, and so on.
- Manifest and lockfile state: `git status --short`, `git diff -- <lockfile>`.
- Environment variable **names** only, especially `PATH`, `VIRTUAL_ENV`, `NODE_OPTIONS`, `PYTHONPATH`, and proxy variables. Never dump secret values.

## Interpreters, runtimes, and PATH

```sh
command -v python3 python node npm pnpm yarn go java
which -a python3 node
python3 --version
node --version
echo "$PATH" | tr ':' '\n'
```

- Check project version files before upgrading anything: `.python-version`, `.nvmrc`, `.node-version`, `.tool-versions`, `.ruby-version`, `mise.toml`, `go.mod`, `rust-toolchain.toml`.
- Version managers such as nvm, fnm, volta, pyenv, uv, asdf, mise, and rbenv often initialize in `~/.bashrc` or `~/.zshrc`. Non-interactive shells, IDEs, cron, and CI may not load that hook, so they resolve a different binary.
- `command -v` returning a shim path explains "wrong version" errors. Inspect the shim's configured version rather than changing the system interpreter.
- A project may require a version manager activation (`nvm use`, `pyenv local`) in the current shell. Record that requirement instead of editing global configuration silently.
- When two installations conflict, invoke the project interpreter or runtime explicitly, for example `.venv/bin/python` or `./node_modules/.bin/tsc`.

## Virtual environments and dependency directories

- Python: create or use the project's existing `.venv`; activate only the matching environment. Prefer `.venv/bin/python -m pip ...` so the command cannot target another interpreter.
  - Verify with `python -c "import sys; print(sys.executable, sys.version)"`.
  - Check installed packages with `python -m pip show <pkg>` or `python -m pip list`.
  - `VIRTUAL_ENV` set while `sys.executable` points elsewhere means activation and shell resolution disagree.
- Node: `node_modules` is tied to the package manager and lockfile that created it. Do not mix `npm`, `pnpm`, and `yarn` installs in one checkout.
  - Identify the intended manager from the lockfile (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`) or `packageManager` field.
  - Inspect resolution with `npm ls <pkg>`, `pnpm why <pkg>`, or `yarn why <pkg>`.
  - Global installs shadowed by local `node_modules` (or the reverse) cause version confusion; use project-local binaries.
- Other ecosystems: Go module cache (`go env GOMODCACHE`), Cargo (`cargo tree`), Maven/Gradle local repositories. Corrupt caches are rare; verify the lockfile and project toolchain before clearing caches.

## Lockfile vs manifest

- Manifest declares allowed ranges; the lockfile pins resolved versions. Reproducible installs use the lockfile.
- Use the project's frozen or CI install mode:
  - npm: `npm ci`
  - pnpm: `pnpm install --frozen-lockfile`
  - Yarn Classic: `yarn install --frozen-lockfile`
  - Yarn Berry: `yarn install --immutable`
  - Python: the project's pinned install path, such as `uv sync --locked`, `poetry install --sync`, or `pip install -r requirements.txt` with a compiled lock where the project provides one.
  - Go: `go mod download` and `go mod verify`; Cargo: `cargo build --locked`.
- If install rewrites the lockfile unexpectedly, inspect `git diff -- <lockfile>`. Do not hand-edit lockfiles and do not commit accidental drift to make an install pass.
- If the manifest and lockfile disagree, resolve in source code (edit manifest, regenerate lockfile with the matching package manager) or restore the original lockfile and reinstall, depending on what the user wants.
- Do not delete a lockfile as a fix; that discards version pinning and makes failures less reproducible.

## Peer dependencies and resolution conflicts

- Read the full conflict chain from the package manager: requested version, required peer range, and which parent package imposed it.
- Fix by adjusting direct dependency versions or updating the package that declares an outdated peer range. Prefer an upgrade that satisfies both ranges.
- `--legacy-peer-deps` (npm) or `--force` masks incompatibility and can produce duplicate or broken packages. Use only as a temporary diagnostic or with explicit user approval, and never commit it as the default without discussing tradeoffs.
- After resolution, check for duplicate installs with `npm ls <pkg>` or `pnpm why <pkg>`. If a transitive package needs overrides or resolutions, document why in the manifest.

## Native build toolchains

Native modules and C/C++ extensions need a compiler, linker, build utility, and headers.

- Symptoms: `node-gyp` errors, `Python.h: No such file or directory`, `openssl/ssl.h` missing, `linker command failed`, `gcc: not found`.
- Verify tools: `cc --version`, `c++ --version`, `make --version`, and the build-time Python version for node-gyp.
- Common prerequisites by platform:
  - Linux: compiler and make packages, plus development headers for the libraries the extension uses (for example OpenSSL, libffi, or zlib packages).
  - macOS: Xcode Command Line Tools (`xcode-select -p` to check; `xcode-select --install` is a system change, ask first).
  - Windows: Visual Studio Build Tools with the C++ workload; check architecture.
- Prefer prebuilt wheels or binaries when available. A missing prebuilt for the platform or architecture forces source compilation.
- Architecture mismatch (x64 under emulation on arm64, or a Python built for another architecture) causes obscure link errors; verify `uname -m` and the interpreter or runtime architecture.
- Do not run installs as root or with `sudo` to bypass build or permission errors.

## Permissions and ownership

- Global install `EACCES`: do not `chmod -R 777` a system directory or use `sudo npm install -g`. Use a project-local install, a user-owned version manager, or a prefix owned by the user.
- Files owned by root after a `sudo` command or bind-mounted container: inspect with `ls -ln` and `id`. Fix ownership only on the affected project paths, after confirming with the user.
- Check whether the filesystem is read-only or mounted `noexec` (`findmnt -T <path>` on Linux). A `noexec` mount blocks execution of binaries in that location.
- Cache permission errors: check cache directory ownership and the configured cache path (`npm config get cache`, `go env GOCACHE`, `pip cache dir`) rather than changing permissions broadly.

## Offline, proxy, and certificate issues

- Typical errors: `ETIMEDOUT`, `ENOTFOUND`, `EAI_AGAIN`, HTTP 407, `UNABLE_TO_VERIFY_LEAF_SIGNATURE`, `self signed certificate`, `CERT_HAS_EXPIRED`, `SSLCertVerificationError`.
- Inspect variable **names** without printing credentials:
  - `env | cut -d= -f1 | grep -iE 'proxy|cert|ssl|npm|pip'`
  - Proxy URLs may contain credentials; never echo full values.
- Proxy variables: uppercase and lowercase variants may both exist (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY` and lowercase equivalents). Ensure `NO_PROXY` includes `localhost`, `127.0.0.1`, `::1`, and internal hostnames that must bypass the proxy.
- Corporate TLS interception: trust the organization's CA through the tool's documented mechanism (`NODE_EXTRA_CA_CERTS`, `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, or the OS trust store). Do not globally disable TLS verification or commit `strict-ssl=false`.
- Check system clock: a large clock skew causes certificate validation failures.
- Offline environments: use the package manager's cache or an internal mirror configured by the project or organization. Do not attempt external downloads if the environment forbids network access; report the dependency that is unavailable.
- Record which proxy or certificate setting was changed and scope it to the current command or project if possible.

## Clean install caveats

- Ask for explicit consent before deleting dependency directories, virtual environments, or caches. Never delete lockfiles, `.env` files, user data, or untracked source files.
- Scope cleanup to a single project. Safe candidates, only after consent: that project's `node_modules` or `.venv` (when project instructions allow it), or a specific cache entry.
- Reinstall with the lockfile-based command for the project. For Python, creating a fresh virtual environment in a new directory is safer than deleting the old one; remove the old one only after verification.
- Do not use `git clean -fdx` to reset dependencies; it deletes ignored user files such as `.env` and local databases.
- If a clean install fixes the issue, note the stale artifact that caused it so the underlying cause is understood.

## Reproducible verification

1. Re-run the original failing command in the same environment where it failed.
2. Run an adjacent check: import the package, start the dev server, or run the project's build or type check.
3. Record tool versions and confirm `git status --short` shows only intended changes (no unintended lockfile churn).
4. If the fix needs a shell hook or environment variable, state exactly what the user must do in a new shell.
