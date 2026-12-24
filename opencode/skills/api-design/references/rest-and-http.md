# REST and HTTP semantics

REST is an architectural style; HTTP is the protocol that usually implements it. An HTTP API is easy to use when resources are named consistently, methods keep their standard meaning, and status codes tell the truth.

## What matters in practice

- **Resources and representations:** expose nouns such as orders and invoices; return a representation (usually JSON) rather than exposing storage details.
- **Stateless requests:** each request carries the credentials and context needed to handle it. Server-side sessions are fine, but requests should not depend on a previous request being handled by the same process.
- **Uniform interface:** predictable URI naming, standard methods, standard status codes, and self-descriptive media types.
- **Cacheability:** label responses so clients and intermediaries can cache safely.
- **Layered system:** clients should work through gateways, proxies, and load balancers without special knowledge.

## Choosing an interaction style

| Need | Prefer |
| --- | --- |
| Resource CRUD, HTTP caching, broad or public clients | REST over HTTP and JSON |
| Client-shaped reads over a graph, several frontends, avoiding over-fetching | GraphQL, with query depth and complexity limits and persisted queries where possible |
| Internal service calls, streaming, compact typed contracts, low overhead | gRPC with Protocol Buffers |

REST, GraphQL, and gRPC can coexist. Document why the style was chosen rather than switching styles per endpoint without a reason. For GraphQL, plan for authorization at field/resolver level and cost limits; for gRPC, define compatibility rules for field numbers and messages.

## Methods

| Method | Safe | Idempotent | Typical use |
| --- | --- | --- | --- |
| `GET` | Yes | Yes | Read a resource or collection |
| `HEAD` | Yes | Yes | Read response headers without a body |
| `OPTIONS` | Yes | Yes | Capabilities or CORS preflight |
| `POST` | No | No | Create in a collection, search with large input, or trigger an action |
| `PUT` | No | Yes | Replace a resource at a client-known URI, or upsert if documented |
| `PATCH` | No | Not guaranteed | Partial update; idempotent only if designed so |
| `DELETE` | No | Yes | Remove a resource |

- **Safe** means no intended state change at the origin. Logging and metrics are allowed; charging a card or sending an email is not safe.
- **Idempotent** means repeating the request has the same intended effect as sending it once. The response may differ (for example, the first `DELETE` returns 204 and the second returns 404 or 204 by policy). Document which behavior you choose.
- Do not use `GET` for changes, even convenient ones such as links that unsubscribe or confirm. Prefer `POST` with an explicit action or a confirmation page.
- `PATCH` needs a defined document format. Common choices are JSON Merge Patch (RFC 7396) and JSON Patch (RFC 6902); state which one is accepted and how `null` and missing fields behave.
- Return `405 Method Not Allowed` with an `Allow` header for methods that exist on the path but are not supported.

## Status codes

| Code | Use for |
| --- | --- |
| `200 OK` | Successful read or update with a response body |
| `201 Created` | Resource created; include a `Location` header and a body if useful |
| `202 Accepted` | Work accepted asynchronously; include a way to check progress |
| `204 No Content` | Success with no body, such as `DELETE` or an empty `PUT` |
| `301` / `308` | Permanent redirect; `308` preserves the method and body |
| `304 Not Modified` | Conditional `GET` or `HEAD` matched the validator |
| `400 Bad Request` | Malformed syntax, invalid JSON, or wrong parameter type |
| `401 Unauthorized` | Missing or invalid authentication; include `WWW-Authenticate` |
| `403 Forbidden` | Authenticated but not allowed to perform the action |
| `404 Not Found` | Resource does not exist or is intentionally hidden |
| `405 Method Not Allowed` | Method not supported on this path; include `Allow` |
| `406 Not Acceptable` | Cannot produce an acceptable representation |
| `409 Conflict` | State conflict, duplicate, or idempotency key mismatch |
| `410 Gone` | Resource permanently removed and the API chooses to advertise it |
| `412 Precondition Failed` | `If-Match` or `If-None-Match` precondition failed |
| `413 Content Too Large` | Request body exceeds the documented limit |
| `415 Unsupported Media Type` | Request `Content-Type` is not supported |
| `422 Unprocessable Content` | Well-formed request fails validation or business rules |
| `428 Precondition Required` | Server requires `If-Match` and the client omitted it |
| `429 Too Many Requests` | Rate limit exceeded; include `Retry-After` |
| `500 Internal Server Error` | Unhandled server fault; return a generic error body |
| `502`, `503`, `504` | Bad upstream response, temporary unavailability, or upstream timeout |

