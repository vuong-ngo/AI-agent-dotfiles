# Pagination and concurrency

Collections and writes need explicit rules. Unclear pagination causes duplicates and missed records; unclear concurrency handling causes lost updates and double charges.

## Pagination models

| Model | Request shape | Use when | Trade-offs |
| --- | --- | --- | --- |
| Cursor / keyset | `?limit=50&page_token=...` | Large, changing datasets; feeds, logs, timeline APIs | No random access; totals are expensive; needs a stable sort order |
| Offset / limit | `?limit=50&offset=100` or `?page=3&page_size=50` | Small or stable datasets, admin tables, random access | Slower at deep offsets; inserts and deletes shift pages and cause duplicates or gaps |
| Time-based | `?since=2026-01-01T00:00:00Z&limit=100` | Append-only event streams | Needs tie-breaking for equal timestamps and a documented lookback overlap |

Choose one model per collection and use it consistently. Do not mix offset and cursor parameters in the same endpoint unless a migration plan requires it.

### Cursor or keyset pagination

- Return an opaque token, for example `next_page_token` or a `next` link. Clients must send it back unchanged and must not parse it.
- The token should encode or reference the last row's full sort key, the sort order, and the active filters. Sign or encrypt it if tampering could change the query beyond validation, and always re-validate on the server.
- Require a deterministic total order with a unique tie-breaker, such as `(created_at DESC, id DESC)`. Without a unique key, rows can be skipped or repeated across pages.
- Document whether new or deleted rows during iteration may appear. Most cursor APIs promise no duplicates for stable data, not a snapshot.
- Reject malformed, expired, or mismatched tokens (for example, a token created for a different filter or tenant) with `400` and a stable error code.
- Do not put sensitive data in the token in readable form. If the token only contains a database ID or offset, consider what an attacker learns from seeing it.

### Offset and limit pagination

- Define whether offset or page numbers start at 0 or 1, and use the same convention everywhere.
- Set a default and maximum `limit`. Reject values above the maximum with `400` or clamp them and document the behavior.
- Cap deep offsets or switch to cursor pagination for deep results, because database offset scans get slower as offsets grow.
- Document that inserts or deletes between requests can shift results. Return a stable sort order even when the client does not specify one.

## Response shape

Pick one collection envelope and use it for every list endpoint:

```json
{
  "data": [
    {
      "id": "ord_01J7Z3K4M5",
      "status": "shipped",
      "created_at": "2026-01-31T12:00:00Z"
    }
  ],
  "next_page_token": "eyJpZCI6Im9yZF8wMUo3WjNLNE01In0",
  "has_more": true
}
```

Guidelines:

- `next_page_token` is `null` or absent on the last page. `has_more` is optional but helps clients avoid an extra request.
- Include `total` only if you can compute it cheaply and accurately. If counts are expensive, provide an approximation, a separate count endpoint, or omit the total and document why.
- You may include `prev_page_token` or `Link` headers with `rel="next"` and `rel="prev"`. Keep link generation consistent with auth and filter parameters.
- Never return an unbounded collection. Every list endpoint must have a documented default and maximum limit.
- Empty results return `200` with an empty `data` array, not `404`.

## Filtering

- Define one syntax for the API. Common choices are direct query parameters (`?status=active&created_after=2026-01-01`) or a bracketed style (`?filter[status]=active`). Do not mix both.
- Allowlist filterable fields and map API names to internal columns or indexes. Never interpolate filter fields, sort fields, or operators into SQL, NoSQL queries, or expressions.
- Document operators: equality, multiple values, inclusive or exclusive ranges, prefix or full-text search. State whether repeated parameters mean AND or OR.
- Define how unknown filters, invalid values, or unsupported combinations behave: reject with `400` with a stable code, or ignore and document it. Rejecting is usually safer and easier to debug.
- Validate types and lengths and bound ranges, especially for date ranges and full-text queries, to protect indexes and prevent expensive scans.
- Document default filters. For example, soft-deleted records are excluded unless `include_deleted=true` is passed by an authorized caller.
- Filtering must respect authorization. A filter must never let a caller read records outside their tenant or ownership scope.

## Sorting

- Allowlist sortable fields and use a clear syntax such as `sort=-created_at` or `sort=created_at:desc`.
- Always append a unique tie-breaker so pages are deterministic. If the client asks for `created_at`, the effective order is `created_at, id`.
- Document the default sort order and whether clients can request multiple sort keys.
- Ensure the sort can use an index or at least does not force an unbounded sort in memory.
- Cursor tokens must encode the full effective sort key, not just the visible field.

