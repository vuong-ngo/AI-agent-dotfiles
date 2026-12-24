# Resources and errors

Good resource design makes an API predictable; a good error contract makes failures actionable without leaking internals.

## Resource naming

- Use plural nouns for collections: `/v1/orders`, `/v1/customers`, `/v1/invoices`.
- Use a single resource path with an identifier for one item: `/v1/orders/{order_id}`.
- Keep names lowercase and kebab-case when a name has multiple words: `/v1/shipping-labels`.
- Do not mix nouns and verbs for CRUD. Prefer `POST /v1/orders` over `POST /v1/createOrder`.
- Use query parameters for filtering, sorting, searching, and pagination, not path segments.
- Do not expose file extensions or transport details in paths such as `/v1/orders.json`.
- Be consistent about singular versus plural and about ownership paths across the whole API.

## Identifiers

- Treat identifiers as opaque strings in the contract, even if they look like numbers.
- Avoid exposing sequential auto-increment keys when enumeration is a concern. UUIDs, ULID-style IDs, or prefixed IDs are common alternatives; verify library support and storage costs.
- Prefix IDs (`ord_`, `cus_`) when it helps debugging and log correlation. Never let clients parse the prefix as authorization or business data.
- A hard-to-guess identifier is not an authorization control. Always check ownership and permissions on the server.

## Relationships and nesting

- Nest a resource under its parent only when the child cannot be meaningfully addressed without the parent, or when the relationship is strong ownership: `/v1/customers/{customer_id}/orders`.
- Limit nesting to one or two levels. Deep paths become brittle and duplicate access control rules.
- For many-to-many or loosely coupled entities, expose top-level collections with filter parameters: `/v1/orders?customer_id=...`.
- Decide how to represent relationships in responses. Common options are a related ID field, an embedded summary object, or a `links` object with URIs. Follow one convention.
- If you support expansion (`?expand=customer`), document allowed fields, depth limits, defaults, and behavior for missing or unauthorized related resources.
- Do not return full related resources by default if that creates large payloads or leaks fields the caller cannot access.

## Actions that are not CRUD

Some operations are genuine actions: cancel an order, submit an invoice for approval, resend a verification email.

- Prefer a small action endpoint on the resource: `POST /v1/orders/{order_id}/cancel`.
- Model the action as a sub-resource when it needs its own lifecycle, request body, or history: `POST /v1/orders/{order_id}/cancellations` returning a cancellation resource.
- Use `POST` for actions unless the action is naturally safe and side-effect free.
- Document allowed state transitions, the response for an already-applied action, and conflict status codes (`409`).
- Do not create untyped catch-all endpoints such as `POST /v1/orders/{id}/actions` with a free-form action string.

## Representations and field design

- Define request and response schemas separately so internal fields cannot be mass-assigned or accidentally serialized.
- Mark fields as required, optional, nullable, or read-only. Document defaults and server-generated values.
- Return a stable subset of fields. Do not expose secrets, password hashes, internal flags, or raw provider payloads.
- Use explicit booleans instead of `0`/`1` flags, and explicit status enums instead of ambiguous numbers.
- For timestamps, use RFC 3339 strings in UTC. For dates without time, use an ISO 8601 date such as `2026-01-31` with a documented time zone.
- For money, use an integer minor-unit amount plus currency, for example `{"amount": 1299, "currency": "EUR"}`. Document rounding rules.
- Client parsers should ignore unknown fields. Server request parsers should reject or ignore unknown fields according to a documented policy.

## Error contract

Use one error format for every non-2xx response. `application/problem+json` from RFC 9457 (Problem Details for HTTP APIs) is a solid default:

- `type`: a stable URI identifying the problem type. It should resolve to documentation when your API publishes it.
- `title`: a short, stable, human-readable summary of the problem type.
- `status`: the HTTP status code repeated for convenience.
- `detail`: human-readable explanation for this occurrence. Do not include internal data.
- `instance`: URI reference for this occurrence, typically the request path or a trace reference.
- Extension members: add fields your clients need, such as `code`, `request_id`, and `errors`.

Example validation error:

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/validation-error",
  "title": "Validation failed",
  "status": 422,
  "detail": "One or more fields are invalid.",
  "instance": "/v1/orders",
  "code": "validation_error",
  "request_id": "req_01J7Z3K4M5",
  "errors": [
    {
      "pointer": "/items/0/quantity",
      "code": "out_of_range",
      "message": "Must be between 1 and 99."
    }
  ]
}
```

Example generic server error:

```http
HTTP/1.1 500 Internal Server Error
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/internal-error",
  "title": "Internal server error",
  "status": 500,
  "detail": "The request could not be completed. Retry later if it persists.",
  "instance": "/v1/orders",
  "code": "internal_error",
  "request_id": "req_01J7Z3K4M5"
}
```

Error guidelines:

- Keep one envelope across validation errors, authentication errors, not-found errors, conflicts, and rate limits. Status code and problem `type` distinguish them.
- Provide a stable machine-readable `code` in addition to human-readable text. Clients should branch on codes, not messages.
- For field errors, use JSON Pointer (RFC 6901) in `pointer` for body fields and a clear parameter name for query, path, or header errors. State whether multiple errors are returned and whether their order is stable.
- Do not expose stack traces, SQL, ORM errors, framework names or versions, internal hostnames, file paths, raw third-party responses, tokens, or personal data.
- Log the internal exception with the same `request_id` you return to the caller so support can correlate without public details.
- Keep `title` and problem `type` stable in English so clients and tests can match them. Localize `detail` and field messages only when the API supports `Accept-Language` and keep stable codes unchanged.
- `401` responses should include `WWW-Authenticate`. `429` should include `Retry-After` when known. `405` should include `Allow`.
- For authentication and password-reset failures, avoid messages that reveal whether an account or email exists.
- Do not return error bodies that echo full request payloads or unescaped user input.

## Validation and failure mapping

- Validate every input on the server against an allowlist: type, length, range, format, enum, and required fields. Client-side validation is only a convenience.
- Distinguish malformed requests from semantically invalid ones and map them to `400` or `422` consistently.
- Map common conditions to distinct statuses: missing resource (`404`), duplicate key (`409`), stale precondition (`412`), unsupported media type (`415`), rate limit (`429`).
- Check authorization before exposing whether a resource exists, and apply the chosen `403` versus `404` policy consistently.
- Keep validation messages free of reflected HTML or script. If a web UI renders API errors, HTML-encode them there.
- Limit request size, array length, string length, and nesting depth, and return `413` or `400` with a documented message.

## Error review questions

- Does every documented operation list its error statuses and the error schema?
- Could any error message reveal internals, secrets, or whether another user's resource exists?
- Can a client distinguish a retryable failure from a permanent one by status and code?
- Do validation errors identify the offending field precisely enough for a client to act?
- Are error responses covered by contract tests and examples in the OpenAPI document?
