# Auth and security

Authentication tells you who is calling. Authorization decides what the caller may do. Both must be enforced on the server at the API boundary, and neither is a substitute for validating and scoping each operation.

## Authentication options

| Mechanism | Good fit | Watch out for |
| --- | --- | --- |
| API keys | Server-to-server integrations, public data access with quotas | Not user identity; must be hashed, scoped, rotated, and kept out of URLs and browsers |
| OAuth 2.0 + PKCE | User-delegated access for third-party apps, CLIs, single-page and mobile apps | Redirect URI validation, state handling, token storage, scope design |
| OAuth 2.0 client credentials | Machine-to-machine access | Client secret storage and rotation; no end-user context |
| OpenID Connect | Verifying user identity on top of OAuth 2.0 | ID token validation, nonce, issuer and audience checks |
| Opaque session or access tokens | First-party web apps, server-side sessions | Server-side lookup cost and revocation strategy |
| mTLS | Internal service mesh, high-assurance B2B | Certificate lifecycle and operational complexity |

Do not invent a custom token or signature scheme when a standard mechanism fits. Follow the current OAuth 2.0 security best current practice, and verify library behavior and options through docs or `docs-research`.

### API keys

- Generate keys with a cryptographically secure random source and high entropy. Prefixes such as `sk_live_` help identify keys in logs and support workflows, but do not add security.
- Store only a hash of the key, or use a keyed hash with a server-side secret, so a database leak does not expose usable keys. Show the full key once at creation.
- Send keys in headers, commonly `Authorization: Bearer <key>` or a dedicated header. Never accept keys in query parameters or path segments.
- Scope each key to an account, environment, and minimal set of permissions. Support expiration and rotation with overlapping validity.
- Do not embed API keys in browser code, mobile binaries, or public repositories. Use a backend proxy or user-delegated OAuth instead.
- Treat API key authentication as identifying a client, not a user. Apply per-key rate limits and audit logging.

### OAuth 2.0, OpenID Connect, and JWTs

- Use Authorization Code with PKCE for user-delegated flows, including public clients. Avoid implicit and resource owner password flows.
- For machine-to-machine access, use client credentials with a confidential client and rotate secrets. Prefer short-lived credentials or workload identity federation where supported.
- Register exact redirect URIs, reject wildcard or partial matches, validate `state` on the callback, and use `nonce` with OpenID Connect.
- Access tokens should be short-lived. Refresh tokens need rotation and reuse detection where the authorization server supports it.
- Treat JWTs as untrusted input until verified. Verify the signature using keys from a trusted source such as the issuer's JWKS endpoint, allowlist the accepted algorithms, and validate `iss`, `aud`, `exp`, and `nbf` with only small clock skew. Reject `alg: none` and do not let the token header choose the verification key or algorithm.
- Do not put secrets or sensitive personal data in JWT claims; payloads are readable, not encrypted.
- Plan for revocation. Short lifetimes and token versioning help; long-lived self-contained tokens cannot be revoked immediately without server-side state.
- Opaque tokens require introspection or lookup at the issuer or resource server. Choose based on revocation and latency needs.

## Authorization at the boundary

- Require authorization on every endpoint and every object. Default deny when no rule matches.
- Authenticate on the edge, but enforce permission and ownership checks in the service that owns the data. A gateway check alone is not enough.
- Scopes express coarse delegated permissions. They do not replace object-level or tenant-level checks.
- Derive the caller identity, tenant, and roles from the verified token or session, not from request bodies or client-supplied headers. If a trusted proxy adds identity headers, strip any client-supplied copies at the edge.
- Check that the token audience and issuer match this API. A token issued for another service must not be accepted.
- Admin and support endpoints need separate authorization, stronger authentication, step-up where appropriate, and audit logging.
- Return `401` when authentication is missing or invalid and `403` when the authenticated caller lacks permission. Choose a consistent policy for whether inaccessible resources return `403` or `404`.
- Test authorization with negative cases for every role and ownership combination. See the secure-coding authorization reference for a deeper treatment.

## Rate limiting and abuse controls

- Apply rate limits per API key, user, IP, and route as appropriate. Layer burst limits with sustained quotas.
- Protect login, token, password-reset, one-time-password, search, export, and expensive endpoints with stricter limits.
- Return `429 Too Many Requests` and `Retry-After` when the delay is known. Document limits and how clients can request higher quotas.
- Do not treat rate limiting as authorization. A rate-limited caller is still unauthorized if the permission check fails.
- Log and alert on abuse patterns without logging credentials. Consider idempotency keys and per-account caps for costly or duplicate-sensitive operations.

## Transport, browsers, and CORS

- Require TLS for all traffic, redirect HTTP to HTTPS, and use HSTS for browser-facing origins. Disable deprecated protocol versions.
- Never place tokens, passwords, or sensitive data in URLs. Query strings leak through logs, proxies, browser history, and `Referer` headers.
- Set `Cache-Control: no-store` on responses containing tokens, personal data, or other sensitive material.
- CORS is a browser relaxation mechanism, not authentication. Allowlist exact origins, do not reflect arbitrary `Origin` values, and avoid wildcard origins together with credentials. Restrict allowed methods and headers and document preflight behavior.
- Cookie-based authentication needs CSRF defenses, such as a synchronizer token or double-submit pattern plus `SameSite` cookies, and `Origin` checks where appropriate. GET requests must not change state.
- Avoid storing long-lived tokens in browser storage that is readable by any script. Prefer server-side sessions or carefully designed short-lived tokens; verify current browser and framework guidance.
- For JSON responses, set an explicit `Content-Type` with UTF-8 charset. Add `X-Content-Type-Options: nosniff` where responses could be interpreted as HTML.

## Secrets, logging, and errors

- Keep signing keys, client secrets, webhook secrets, and database credentials in a secret manager or protected environment configuration, never in source control, URLs, or client bundles.
- Redact `Authorization`, `Cookie`, API keys, tokens, passwords, and personal data from logs, traces, metrics labels, and error reports.
- Error responses must not include stack traces, internal hostnames, raw upstream errors, or credential fragments.
- Audit authentication successes and failures, authorization denials, key creation and rotation, and privileged changes. Include a request ID, actor, action, target, and outcome.
- Support secret rotation without downtime where possible; document revocation steps for compromised credentials.

## Webhooks

- Sign webhook payloads with a per-endpoint secret and include a timestamp. Verify the signature over the raw body in constant time and reject timestamps outside a short replay window.
- Do not rely on source IP addresses alone. Support overlapping signing secrets during rotation.
- Process webhooks idempotently using the provider's event ID, and do not trust payload fields that should be read back from your own system.
- Send webhooks with timeout, retry, and backoff policies, and sign outbound requests so receivers can verify them.

## Review questions

- Is every endpoint mapped to an authentication method and a permission rule?
- Are object ownership, tenant isolation, and admin access checked server-side?
- Are tokens short-lived, audience-checked, and revocable as needed?
- Are secrets absent from URLs, logs, errors, and client bundles?
- Are rate limits, CORS policy, TLS, and webhook verification explicitly defined and tested?
