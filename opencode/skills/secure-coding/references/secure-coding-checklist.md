# Secure coding checklist

Use this checklist for security reviews and implementation verification. Mark items as not applicable when a category does not apply and record why. Verify framework and scanner specifics through current documentation.

## Scope and safety

- [ ] Authorization and scope are confirmed and recorded (repositories, paths, environments, allowed tests).
- [ ] Secrets and personal data are excluded from notes, reports, and tool output; any evidence is redacted.
- [ ] No exploit payloads, attack tools, or live traffic were run against systems without explicit authorization.
- [ ] Any suspected compromise or exposed secret is reported immediately with a rotation recommendation.

## Threat model and data flows

- [ ] Assets, actors, entry points, and trust boundaries are mapped for the change.
- [ ] Abuse cases are listed and prioritized by reachability, control, and impact.
- [ ] Controls are mapped to abuse cases with verification steps.
- [ ] Assumptions, out-of-scope areas, and residual risks are recorded.

## Authorization and access control

- [ ] Every endpoint, action, and background job has an explicit authorization rule; default is deny.
- [ ] Object-level ownership and tenant checks run server-side on every request.
- [ ] Caller identity, tenant, and roles come from verified sessions or tokens, not client-supplied input.
- [ ] Nested and referenced resources are checked for parent and tenant consistency.
- [ ] Queries are scoped by tenant or owner in the data access layer, not filtered after loading.
- [ ] Bulk, search, export, and count endpoints apply the same scope as single-resource endpoints.
- [ ] Request binding uses allowlists; role, tenant, owner, and similar fields cannot be mass-assigned.
- [ ] Role changes prevent self-escalation and removal of the last administrator.
- [ ] Admin, support, and impersonation paths have stronger authentication, scoping, and audit logging.
- [ ] Negative authorization tests exist for each role, owner, and tenant combination.

## Authentication and sessions

- [ ] Passwords are hashed with a current library and algorithm (for example Argon2id or a vetted bcrypt/scrypt setup) with unique salts.
- [ ] Password policy favors length, allows password managers and paste, and avoids forced periodic rotation and composition rules.
- [ ] Login, reset, and MFA endpoints are rate-limited and return generic, non-enumerating messages.
- [ ] Password reset tokens are random, single-use, short-lived, stored hashed, and invalidate sessions appropriately.
- [ ] Session identifiers are high-entropy, rotated at login and privilege change, and expire on idle and absolute timeouts.
- [ ] Logout and password change invalidate sessions server-side.
- [ ] Session cookies set `Secure`, `HttpOnly`, `SameSite`, and a narrow scope; sensitive data is not stored in cookies.
- [ ] CSRF defenses protect cookie-authenticated state-changing requests; state changes never use `GET`.
- [ ] Tokens are validated for signature, algorithm, issuer, audience, expiry, and not-before before any claim is trusted.
- [ ] MFA or step-up authentication is available for sensitive accounts and actions where appropriate.
- [ ] Passwords, tokens, one-time codes, and session IDs are never logged.

## Input validation and injection

- [ ] Validation runs server-side with allowlisted types, formats, lengths, ranges, and counts.
- [ ] Request size, nesting depth, array length, and file count are limited.
- [ ] SQL uses parameterized queries; dynamic identifiers come from allowlists.
- [ ] NoSQL queries reject unexpected objects or operators; LDAP and XPath inputs use safe builders.
- [ ] OS commands are avoided or built from fixed binaries and argument arrays, never from shell-interpolated input.
- [ ] User input is never compiled as a template, evaluated as code, or deserialized with unsafe native formats.
- [ ] Unsafe YAML loads, `eval`, and dynamic code execution are absent from untrusted paths.
- [ ] Errors returned to clients are generic and structured; stack traces and internal details stay in server logs.

## Output encoding and browser defenses

- [ ] Templates auto-escape, and raw HTML output is avoided unless input is sanitized with a maintained allowlist sanitizer.
- [ ] URL, attribute, JavaScript, CSS, and spreadsheet-export contexts use context-appropriate encoding.
- [ ] Link and redirect targets are validated for allowed schemes and hosts.
- [ ] Content Security Policy, `X-Content-Type-Options: nosniff`, and explicit content types are configured for browser-facing responses.
- [ ] JSON embedded in HTML is safely escaped; secrets are excluded from client bundles and source maps.
- [ ] User data is not rendered into HTML error pages or logs without encoding.

## SSRF, files, and deserialization

- [ ] User-supplied URLs are avoided or constrained by scheme and host allowlists.
- [ ] Outbound requests block loopback, link-local, private, and metadata addresses and re-check redirects and resolved addresses.
- [ ] Outbound requests have timeouts, size limits, and a dedicated low-privilege network identity.
- [ ] Uploaded files are size-limited, type-checked, renamed to server-generated names, and stored outside the web root.
- [ ] Filenames and paths from users cannot traverse directories or escape the intended base path.
- [ ] Archive extraction limits entries, size, and paths.
- [ ] Uploaded content is served with safe headers or from a separate origin, and scanned when untrusted.
- [ ] Deserialization uses explicit schemas and safe loaders, not native object formats on untrusted data.

## Secrets and configuration

- [ ] No secrets are in source, client bundles, logs, URLs, build args, or image layers.
- [ ] Production secrets are stored in a secret manager or protected platform configuration with least-privilege access.
- [ ] Credentials are unique per service and environment and can be rotated.
- [ ] Leaked secrets trigger immediate revocation and rotation; history is checked and scanning runs in CI.
- [ ] Configuration is validated at startup and fails closed; production debug mode is off.
- [ ] CORS origins are allowlisted; wildcard origins are not combined with credentials.
- [ ] TLS is required; HSTS is configured for browser-facing origins.
- [ ] Cryptography uses vetted libraries and managed keys; custom crypto is absent.

## Dependencies and supply chain

- [ ] Lockfiles are committed and enforced in CI.
- [ ] New dependencies are checked for exact name, registry, source, maintenance, and install scripts.
- [ ] Private packages use scoped registries that cannot be shadowed by public packages.
- [ ] Dependency audit and image scans run in CI with a documented triage and patch process.
- [ ] CI actions, build tools, and container bases are pinned and updated.
- [ ] CI secrets are least-privilege and not exposed to untrusted pull requests.
- [ ] Install-time scripts are restricted or reviewed where supported.
- [ ] An SBOM or component inventory is produced per release where practical.
- [ ] A vulnerability response runbook exists and names an owner.

## Logging, monitoring, and error handling

- [ ] Authentication, authorization, and privileged changes are logged with actor, action, target, outcome, and request ID.
- [ ] Sensitive values are redacted from logs, metrics labels, traces, and error reports.
- [ ] Security-relevant failures fail closed and are alerted on.
- [ ] Alerts cover spikes in login failures, authorization denials, and administrative changes.
- [ ] Audit logs are protected from tampering and retained according to policy.

## Verification and reporting

- [ ] Focused unit and integration tests cover each fixed control using safe synthetic inputs.
- [ ] Authorization test matrix and regression tests pass.
- [ ] Linters, type checks, secret scanners, dependency audits, or static analysis were run on the changed scope where available.
- [ ] Exact commands, tool versions, and results are recorded; unrun checks are stated explicitly.
- [ ] Findings are reported with location, trigger, impact, fix, and verification.
- [ ] Residual and unverified risks are listed with owners.
- [ ] Changed files and any behavior changes are summarized without exposing secrets or personal data.
