# Dependencies and supply chain

Modern applications run mostly third-party code. That code can be outdated, vulnerable, abandoned, typosquatted, or intentionally malicious. Treat dependency management and the build pipeline as part of the attack surface.

## Risks to cover

- Known vulnerabilities in direct or transitive dependencies.
- Typosquatted or lookalike package names, and package names suggested by tools or AI that do not exist or belong to someone else.
- Dependency confusion, where a public package shadows a private package name.
- Malicious install scripts and build hooks that run during install, build, or test.
- Compromised maintainer accounts or hijacked releases publishing a new malicious version.
- Unpinned base images, container layers, and CI actions.
- Build systems and CI pipelines that expose secrets or publish unsigned artifacts.

## Inventory and pinning

- Commit the lockfile for applications: for example `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `Cargo.lock`, `go.sum`, or `poetry.lock`. Verify that the package manager uses it in CI and fails on drift.
- Install with frozen or clean modes in CI so builds resolve exactly the lockfile. Check the current flag names for the package manager through its docs.
- Pin direct dependencies to reviewed versions or ranges and review lockfile changes in pull requests. A lockfile diff is a code change.
- Separate production and development dependencies where the ecosystem supports it, and do not ship development tooling in production images.
- Use a private registry scope for internal packages and configure the registry per scope so public packages cannot satisfy private names. Verify package provenance and registry settings.
- Remove unused dependencies. Fewer packages mean a smaller vulnerability and supply-chain surface.

## Choosing a dependency

- Confirm the exact package name, registry, publisher, and source repository. A name that is close to a popular package is a warning sign.
- Verify that a package exists and is the intended project before installing it. Do not trust memorized or generated install commands without checking the registry and repository.
- Check maintenance activity, release history, security policy, issue responsiveness, and license compatibility.
- Prefer established libraries with clear ownership for security-critical work such as authentication, cryptography, and parsing. Avoid unmaintained packages.
- Review install scripts and build hooks for new dependencies. If a package needs to run code at install time, understand why.
- Do not assume popularity implies security. Review critical packages more closely.

## Audit and updates

- Run a dependency vulnerability scan in CI and locally, such as the ecosystem's audit command or an OSV-based scanner. Verify exact tool names, flags, and exit behavior in current docs before wiring them into CI.
- Triage findings by reachability, severity, exploit availability, and exposure. A vulnerable package in a non-production toolchain still counts, but prioritize reachable runtime issues.
- Set a patch timeline based on severity and exposure. Rebuild and redeploy regularly even when no new feature is shipping.
- Use automated dependency update pull requests with tests and review. Auto-merge is reasonable only for well-tested low-risk updates with a clear policy.
- Read changelogs for major upgrades and run tests before merging. Watch for new install scripts, network calls, or permission changes.
- Document accepted risks and exceptions with an owner and expiry date.

## Install-time code execution

- Package installers may run lifecycle scripts, build backends, or native compilation. These execute with the privileges and secrets available in the install or CI environment.
- Where supported, disable lifecycle scripts for dependencies that do not need them, or use an allowlist of packages allowed to run scripts. Verify the current configuration option for the package manager.
- Do not run dependency installs in CI with broad secrets available if the dependencies are untrusted or newly added. Use least-privilege CI jobs and separate build from deploy.
- Build containers from locked dependencies and review new build steps.
- Limit network access during builds where possible, and mirror packages from an approved registry.
- Review changes to package-manager configuration files, lockfiles, and build scripts as carefully as application code.

## Containers and deployment artifacts

- Use minimal, maintained base images and pin them to a digest or reviewed version.
- Run containers as a non-root user with a read-only filesystem where feasible, and drop unused capabilities.
- Scan images for vulnerabilities, rebuild regularly, and keep build tools out of runtime images.
- Do not bake secrets into image layers, build arguments, or history.
- Sign images and verify signatures at deployment where the platform supports it.
- Keep base image and OS package updates in the same patch process as application dependencies.

## CI/CD and build pipeline

- Pin third-party CI actions, reusable workflows, or build plugins to immutable commits or reviewed versions. Tags can move.
- Grant CI tokens the minimum permissions needed. Do not expose deployment secrets to pull requests from forks or untrusted branches.
- Protect main branches and require review for workflow files, release scripts, and dependency configuration.
- Separate build credentials from production deploy credentials, and use short-lived identity federation where supported.
- Generate build provenance or attestations where available, and verify artifacts before deployment.
- Audit who can publish packages, push images, and change CI configuration.

## Software bill of materials and response

- Generate an SBOM in a standard format such as CycloneDX or SPDX for each release where practical. Store it with the release and include runtime and container components.
- Use the SBOM to locate affected components quickly when a new advisory is published. Check whether advisory data sources and tooling are current.
- Keep a response runbook: identify affected versions and deployments, patch or mitigate, verify the fix, and document residual risk.
- Notify downstream consumers when a released artifact is affected and a fixed version is available.
- Avoid running untrusted package code or scanners against third-party systems without authorization.

## Review checklist

- [ ] Application lockfiles are committed and enforced in CI.
- [ ] Dependency updates and lockfile diffs are reviewed like code.
- [ ] New dependencies are verified for exact name, source, maintenance, and install scripts.
- [ ] Vulnerability scanning runs in CI with a documented triage and patch process.
- [ ] Private packages use scoped registries and cannot be shadowed by public packages.
- [ ] CI secrets are scoped, not exposed to untrusted pull requests, and CI actions are pinned.
- [ ] Container images use minimal bases, non-root users, and current patched layers.
- [ ] SBOMs or equivalent inventory are produced per release and kept with the artifact.
- [ ] A documented response plan exists for newly disclosed dependency vulnerabilities.
