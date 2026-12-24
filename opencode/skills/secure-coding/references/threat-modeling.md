# Threat modeling

A lightweight threat model answers three questions before code changes: what are we protecting, who can reach it, and how could it go wrong. Keep it proportional to the change and grounded in code and configuration.

## Authorization and safety

- Confirm the authorized scope and only inspect or test within it.
- Work from code, configuration, architecture notes, and synthetic examples. Do not send exploit payloads or probe live systems without explicit authorization.
- Describe abuse cases at the level needed to design controls. Do not write weaponized payloads or step-by-step attack instructions.
- Redact secrets and personal data from diagrams, notes, and reports.

## Step 1: Frame the system

- Name the feature, service, or change being reviewed and its owner.
- Sketch the main components and data flows: client, gateway, service, queue, worker, database, object storage, third-party API.
- List the data that matters and where it is stored, transmitted, logged, cached, and backed up.
- Note the deployment environment and whether it is internet-facing, internal, or both.

## Step 2: List assets

| Asset | Examples | Why it matters |
| --- | --- | --- |
| Credentials | Passwords, sessions, API keys, tokens, private keys | Direct account or system takeover |
| Personal data | Names, addresses, health, financial records | Privacy harm and regulatory obligations |
| Business data | Orders, payments, tenant records, pricing | Fraud, integrity loss, competitive harm |
| Authorization state | Roles, permissions, tenant membership | Privilege escalation and cross-tenant access |
| Audit and logs | Security events, admin actions | Repudiation and investigation gaps |
| Availability | Compute, queues, storage, third-party quota | Outage and cost amplification |

## Step 3: Identify actors and entry points

- Actors: anonymous user, authenticated user, tenant admin, platform admin, service account, internal operator, third-party provider, and a compromised dependency or build system.
- Entry points: HTTP routes and API methods, forms, query and path parameters, headers and cookies, file uploads, webhooks, message queues, scheduled jobs, CLI arguments, admin consoles, database migrations, and outbound URL fetches.
- For each entry point, record the authentication and authorization that applies and what input validation runs before sensitive operations.

## Step 4: Mark trust boundaries

A trust boundary is where data or control crosses from a less trusted zone to a more trusted one. Common boundaries:

- Browser or mobile client to the API edge.
- Internet to internal network, or public edge to private service.
- Service to service, and service to database or object storage.
- One tenant's data to another tenant's data.
- Application to third-party service, and third-party webhook back into the application.
- CI or build system to production deployment and secret stores.
- Production data copied to lower environments.

For each boundary, ask: what crosses it, who can control it, what validates it, what authenticates it, what encodes it, what rate-limits it, and what logs it.

## Step 5: Apply STRIDE-lite

| Threat | Typical question | Candidate controls |
| --- | --- | --- |
| Spoofing | Can someone claim another identity? | Strong authentication, MFA, signed tokens, verified webhooks, mTLS |
| Tampering | Can input or stored data be changed without authorization? | Server-side validation, parameterized queries, integrity checks, concurrency controls |
| Repudiation | Can a sensitive action be denied later? | Audit logs with actor, action, target, timestamp, and request ID |
| Information disclosure | Can data leak across users, tenants, or environments? | Object-level authorization, redaction, encryption, minimal error messages |
| Denial of service | Can one user exhaust shared resources? | Rate limits, quotas, timeouts, size limits, backpressure, bounded queues |
| Elevation of privilege | Can a user gain permissions they should not have? | Default-deny authorization, allowlisted input binding, guarded admin operations, least-privilege service accounts |

## Step 6: Write abuse cases

Write concrete misuse stories for the feature. Defensive examples:

- A signed-in user changes an identifier in a request and reads another user's or tenant's record.
- A user submits extra JSON fields such as `role` or `tenant_id` and the server binds them to the stored record.
- A user without permission calls an admin or batch endpoint that checks only whether the caller is logged in.
- A URL supplied by a user causes the server to fetch an internal address or cloud metadata endpoint.
- A file name supplied by a user escapes the intended upload directory.
- A replayed webhook or retried payment request creates duplicate effects.
- An attacker enumerates valid emails through different error messages or response timings.
- A cache serves one user's authenticated response to another user.
- A log line or error page records a password, token, or personal data.
- An untrusted build script or dependency executes during install or CI with access to deployment secrets.
- A public endpoint that triggers expensive work lacks a rate limit or quota.
- An expired or downgraded role remains usable because authorization is embedded in a long-lived token.

## Step 7: Prioritize and map mitigations

Score each abuse case by:

- Reachability: can an untrusted actor reach it, or is it internal only?
- Control: how much can the attacker influence?
- Impact: what data, money, or availability is at risk?
- Existing controls: is any mitigation already in place?

For each high-priority case, record the control, where it will be implemented, and how to verify it.

| Abuse case | Control | Location | Verification |
| --- | --- | --- | --- |
| Cross-tenant object read | Scope query by tenant from session | Data access layer | Test with another tenant's object returns 404 or 403 |
| Mass assignment of role | Allowlist request fields in DTO | Handler or serializer | Test extra `role` field is rejected or ignored |
| Duplicate payment on retry | Idempotency key stored before side effect | Payment service | Replay test returns original result |

## Step 8: Record assumptions and residual risk

- State assumptions that are not verified, such as gateway behavior, IAM policy, or third-party guarantees.
- List controls that are out of scope for this change and who owns them.
- State residual risks after the planned mitigations and whether to accept, monitor, or fix them.
- Revisit the model when architecture, data sensitivity, authentication, or trust boundaries change.

## Output template

- **Scope:** system, paths, version, and authorization reference.
- **Assets:** data and capabilities at risk.
- **Actors and entry points:** who can reach what.
- **Trust boundaries:** where controls must be enforced.
- **Abuse cases:** prioritized list with controls and verification.
- **Assumptions and residual risk:** open questions and unverified areas.

## Review questions

- Is every untrusted entry point mapped to a validation, authentication, and authorization check?
- Are the controls enforced on the server and in the layer that owns the data?
- Does each high-impact abuse case have at least one negative test?
- Could a failure in one control be stopped by another layer, such as logging, rate limits, or expiry?
- Did the change add a new trust boundary, a new external call, or a new stored secret that needs review?
