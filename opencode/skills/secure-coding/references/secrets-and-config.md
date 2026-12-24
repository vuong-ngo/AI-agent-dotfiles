# Secrets and config

Secrets are credentials and keys whose disclosure grants access. Configuration controls behavior and security settings. Both need deliberate storage, access, and change management.

## What counts as a secret

- Passwords, password hashes, and password-reset tokens.
- API keys, session signing keys, JWT signing keys, encryption keys, and private keys.
- Database and cache connection strings with credentials.
- OAuth client secrets, webhook signing secrets, and third-party access tokens.
- Cloud credentials, CI tokens, deployment kubeconfigs, and package registry tokens.
- Encryption or backup passphrases and recovery codes.

Configuration that is not secret, such as public origins, feature flags, and timeouts, still needs validation and safe defaults.

## Storage and access

- Use a secret manager or the platform's protected secret facility for production: cloud secret services, Vault-style systems, or injected environment configuration with restricted access. Verify the chosen option's access control and audit behavior.
- Keep secrets out of source code, Dockerfiles, build arguments, client bundles, mobile binaries, and checked-in `.env` files.
- Environment variables are acceptable for runtime injection on many platforms, but they can leak through crash dumps, debug endpoints, and child processes. Limit access and never print the environment.
- If files or mounted secrets are used, restrict file permissions and mount them read-only.
- Use separate credentials per service and per environment. Never share production credentials with development or test.
- Grant least privilege: scoped API keys, read-only database users where possible, least-privilege IAM policies, and short-lived credentials through workload identity or OIDC federation where supported.
- Kubernetes Secrets are base64-encoded, not encrypted by default. Verify cluster encryption and access controls, or use an external secret operator.

## Repository and build hygiene

- Add `.env` and local secret files to `.gitignore`. Commit a `.env.example` with placeholders and document required variables.
- Enable secret scanning in pre-commit hooks and CI. Cover common token formats and high-entropy strings, and check the full history if a leak is suspected.
- If a secret was committed, treat it as compromised: revoke and rotate it immediately. Deleting the commit or rewriting history is not sufficient because caches, forks, and clones still exist.
- Prevent secrets from appearing in CI logs, test output, stack traces, crash reports, telemetry, and generated artifacts.
- Review Docker and build logs; build arguments and layer history can preserve secrets even if removed in later layers.
- Do not pass secrets to untrusted pull requests or forked builds. Limit which branches and events can access deployment secrets.

## Rotation and compromise response

- Prefer credentials that can be rotated without downtime. Support two valid keys or secrets during rotation for signing keys, webhook secrets, and API keys.
- Automate rotation where the platform supports it and record ownership and expiry for manual credentials.
- Minimum response when a secret may be compromised:
  1. Revoke or disable the credential.
  2. Issue a replacement and deploy it.
  3. Invalidate sessions, tokens, and cached authorizations that depended on it.
  4. Review audit logs for misuse during the exposure window.
  5. Record the incident and add preventive controls.
- Do not paste the secret value into tickets, chat, or incident notes. Reference its location and status only.

## Runtime leakage

- Do not log request or response bodies wholesale if they may contain credentials or personal data. Redact `Authorization`, `Cookie`, API keys, tokens, passwords, and sensitive query parameters.
- Disable verbose error pages, debug consoles, profiling endpoints, and stack traces in production.
- Keep server-side secrets out of frontend builds. Build tools often expose variables with public prefixes to browser bundles; verify the framework's behavior through current docs and treat anything in the client bundle as public.
- Review analytics, APM, and error tracking for captured headers, URLs with tokens, and form values.
- Apply `Cache-Control: no-store` to responses that contain tokens or secrets.
- Restrict crash report and core dump collection where feasible.

## Cryptography and data protection

- Use TLS for all network traffic and current managed encryption for data at rest. Do not build custom cryptography or protocols.
- Use high-level libraries for password hashing, signing, and authenticated encryption, and follow their current parameter guidance.
- Keep keys in a key management service or secret manager, separate from the data they protect. Avoid committing keys or deriving them from passwords without a proper password-based key derivation function.
- Rotate encryption keys with a planned envelope or re-encryption strategy. Back up keys separately and control who can restore them.
- Do not use encoding, obfuscation, or hashing as a substitute for encryption when confidentiality is required.

## Configuration validation

- Define required configuration at startup and fail fast with a clear error that names the missing variable but never prints secret values.
- Validate types, ranges, and allowed values. Avoid unsafe defaults for security-relevant settings such as debug mode, permissive CORS, or disabled authentication.
- Keep environment-specific values in deployment configuration, not code branches. Make it hard to run production with development defaults.
- Do not use feature flags as authorization controls. Flags change rollout, not permission.
- Treat configuration changes as code changes: review, version, and audit them. Protect production configuration stores with least privilege.
- Remove debug or test backdoors and default credentials before deployment.

## Browser and API configuration

- Set secure cookie attributes and session settings for production explicitly.
- Configure CORS with an explicit origin allowlist and avoid credentials with wildcard origins.
- Enable HSTS for browser-facing origins over HTTPS.
- Verify security headers and CSP in the deployed environment, not just in code.
- Keep rate limits, token lifetimes, and signing keys in configuration where they can be rotated and audited.
- Do not place secrets in URLs, query parameters, or fragment links.

## Verification checklist

- [ ] No secrets are present in the repository or its recent history; secret scanning runs in CI.
- [ ] Production secrets live in a secret manager or protected platform configuration with least-privilege access.
- [ ] Development, test, and production credentials are separate.
- [ ] A rotation process exists for every credential type, with an owner.
- [ ] Logs, errors, crash reports, and client bundles do not contain tokens or personal data.
- [ ] Startup configuration validation fails fast and does not print secret values.
- [ ] Debug mode, permissive CORS, and default credentials are off in production.
- [ ] A leaked-secret runbook covers revoke, rotate, session invalidation, and audit review.
