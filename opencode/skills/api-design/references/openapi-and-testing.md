# OpenAPI and testing

The OpenAPI document is the machine-readable contract. Tests keep the implementation honest. Keep both in sync with the deployed behavior.

## What to document

Use OpenAPI 3.1.x unless the project already standardizes on 3.0.x. Check the current specification and tooling support through `docs-research` before writing schemas with version-specific keywords.

Document:

- API title, version, description, and terms or contact links where appropriate.
- Server URLs for each environment, or a server variable pattern. Do not include secrets in server URLs or examples.
- Every path, method, `operationId`, summary, and description.
- Parameters: path, query, header, and cookie, with location, required flag, schema, default, and constraints.
- Request bodies and media types, including `application/json` and patch media types.
- Every documented response, including errors and empty responses, with headers such as `Location`, `ETag`, and `Retry-After`.
- Security schemes and requirements at the global or operation level.
- Reusable schemas, parameters, responses, headers, and examples under `components`.
- Deprecation markers and replacement guidance on deprecated operations or fields.

## Document skeleton

```yaml
openapi: 3.1.0
info:
  title: Orders API
  version: 1.0.0
servers:
  - url: https://api.example.com/v1
paths:
  /orders:
    post:
      operationId: createOrder
      summary: Create an order
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateOrderRequest'
            examples:
              basic:
                summary: One item
                value:
                  items:
                    - sku: SKU-123
                      quantity: 1
      responses:
        '201':
          description: Order created
          headers:
            Location:
              description: URI of the new order
              schema:
                type: string
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Order'
        '400':
          $ref: '#/components/responses/Problem'
        '409':
          $ref: '#/components/responses/Problem'
        '422':
          $ref: '#/components/responses/Problem'
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
  responses:
    Problem:
      description: Problem details error
      content:
        application/problem+json:
          schema:
            $ref: '#/components/schemas/Problem'
  schemas:
    CreateOrderRequest:
      type: object
      additionalProperties: false
      required: [items]
      properties:
        items:
          type: array
          minItems: 1
          maxItems: 100
          items:
            $ref: '#/components/schemas/OrderItem'
    Order:
      type: object
      required: [id, status, created_at, items]
      properties:
        id:
          type: string
        status:
          type: string
          enum: [pending, paid, shipped, cancelled]
        created_at:
          type: string
          format: date-time
        items:
          type: array
          items:
            $ref: '#/components/schemas/OrderItem'
    OrderItem:
      type: object
      required: [sku, quantity]
      properties:
        sku:
          type: string
        quantity:
          type: integer
          minimum: 1
    Problem:
      type: object
      required: [type, title, status]
      properties:
        type:
          type: string
          format: uri
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        request_id:
          type: string
        errors:
          type: array
          items:
            type: object
            required: [pointer, code, message]
            properties:
              pointer:
                type: string
              code:
                type: string
              message:
                type: string
```

## Schema rules

- Define separate request and response schemas. Never expose the persistence model directly, and never reuse a read schema as a write schema if it contains server-controlled fields.
- List required fields explicitly. In OpenAPI 3.1, use `type: [string, "null"]` for nullable values and `null` in enum lists where needed; do not rely on the removed 3.0 `nullable` keyword.
- Use `format` for date-time, date, uuid, uri, and other standard semantic hints where helpful. Validate business rules with `minimum`, `maximum`, `minLength`, `maxLength`, `pattern`, and array bounds, but keep regexes readable and implement matching checks server-side.
- Use `readOnly: true` for fields that only appear in responses and `writeOnly: true` for secrets such as passwords so they never appear in response schemas.
- Set `additionalProperties: false` on strict request schemas if the API rejects unknown fields. Document whether unknown fields are rejected or ignored.
- Use `deprecated: true` on fields or operations scheduled for removal and link to migration guidance.
- Provide realistic `examples` for success and error responses. Examples are documentation, but they can also be validated in tests.
- Avoid unsupported or ambiguous JSON Schema constructs in tools; verify vendor support and check that generated clients behave correctly for optional vs nullable fields.
- Keep one canonical error schema in `components` and reference it from every error response.

## Operation documentation quality

- Describe authentication and required scopes or permissions for each operation, even if a global scheme is defined.
- State idempotency, pagination, filtering, sorting, and concurrency semantics in parameter descriptions or operation descriptions.
- Document all status codes an operation can realistically return, including `401`, `403`, `404`, `409`, `412`, `422`, `429`, and `5xx` where applicable.
- Document headers clients must read, such as `Location`, `ETag`, `Retry-After`, and rate-limit headers you expose.
- Give each operation a stable `operationId`. Treat renames as breaking changes for generated clients.
- Use tags to group operations and `externalDocs` for longer guides rather than full tutorials inside descriptions.

## Contract tests

- Validate every response your tests produce against the response schema in the OpenAPI document. Use a maintained validator library; verify its name, version, and options with `docs-research`.
- Generate tests or validators from the same document the docs are built from, so drift is visible.
- Validate request examples too, and make sure every example matches its schema. Broken examples are documentation bugs.
- Test each documented status code at least once, including error responses and empty bodies.
- Run contract tests in CI against a local test server or ephemeral environment, not production.
- When multiple teams consume the API, add consumer-driven contract tests so a provider change cannot silently break a known consumer.
- Diff OpenAPI documents between branches and fail or flag breaking changes: removed paths, methods, fields, parameters, or enum values; changed types or formats; new required fields; changed defaults; changed error schemas.
- Keep a mock server generated from the spec for consumers, and add a test that the mock and real implementation agree on examples and schemas.

## Negative test matrix

| Case | Expected result |
| --- | --- |
| Malformed JSON body | `400` with problem document |
| Missing or wrong-type field | `400` or `422` according to documented policy |
| Unknown field when strict parsing is enabled | `400` or `422` |
| Missing required field | `400` or `422` |
| Wrong `Content-Type` | `415` |
| Unsupported `Accept` | `406` |
| Missing, malformed, or expired credentials | `401` with `WWW-Authenticate` |
| Authenticated but not allowed | `403`, or `404` under the documented hiding policy |
| Nonexistent resource | `404` |
| Duplicate or state conflict | `409` with stable code |
| Stale `If-Match` | `412` |
| Missing required precondition | `428` |
| Body over size limit | `413` |
| Rate limit exceeded | `429` with `Retry-After` |
| Idempotency key replay with same body | Same status and body as the first response |
| Idempotency key reuse with different body | `409` or `422` with stable code |
| Invalid or expired page token | `400` |
| Page size over maximum | `400` or documented clamping |
| Unexpected internal exception | `500` with generic problem document, no internals |

## Testing workflow

1. Update the OpenAPI document and examples, then run schema linting and example validation before writing code.
2. Add or update contract tests for new success and error cases.
3. Add focused tests for pagination, filtering, idempotency, concurrency, and authorization boundaries when relevant.
4. Run the breaking-change diff against the previous released spec, then publish the spec and changelog with the implementation.

## Review questions

- Does every operation have request and response schemas, error responses, and at least one example?
- Are request and response schemas separate, with server-controlled fields marked read-only?
- Do tests validate real responses against the spec rather than hand-written expectations?
- Are negative cases covered for auth, validation, conflicts, limits, and malformed input?
- Is the mock or generated client built from the same spec version as the docs and server?
- Do framework or validator specifics come from current docs rather than assumptions?
