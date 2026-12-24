# Input and output

Treat all input as untrusted until validated and all output as unsafe until encoded for its destination context. Most injection and cross-site bugs come from skipping one of those steps or applying the right control in the wrong layer.

## Sources of untrusted input

- HTTP path, query parameters, headers, cookies, and body (JSON, form data, XML, multipart).
- Webhooks, message queues, cron triggers, and events from other services.
- File names, contents, metadata, archives, and uploaded media.
- Third-party API responses and redirects.
- Data read from storage that was originally supplied by users, especially when rendered into HTML, templates, logs, or commands.
- Environment variables, feature flags, and configuration from less-trusted environments.
- Client-side storage and any value the browser sends back, including hidden fields and signed-looking tokens.

## Validation principles

- Validate on the server. Client-side validation is a usability feature, not a security control.
- Prefer allowlists over denylists: define accepted shapes, types, lengths, ranges, and formats rather than blocking known bad strings.
- Decode and normalize once at the boundary, then validate the decoded value. Do not mix decoding and security decisions across layers.
- Enforce limits: request size, string length, array length, nesting depth, file count, and total upload size.
- Validate semantic rules in the layer that owns the data. Reuse a schema validator where the stack supports one, and verify its options through docs.
- Reject or explicitly drop unknown fields. Bind request data to explicit allowlisted fields, never directly to internal models or ORM entities.
- Include an explicit "empty" and "missing" policy. For example, `"role": null` must not silently remove or set an authorization field.
- Return structured validation errors without echoing executable content or internal details.

## Injection families and defensive patterns

| Risk | Unsafe pattern | Defensive pattern |
| --- | --- | --- |
| SQL injection | Building queries by concatenating values or filter names | Parameterized queries or prepared statements; allowlist dynamic column names and sort directions; least-privilege database user |
| NoSQL injection | Passing request objects straight into query operators | Validate types and reject unexpected objects where strings or scalars are expected; build query documents from allowlisted fields |
| LDAP or XPath injection | Embedding input in filter expressions | Escape with the library's filter builder or reject characters outside an allowlist |
| OS command injection | Passing input to a shell command or `eval` | Avoid shells; use process APIs that take an argument array; allowlist executable and arguments; never pass untrusted values as options |
| Server-side template injection | Compiling user input as a template | Keep templates in code; pass user data as variables; use auto-escaping; sandbox only if user templates are a required feature |
| Log injection | Writing raw input into line-based logs | Use structured logging, encode newlines and control characters, and never log secrets or tokens |
| CSV or spreadsheet injection | Exporting user cells such as `=`, `+`, `-`, `@` directly | Neutralize formula-leading cells for spreadsheet exports and document the export format |
| Header injection | Reflecting input into response headers | Use framework response APIs, validate header values, and reject CR/LF |
| Open redirect | Redirecting to a user-supplied absolute URL | Allowlist hosts or require relative paths; map IDs to server-side destinations |
| Path traversal | Joining user input onto a base directory | Do not use user-supplied paths; map opaque IDs to stored file names; canonicalize and verify the result stays under the base directory |

For dynamic SQL identifiers such as sort columns, map the API name to a fixed allowlist in application code. Bound parameters cannot represent identifiers, so allowlisting is the control.

## SSRF and outbound requests

Any feature that fetches a URL controlled by a user, such as webhooks, image importers, link previews, or PDF renderers, is an SSRF surface.

- Avoid fetching user-supplied URLs when possible. Prefer push integrations or preconfigured destinations.
- Allowlist schemes and hosts when the business case permits. Restrict ports.
- Resolve hostnames and block loopback, link-local, private, and cloud metadata ranges. Re-check after DNS resolution and on every redirect; disable redirects or validate each hop.
- Beware of DNS rebinding: pin the resolved address for the connection or use an egress proxy that enforces policy.
- Do not return raw upstream errors or full response bodies to the caller.
- Apply timeouts, response size limits, and content-type checks.
- Run fetchers with a dedicated identity that has minimal network access and no cloud credentials.