Guidelines:

- Do not return `200` with an error payload, or `500` for client mistakes.
- Use `401` for authentication problems and `403` for permission problems. Reauthentication challenges belong in `WWW-Authenticate` with `401`.
- Choose and document a convention for `400` versus `422`. One common rule is `400` for malformed or structurally invalid requests and `422` for semantic or business-rule failures.
- Do not leak whether a resource exists when that matters. Returning `404` instead of `403` for inaccessible objects is a valid anti-enumeration policy; apply it consistently.

## Headers and content negotiation

- `Accept` and `Content-Type` carry media types. Use `application/json` for normal payloads and `application/problem+json` for errors.
- `Location` points to the created resource or asynchronous job status.
- `ETag`, `If-None-Match`, `If-Match`, and `Last-Modified` support caching and optimistic concurrency.
- `Cache-Control`, `Vary`, `Expires`, and `Age` control caching. `Vary: Accept, Authorization` matters when responses differ by request headers.
- `Retry-After` accompanies `429` and `503` where a retry delay is known.
- `Authorization` carries credentials; never put credentials in query parameters.
- Standard `Link` headers can carry pagination links.
- If the request has an `Accept` the server cannot satisfy, return `406`; if the request body uses the wrong format, return `415`. Many JSON APIs support only JSON, which is fine if documented.

## JSON conventions

- Use UTF-8 and return a JSON object at the top level rather than a bare array, so fields can be added later.
- Pick one field naming style (`snake_case` or `camelCase`) and use the same style in payloads, query parameters, and documentation.
- Use RFC 3339 timestamps in UTC, for example `2026-01-31T12:00:00Z`. Document precision and time zone rules.
- Treat identifiers as opaque strings. Clients must not parse meaning out of them.
- Represent money with an integer minor-unit amount and an ISO 4217 currency code, for example `{"amount": 1250, "currency": "USD"}`. Do not use binary floating point for money.
- Define whether absent fields and `null` mean the same thing. On updates, distinguish "leave unchanged" from "clear this value".
- Decide how unknown request fields are handled (reject with `400`/`422` or ignore) and document it. Response parsers should tolerate unknown fields.

## Caching and conditional requests

- Only `GET` and `HEAD` are cacheable by default. Mark sensitive or per-user responses `Cache-Control: private, no-store` or equivalent.
- Use `public` caching only for data that is safe to share across users.
- Return an `ETag` for representations that participate in revalidation or concurrency control.
- `If-None-Match` on `GET` can return `304 Not Modified` with no body when the validator still matches.
- `If-Match` on writes enforces optimistic concurrency and returns `412` when it fails.
- Add `Vary` for headers that change the response representation, and never cache authenticated content where another user could receive it.

## Idempotency, retries, and failures

- Safe methods may be retried, but clients should still back off on errors. Retry `429` and `503` only after `Retry-After` or with exponential backoff and jitter.
- `PUT` and `DELETE` are idempotent by contract, which makes retrying after a timeout reasonable. Make sure the server side actually upholds that contract.
- `POST` is not idempotent. For payment, order, and other duplicate-sensitive operations, accept an idempotency key and document replay and conflict behavior. See [pagination and concurrency](pagination-and-concurrency.md).
- A timeout does not tell the client whether the server applied the write. Design clients and endpoints with that uncertainty in mind.
- Return structured errors with stable codes so clients can branch on them instead of parsing messages.

## Common mistakes

- Verbs in paths for ordinary CRUD (`/getOrder`, `/createOrder`), or every operation tunneled through `POST /api`.
- `200` for every outcome, or `500` for validation errors.
- Exposing database column names, internal IDs, or exception text directly in responses.
- Authenticated responses cached publicly, or secrets placed in URLs.
- Treating `idempotent` as "returns the same status every time", which is not required.
- Using `PATCH` without specifying how partial updates merge and how `null` behaves.