## Idempotency keys

Unsafe requests can be retried by clients after timeouts or network failures. Without protection, a `POST` that creates a payment or order can execute twice if the server processed it but the response was lost.

- Use the `Idempotency-Key` request header, a widely used convention based on an IETF draft. Check the current status and define your own exact contract rather than assuming a standard server behavior.
- Require a high-entropy client-generated value, such as a UUID, that is unique per logical operation. Validate length and character set. Reject missing keys on endpoints that require them with `400`.
- Scope keys to the authenticated principal and the operation (method and route) so one customer cannot collide with or probe another's keys.
- Store a request fingerprint (method, route, canonical body hash, and relevant headers) and the resulting status code, response body, and relevant headers. Do not store secrets beyond what is needed to replay.
- On first use, insert the key record with a unique constraint before performing side effects. This makes concurrent duplicate requests race on one insert; the loser returns an in-progress conflict or waits briefly.
- On replay with the same key and matching fingerprint, return the stored status and body. On the same key with a different fingerprint, return `409` or `422` with a stable error code.
- Choose and document retention. The window must cover plausible client retries, for example 24 hours, and cleanup must be reliable.
- Store the key and the business effect in the same transaction where the datastore allows it. If the process crashes mid-request, retries must see a consistent state. Make the underlying operation idempotent as well where possible, such as a unique constraint on the business key.
- Do not apply idempotency keys to safe `GET` requests. They are useful for `POST` and any other operation that is not naturally idempotent.

Example:

```http
POST /v1/payments HTTP/1.1
Authorization: Bearer <token>
Idempotency-Key: 7c9e6679-7425-40de-944b-e07fc1f90ae7
Content-Type: application/json

{"amount": 2500, "currency": "USD", "order_id": "ord_01J7Z3K4M5"}
```

Document the exact behavior for replay, in-progress duplicates, mismatched payloads, and expired keys.

## Optimistic concurrency

Two clients can read the same resource and both send updates. Without a precondition, the second write silently overwrites the first.

- Return an `ETag` header on single-resource reads and on write responses. The ETag can be derived from a version counter, an updated-at value plus hash, or a content hash. Use a strong ETag for write preconditions.
- On updates and deletes that must not clobber concurrent changes, require `If-Match`. Return `412 Precondition Failed` when the validator does not match the current representation.
- If the server requires a precondition and the client omits it, return `428 Precondition Required` with a problem document explaining the requirement.
- Return the new `ETag` on success. Document the conflict status for both ETag-based (`412`) and version-field-based (`409`) designs.
- A version field is an alternative: include `"version": 3` in the resource and require it in updates or expose it through an `If-Match` style header. Reject stale versions with `409`.
- Do not rely on `Last-Modified` alone if sub-second updates matter. It is acceptable for caches when documented but weaker for concurrency control.
- Use database transactions, unique constraints, or compare-and-swap updates to enforce the check atomically. Reading a row, comparing a version in application code, and then writing without a condition is still a race.
- Separate business conflicts (`409`, such as an order already shipped) from stale-write conflicts (`412`, or `409` with a distinct code when version fields are used).

Example:

```http
GET /v1/orders/ord_01J7Z3K4M5 HTTP/1.1
Authorization: Bearer <token>

HTTP/1.1 200 OK
ETag: "v3"
Content-Type: application/json

{"id": "ord_01J7Z3K4M5", "version": 3, "status": "pending"}
```

```http
PATCH /v1/orders/ord_01J7Z3K4M5 HTTP/1.1
Authorization: Bearer <token>
If-Match: "v3"
Content-Type: application/merge-patch+json

{"shipping_address": {"city": "Lisbon"}}

HTTP/1.1 412 Precondition Failed
Content-Type: application/problem+json

{"type": "https://api.example.com/problems/precondition-failed", "title": "Precondition failed", "status": 412, "code": "stale_version"}
```

## Testing collection and write semantics

- Test default and maximum page sizes, first page, middle page, last page, empty result, and invalid tokens.
- Test that inserting or deleting rows does not create duplicates within a single cursor traversal.
- Test filter and sort validation, unknown fields, injection-like values, and authorization scoping.
- Test idempotency: first request, exact replay, different body with the same key, concurrent duplicates, and expired keys.
- Test concurrency: matching `If-Match`, stale `If-Match`, missing precondition, and successful retry after refetching the resource.
- Test behavior of `POST` retries on the client side only where the API contract provides idempotency.