## Path and file handling

- Never build a filesystem path from raw user input. Generate a random stored name and keep the original name as metadata only.
- If a user-visible path is required, reject absolute paths, `..` segments, null bytes, and platform-specific separators, then canonicalize and confirm the resolved path is inside the intended directory.
- Check for symlinks where the upload area is writable by others.
- Archive extraction must limit entry count, total uncompressed size, and ratio, and must reject entries that resolve outside the destination directory.
- Serve uploaded files from a separate domain or bucket where possible, with `Content-Disposition: attachment`, a safe `Content-Type`, and `X-Content-Type-Options: nosniff`.

## File uploads

- Enforce size, count, and per-user quota limits before reading the whole body.
- Validate the file type with an allowlist based on actual content inspection where possible, not only the filename extension or client-provided MIME type.
- Rename stored files to server-generated identifiers and store them outside the web root or in object storage.
- Do not execute uploaded files and do not serve them with executable content types.
- Re-encode images when feasible to strip metadata and active payloads.
- Scan untrusted files for malware if the application accepts files from untrusted users.
- Return errors that do not reflect the original filename as HTML.

## Output encoding

Encode output for the context where it lands. One encoding does not protect every context.

| Context | Control |
| --- | --- |
| HTML text | Context-aware HTML escaping by the template engine |
| HTML attributes | Attribute-aware escaping and quote all attribute values |
| URLs and query values | URL-encode values; validate schemes and block script-capable schemes |
| JavaScript data | Serialize safely into a data block or use framework bindings; never interpolate raw strings into script |
| CSS | Avoid user-controlled CSS; if required, allowlist properties and values |
| JSON responses | Use a JSON serializer, set an explicit JSON content type, and avoid JSON embedded in HTML without proper escaping |
| Shell or SQL | Do not build either from strings; use argument arrays or parameterized APIs |
| Logs | Structured encoding, newline neutralization, redaction |
| Spreadsheet exports | Neutralize formula-leading cells |

## Browser-side output risks

- Rely on auto-escaping template engines and framework bindings. Do not bypass them with raw HTML sinks unless the value is trusted and properly sanitized.
- If rich HTML from users is required, sanitize it with a maintained allowlist sanitizer library. Verify its configuration and defaults with current docs. Regular expressions are not a safe HTML sanitizer.
- Avoid evaluating user strings as code. Do not pass untrusted data into `eval`, dynamic script creation, or attribute-based event handlers.
- Validate redirect and link targets. Block unexpected URI schemes before placing them in links.
- Use Content Security Policy as defense in depth, not as the primary XSS control.
- Set `Content-Type` explicitly, include a charset for text, and add `X-Content-Type-Options: nosniff`.
- When embedding JSON in HTML for client bootstrapping, escape characters that can break out of the script context and do not include secrets.

## Deserialization

- Avoid native object deserialization formats for untrusted input, such as language-native binary serializers that can reconstruct arbitrary objects.
- Prefer JSON parsed into explicit schemas and DTOs. Validate the parsed structure before use.
- Use safe YAML loaders and restrict allowed tags. Do not use unsafe loaders on user-controlled content.
- Treat signed or encrypted payloads as untrusted until signature, key, purpose, and expiry are verified.
- Enforce size and depth limits before parsing and handle parse errors without crashing the process.

## Error handling and verification

- Fail closed on security-relevant errors, such as authorization lookup failures or invalid signatures.
- Return generic error messages for unexpected failures and log details server-side with correlation IDs. Do not log full requests containing credentials.
- Add tests for valid input, boundary values, wrong types, oversized input, and the negative security cases relevant to the feature. Use synthetic, safe values.
- Verify that each control is applied at the right layer and not only in the UI or client SDK.
- Check that logs and error pages do not contain secrets or untrusted content that could be interpreted as HTML.
