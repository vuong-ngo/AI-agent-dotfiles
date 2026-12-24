---
name: api-design
description: Design or review HTTP and JSON APIs with clear resources, schemas, error contracts, auth, pagination, versioning, and OpenAPI tests. Use when defining new endpoints or changing an existing API.
---

# API design

Use this skill to design a new HTTP/JSON API or change an existing contract. It favors REST over HTTP semantics and covers when GraphQL or gRPC fit better. For application hardening outside the API contract, use `secure-coding`; for library or framework syntax, load `docs-research`.

## Ground rules

- Treat the API as a long-lived contract: consumers depend on field names, status codes, error shapes, and timing.
- REST-first for resource-oriented services exposed over HTTP. Choose GraphQL when clients need flexible selection over a graph of related data and many client shapes must be supported. Choose gRPC for internal service-to-service calls that benefit from compact schemas, streaming, or low overhead. Explain the tradeoff in the design.
- Reuse conventions already in the codebase or an established style guide before inventing new ones. Read existing endpoints and clients first.
- Prefer standard HTTP semantics and media types over custom envelopes and status-code-200-everything.
- Examples must match schemas. Do not paste secrets, real tokens, real customer data, or production URLs into specs or docs.
- Do not change a live API, send test traffic to third parties, or run destructive tests without explicit authorization.

## Workflow

### 1. Identify consumers and use cases

- Name each consumer (browser, mobile, partner, internal service, batch job), the jobs it needs, and the data it exchanges.
- Capture constraints: latency, payload size, request rate, caching, offline or sync behavior, bulk operations, webhooks, pagination depth, auth model, and compatibility window.
- Write the top 3-5 use cases as request/response pairs before designing endpoints.

### 2. Choose the interaction style and model resources

- Start with resources (nouns) and relationships. Avoid RPC verbs in paths unless the operation is a real action that does not map to create, update, or delete.
- Decide resource identity, ownership boundaries, and which collections are nested versus top-level.
- Name endpoints, methods, and query parameters consistently. See [REST and HTTP](references/rest-and-http.md) and [Resources and errors](references/resources-and-errors.md).

### 3. Define schemas and examples

- Define request and response schemas separately. Mark required fields, formats, constraints, nullability, and default behavior.
- Use stable types: RFC 3339 UTC timestamps, opaque string IDs, minor-unit integers with currency codes for money, and explicit enums with an evolution plan.
- Include at least one realistic success example and one error example per operation. Keep examples in sync with tests.

### 4. Assign status codes and a consistent error contract

- Use the narrowest correct status: 200/201/202/204 for success; 400/401/403/404/405/409/412/415/422/429 for client problems; 5xx for server faults.
- Define one machine-readable error envelope across the API (`application/problem+json` is a good default) with a stable code, human-readable message, field-level details, and a request or trace ID.
- Map internal exceptions at the boundary. Never return stack traces, SQL errors, internal hostnames, or raw library messages.
- See [Resources and errors](references/resources-and-errors.md) for naming, validation, and error examples.

### 5. Enforce authentication and authorization at the boundary

- Specify who calls each endpoint (user, service, admin), how the caller is authenticated, and which scopes or roles are required.
- Check object-level and tenant-level authorization on the server for every request; scopes alone are not enough.
- Choose token or key formats, lifetimes, rotation, rate limits, CORS policy, and TLS requirements explicitly.
- Never put credentials, tokens, or sensitive data in URLs, logs, or error details.
- See [Auth and security](references/auth-and-security.md).

### 6. Specify collection behavior

- Pick one pagination style: cursor or keyset for large or changing datasets; offset and limit only when random access or small stable datasets justify it. Define defaults, maximum limits, ordering, and whether totals are available.
- Define filtering and sorting fields with allowlists, operators, defaults, and validation rules. Require a deterministic sort order with a unique tie-breaker.
- For unsafe or retryable writes, specify idempotency keys, replay behavior, retention, and conflict handling.
- For concurrent updates, define optimistic concurrency with ETags and `If-Match` or version fields, plus the conflict status.
- See [Pagination and concurrency](references/pagination-and-concurrency.md).

### 7. Plan versioning and evolution

- Prefer additive changes. List the changes that break consumers and how a new major version would be introduced.
- Pick one versioning strategy for the API and document it. Plan deprecation, sunset dates, communication, and a migration window for each breaking change.
- State the compatibility rules clients can rely on (for example, unknown response fields must be ignored).
- See [Versioning and evolution](references/versioning-and-evolution.md).

### 8. Document with OpenAPI and prove the contract

- Write or update an OpenAPI document for every operation, including errors, auth schemes, examples, constraints, and deprecation status.
- Add contract tests that validate real responses against the schemas and cover negative cases (missing fields, wrong types, 401/403/404/409/429, idempotency replay, pagination edges).
- Keep the spec, mock examples, and tests generated from or checked against the same source.
- See [OpenAPI and testing](references/openapi-and-testing.md).

### 9. Review the design

- Walk the [review checklist](references/review-checklist.md) before implementation, before release, and on contract changes.
- For an existing API review, report concrete findings with endpoint, trigger, consequence, and a fix or verification step. Skip naming and style preferences unless they cause real inconsistency.

## Definition of done

- Consumers and use cases are listed, and the REST/GraphQL/gRPC choice is justified.
- Every endpoint has method, path, auth, request schema, response schemas, status codes, error cases, and examples.
- Pagination, filtering, sorting, idempotency, and concurrency semantics are specified where relevant.
- Versioning and deprecation policy is stated and remains compatible with existing clients.
- Authn/authz, rate limits, CORS, TLS, and secret handling are defined.
- OpenAPI and contract or negative tests cover the contract.
- Framework or library syntax used during implementation was checked against current docs.

## References

- [REST and HTTP](references/rest-and-http.md)
- [Resources and errors](references/resources-and-errors.md)
- [Versioning and evolution](references/versioning-and-evolution.md)
- [Auth and security](references/auth-and-security.md)
- [Pagination and concurrency](references/pagination-and-concurrency.md)
- [OpenAPI and testing](references/openapi-and-testing.md)
- [Review checklist](references/review-checklist.md)
