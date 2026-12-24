# Versioning and evolution

An API changes over time. The goal is to keep existing consumers working while still allowing the API to improve. Prefer compatible, additive evolution and reserve new major versions for unavoidable breaks.

## Additive versus breaking changes

| Change | Usually compatible? |
| --- | --- |
| Add a new endpoint | Yes |
| Add an optional request field with a safe default | Yes |
| Add a new optional response field | Yes, if clients ignore unknown fields |
| Add a new error code or error detail field | Yes, if clients handle unknown codes with a fallback |
| Add an optional response header | Yes |
| Add a new enum value to a request field | Only if validation for existing callers is unaffected |
| Add a new enum value to a response field | Only if clients tolerate unknown values |
| Change a default value or default sort order | No |
| Remove or rename an endpoint, field, parameter, or header | No |
| Change a field's type, format, units, or meaning | No |
| Make an optional request field or parameter required | No |
| Tighten validation, lower maximum page size, shorten token lifetime, reduce rate limits | No, unless clearly documented as non-contractual |
| Change the status code or error code for an existing condition | No |
| Add a new required scope or auth requirement | No |
| Change authentication scheme or token format | No |
| Change behavior of an existing state transition | No |

Rules of thumb:

- Adding a response field is compatible only if you tell clients to ignore unknown fields and your contract tests enforce that tolerance.
- Adding enum values can break strict clients. Either document tolerant enum handling or publish a new version for enum expansions on response fields.
- Loosening validation is usually compatible; tightening it is not.
- Performance limits are part of the contract when clients depend on them. Changing limits silently is a compatibility risk.

## Versioning strategies

| Strategy | Example | Strengths | Costs |
| --- | --- | --- | --- |
| URI path | `/v1/orders` | Visible, simple routing and caching, easy to test | Whole API versioned together unless carefully scoped |
| Media type | `Accept: application/vnd.example.v2+json` | Per-resource granularity, clean URIs | Harder to inspect, needs `Vary: Accept`, client complexity |
| Custom header | `X-API-Version: 2` | Clean URIs | Easy to miss, less discoverable, proxy and cache pitfalls |
| Query parameter | `/orders?version=2` | Easy to add | Pollutes cache keys and logs, easy to omit, generally avoid |
| Date-based or account-pinned version | version per request or account | Fine-grained rollout | Needs mature compatibility tooling and per-change testing |

Choosing a strategy:

- For most public HTTP APIs, a major version in the URI path (`/v1`) is the simplest reliable choice.
- Version only on breaking changes, and use major numbers. Do not create `v1.1` for additive changes.
- Apply the same strategy across the API. Do not introduce a second scheme later without a migration plan.
- For GraphQL, prefer continuous evolution: add fields, deprecate fields with descriptions, and never remove them without a measured migration window.
- For gRPC, use package or service versioning when needed, and follow Protocol Buffers rules for field numbers and reserved fields.
- Document the versioning policy itself: when a new version is created, how long old versions live, and what compatibility clients can assume.

## Deprecation and sunset

A deprecation is a communication and migration process, not just a header.

1. **Decide and record:** identify the replacement, affected consumers, end-of-support date, and owner.
2. **Announce early:** update changelog, docs, developer portal, and direct notices to known consumers. Include migration examples.
3. **Instrument usage:** track requests per version, endpoint, client or key so you can see who still depends on the old behavior. Do not enable deprecation telemetry that exposes secrets.
4. **Signal in the API where practical:** mark OpenAPI operations and schemas `deprecated: true`, and return standard `Deprecation` and `Sunset` response headers where your clients and intermediaries support them. Link to migration docs when possible.
5. **Provide overlap:** run old and new versions in parallel for a documented window that matches consumer expectations and release cycles.
6. **Migrate and remind:** offer migration support, sample code, and staged reminders such as brownouts or warning headers only if the contract allows them.
7. **Remove:** after the sunset date and a final check of telemetry, remove the old behavior and return a clear, documented response for retired versions. Never reuse an old version number or removed field name for different semantics.

Guidelines:

- Do not deprecate and remove in the same release for a public API.
- Keep security fixes available on old versions during the overlap window.
- Publish a migration guide with concrete before/after requests for each breaking change.
- For SDKs, follow semantic versioning and pin compatible API major versions in docs.

## Compatibility testing

- Run contract tests against the current version and any supported older version.
- Diff OpenAPI documents in CI and flag removed fields, changed types, new required fields, changed enums, and changed response codes for review before merge.
- Keep examples for old versions valid so documentation does not drift.
- Use consumer-driven contract tests when several teams consume the same API.
- Add regression tests for every bug fix that changes observable behavior so the intended contract is explicit.
- Record a changelog entry per user-visible change and classify it as additive, breaking, or security.

## Compatibility checklist

- Does the change add only new optional fields, parameters, endpoints, or headers?
- Could existing clients fail if they ignore unknown response fields?
- Did any enum, default, validation rule, limit, status code, or error code change?
- Did authentication, authorization, or rate-limit requirements change?
- Is a new version required? If yes, is the migration path and sunset plan documented?
- Are OpenAPI, docs, examples, changelog, and contract tests updated together?
