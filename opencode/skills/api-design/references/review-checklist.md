# API design review checklist

Use this checklist when designing a new API, reviewing an existing contract, or approving a change. Mark items as not applicable when a section does not apply, and record the reason.

## Scope and consumers

- [ ] Consumers are named (browser, mobile, partner, service, batch job), along with their main use cases.
- [ ] Non-functional needs are stated: latency, payload size, rate, caching, bulk operations, webhooks, compatibility window.
- [ ] The interaction style (REST, GraphQL, gRPC) is justified and used consistently.
- [ ] Existing API conventions and shared schemas were reused where possible.
- [ ] Out-of-scope items and assumptions are recorded.

## Resources and HTTP semantics

- [ ] Resources are plural nouns with consistent naming and casing.
- [ ] Relationships are modeled with shallow nesting or filters, not deep paths.
- [ ] Non-CRUD actions use an explicit action or sub-resource endpoint with documented transitions.
- [ ] Methods match HTTP semantics: `GET` is safe, `PUT` and `DELETE` are idempotent, `POST` is used for creation and actions.
- [ ] No state-changing `GET` endpoints exist.
- [ ] Status codes are specific and consistent for success and failure.
- [ ] `Location`, `Allow`, `WWW-Authenticate`, `Retry-After`, and `ETag` are used where appropriate.
- [ ] Media types are correct (`application/json`, `application/problem+json`, patch format).
- [ ] Unknown request fields and unknown response fields have a documented policy.
- [ ] Sensitive authenticated responses are not publicly cacheable, and `Vary` is set where needed.

## Schemas and examples

- [ ] Request and response schemas are defined separately.
- [ ] Required, optional, nullable, read-only, and write-only fields are explicit.
- [ ] IDs are opaque strings, timestamps use RFC 3339 UTC, and money uses minor units with a currency code.
- [ ] Enums have a documented evolution and tolerance policy.
- [ ] Server-controlled fields cannot be set by clients through mass assignment.
- [ ] Realistic success and error examples exist for every operation and match the schemas.
- [ ] No secrets, real personal data, internal hostnames, or production tokens appear in examples or specs.

## Errors and validation

- [ ] Every non-2xx response uses one consistent error envelope, such as `application/problem+json`.
- [ ] Errors include a stable machine-readable code in addition to human-readable text.
- [ ] Validation errors identify the offending field with a pointer or parameter name.
- [ ] Malformed requests and semantic validation failures map to documented `400` or `422` behavior.
- [ ] Error bodies do not expose stack traces, SQL, upstream payloads, internal IDs, or framework details.
- [ ] Authentication and account-discovery endpoints do not reveal whether an account or resource exists.
- [ ] Input size, length, range, depth, and count limits are documented and enforced.

## Authentication, authorization, and security

- [ ] Every endpoint states who can call it and which authentication method applies.
- [ ] Object-level ownership and tenant checks are enforced server-side, not just on the client or gateway.
- [ ] Scopes are not treated as a substitute for object-level authorization.
- [ ] Caller identity, tenant, and roles come from verified tokens or sessions, not client-supplied headers or bodies.
- [ ] Token lifetimes, rotation, revocation, and audience validation are addressed.
- [ ] Credentials never appear in URLs. Secrets are not logged or returned.
- [ ] Rate limits exist for expensive, sensitive, and abuse-prone endpoints, with `429` and `Retry-After` behavior.
- [ ] TLS is required, CORS origins are allowlisted, and browser cookie usage has CSRF protection.
- [ ] Webhook senders and receivers use signatures, timestamps, replay protection, and idempotent processing.

## Collections

- [ ] Each list endpoint has a documented pagination style, default limit, and maximum limit.
- [ ] Cursor tokens are opaque to clients, validated server-side, and scope-aware.
- [ ] Sorting has an allowlist and a deterministic unique tie-breaker.
- [ ] Filtering fields and operators are allowlisted and validated; no filter changes authorization scope.
- [ ] Totals are returned only when accurate and affordable, or the omission is documented.
- [ ] Empty collections return `200` with an empty list, not `404`.

## Idempotency and concurrency

- [ ] Unsafe, duplicate-sensitive endpoints accept and enforce an idempotency key.
- [ ] Replay returns the original status and response for the same payload.
- [ ] Reusing a key with a different payload returns a documented conflict.
- [ ] Idempotency records have a defined retention window and cleanup process.
- [ ] Updates that can clobber concurrent changes use `ETag`/`If-Match` or a version field.
- [ ] Stale writes return `412` or a documented `409` with a stable code; missing required preconditions return `428`.
- [ ] Concurrency checks are enforced atomically in the datastore, not by a read-then-write race.

## Versioning and evolution

- [ ] Versioning strategy is explicit and applied consistently.
- [ ] The change is classified as additive or breaking using documented criteria.
- [ ] Breaking changes ship behind a new major version or have an approved migration plan.
- [ ] Deprecation includes announcement, documentation, telemetry, overlap window, and a sunset date.
- [ ] Unknown response fields and enum values are handled according to the compatibility promise.
- [ ] Changelog, OpenAPI, examples, and contract tests are updated with the change.

## Documentation and tests

- [ ] OpenAPI covers every path, method, parameter, body, response, error, and security scheme.
- [ ] Deprecated operations and fields are marked with replacement guidance.
- [ ] Contract tests validate real responses against the spec and cover every documented status.
- [ ] Negative tests cover malformed input, missing fields, auth failures, conflicts, stale preconditions, limits, and invalid tokens.
- [ ] Idempotency and pagination edges are tested, including concurrent and end-of-collection cases.
- [ ] Breaking-change diffing and spec linting run in CI.
- [ ] Mocks and generated clients are derived from the same spec version.

## Review output

Report findings in priority order. For each finding include:

1. Endpoint and location (path, method, schema, or document section).
2. Trigger or scenario that exposes the problem.
3. Consequence for consumers, security, or operations.
4. Suggested fix or decision to make.
5. Verification step (test, example, or spec check).

If no defects are found, state what was reviewed, which checks ran, and any remaining assumptions or unverified areas. Skip stylistic preferences unless they create real inconsistency or contract risk.
