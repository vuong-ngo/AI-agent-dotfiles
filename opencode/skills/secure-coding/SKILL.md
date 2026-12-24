---
name: secure-coding
description: Review or implement defensive application security controls for authorized codebases, covering threat modeling, input handling, authentication, authorization, secrets, and dependency hygiene. Use when hardening an application or reviewing security-relevant code.
---

# Secure coding

Use this skill for defensive security review or implementation in an authorized codebase. It covers application controls, not offensive testing. For API contract design use `api-design`; for verifying library security APIs use `docs-research`.

## Safety and scope

- Confirm authorization and scope before inspecting or changing anything: repository or paths, environments, allowed tests, and excluded data. If scope is unclear, ask.
- Do not run exploit payloads, attack tools, fuzzing against shared systems, or live traffic against systems you do not own or operate. Do not attempt denial of service, credential stuffing, or data exfiltration, even in staging, without explicit written authorization. Prefer code reading, unit tests, and local reproduction.
- Do not expose secrets, tokens, credentials, or personal data. Redact evidence in notes, tickets, logs, and reports; refer to locations rather than values.
- Stop and report if you find an active compromise, an exposed production secret, or evidence of real data exfiltration. Recommend revocation, rotation, and incident response; do not investigate beyond scope.
- Keep changes reviewable and minimal. Do not weaken existing controls, disable tests, or turn off security checks to make something pass.

## Workflow

### 1. Confirm authorized scope

- Record target paths or repositories, environments, data classification, allowed verification, and constraints.
- Identify the owner or contact for incidents and secret rotation.

### 2. Map data flows and trust boundaries

- Trace untrusted inputs to sensitive operations: HTTP and API handlers, forms, files, headers and cookies, webhooks, queues, cron jobs, third-party APIs, admin tooling, and CI.
- Mark trust boundaries: browser to server, internet to edge, service to service, tenant to tenant, app to database, and prod to dev.
- Record assets: credentials, sessions, PII, money, tenant data, audit logs, and availability.
- See [Threat modeling](references/threat-modeling.md).

### 3. Build a brief threat model

- For each asset and boundary, list realistic abuse cases and map them to controls. Use STRIDE-lite (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege).
- State assumptions, out-of-scope areas, and residual risk. Keep it proportional to the change size.

### 4. Inspect the stack and existing controls

- Identify language, framework, versions, auth libraries, ORM, templating, build, and deploy configuration.
- Verify framework and library security APIs against current docs with `docs-research`; do not guess option names or defaults.
- Look for existing middleware, security policy, tests, and conventions, and reuse them.
- Note what is out of scope or already mitigated.

### 5. Apply controls in priority order

Prioritize reachable, actively exploitable issues over theoretical ones. Typical order:

1. Stop secret exposure: remove the value, rotate it, redact it from artifacts.
2. Enforce server-side authentication and session management.
3. Enforce authorization on every operation and object, default deny.
4. Validate input and neutralize injection, SSRF, path traversal, and unsafe deserialization.
5. Apply context-correct output encoding and browser defenses (CSRF, CORS, headers).
6. Harden configuration, dependencies, and the supply chain.
7. Add logging, monitoring, and regression tests for the controls.

Apply each change minimally and idiomatically. Keep error messages non-sensitive. Never rely on client-side checks.

- [Input and output](references/input-and-output.md)
- [Authentication and sessions](references/authentication-and-sessions.md)
- [Authorization and access control](references/authorization-and-access-control.md)
- [Secrets and config](references/secrets-and-config.md)
- [Dependencies and supply chain](references/dependencies-and-supply-chain.md)

### 6. Verify with safe checks

- Run focused unit and integration tests for the code you touched. Use safe, synthetic inputs rather than weaponized payloads.
- When available and authorized, run linters, type checks, secret scanners, dependency audits, and static analysis on the changed scope. Verify exact commands and flags with `docs-research`.
- Add regression tests for each fixed issue: authorization matrices, validation rejections, CSRF failures, session rotation and logout.
- Re-test the original path locally when safe. Do not run scanners against third-party or production systems without written permission.

### 7. Report clearly

- For each finding: title, severity, location, trigger, impact, fix, and verification. Use the [secure coding checklist](references/secure-coding-checklist.md).
- List changed files, commands run, results, and residual or unverified risks.
- Mention exposed secrets only by location and rotation status, never by value.

## Definition of done

- Authorized scope and safety constraints are recorded.
- Data flows, trust boundaries, assets, and abuse cases are mapped.
- Controls are applied at the correct layer and verified with focused tests or scans.
- Findings and residual risks are reported without secret or personal data.
- Verification commands and results are included for the reviewer.

## References

- [Threat modeling](references/threat-modeling.md)
- [Input and output](references/input-and-output.md)
- [Authentication and sessions](references/authentication-and-sessions.md)
- [Authorization and access control](references/authorization-and-access-control.md)
- [Secrets and config](references/secrets-and-config.md)
- [Dependencies and supply chain](references/dependencies-and-supply-chain.md)
- [Secure coding checklist](references/secure-coding-checklist.md)
