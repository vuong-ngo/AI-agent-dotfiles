# Authorization and access control

Authorization decides whether an authenticated subject may perform an action on a specific resource. It is the control most often missed at the object level. Every request needs a server-side decision, and the default answer must be no.

## Core principles

- **Default deny:** allow only what is explicitly permitted. New endpoints and roles should start with no access.
- **Server-side enforcement:** enforce in the layer that owns the data. Hiding buttons, client-side checks, and gateway-only checks are not authorization.
- **Check every request and every object:** method-level permission is not enough; verify permissions on the specific record, tenant, or field.
- **Use verified identity:** derive the subject and tenant from the authenticated session or verified token, never from request bodies, query parameters, or arbitrary headers.
- **Fail closed:** if the policy engine or permission lookup errors, deny the request and log the failure.
- **Keep it simple and testable:** a small, explicit policy with thorough tests is safer than a complex rule system nobody understands.

## Decisions and models

A complete check answers four questions:

- **Subject:** who is calling (user, service, role, tenant membership, attributes)?
- **Action:** what operation (read, create, update, delete, approve, export, impersonate)?
- **Resource:** which object or collection, including its owner and tenant?
- **Context:** which tenant, environment, time, IP, or risk signals matter?

Common models:

- **Role-based access control (RBAC):** roles map to permissions. Good for coarse, stable responsibilities. Roles can become unwieldy when access depends on ownership or attributes.
- **Attribute-based access control (ABAC):** policies evaluate subject, resource, action, and environment attributes. Flexible but easy to make inconsistent.
- **Relationship-based access control (ReBAC):** authorization derives from relationships such as owner, member, or parent. Useful for sharing and hierarchical resources.

Use the simplest model that fits the product. Whatever the model, keep policies in code or a reviewed configuration, centralize them, and test them. Avoid scattering inline role checks across handlers.

## Enforcement points

- Route or handler authorization checks that the subject may invoke the operation.
- Service or domain layer checks that the subject may act on this specific resource.
- Data access layer scoping that limits queries to the subject's tenant and permitted rows.
- Defense in depth: a missing check in one layer should not expose data in another.

Requirements:

- Every endpoint and background operation should have an explicit authorization rule. Use a route inventory or test that fails when a new route lacks a policy.
- Middleware that authenticates a request must not assume the user is authorized for all resources that appear later in the handler.
- Batch, search, export, and reporting endpoints need per-item or per-scope checks. Returning aggregate data from the whole tenant or database is a leakage path.
- Deny by default for unknown roles, missing permissions, and malformed policy input.

## Object-level authorization and IDOR

Insecure direct object reference (IDOR) and broken object-level authorization occur when an API fetches a record by a client-supplied identifier without checking whether the caller may access that specific record.

Defensive pattern:

1. Read the subject and tenant scope from the verified session.
2. Query the record with the scope applied, for example by including the tenant or owner condition in the query.
3. If no record is found, return the chosen not-found or forbidden response without revealing existence.
4. Re-check any attribute-based rule on the loaded object.
5. Apply changes to the loaded, authorized object only.

Additional rules:

- Do not fetch by ID first and rely on a client-side permission check or a separate UI page guard.
- Treat unguessable IDs as convenience, never as authorization.
- For nested routes, confirm that the child belongs to the parent resource and that the caller may access both.
- Verify referenced IDs in writes. Attaching a file, user, or payment method from another tenant must fail.
- For bulk operations, authorize every item or the entire requested scope. Partial success must report per-item results without exposing unauthorized items.

## Multi-tenant isolation

- Put tenant identity in the authenticated context, not in a request field that can be changed.
- Include the tenant condition in every query, unique constraint, cache key, background job, queue message, and export.
- Test with two tenants and verify that no read, write, search, count, or side channel crosses between them.
- Validate object relationships across tenants: a record referenced by ID must belong to the same tenant.
- Cache and CDN layers must vary by tenant or avoid caching authorized data entirely.
- Admin and support tools that cross tenants need separate, audited permissions and should not share the same code path without explicit scoping.

## Role changes, mass assignment, and privilege escalation

- Bind request data to explicit allowlisted fields. Never assign whole request objects to models that contain role, owner, tenant, balance, or status fields.
- Mark server-controlled fields read-only in serializers and schemas.
- Require stronger authorization to assign or change roles, permissions, and tenant membership. Prevent users from granting themselves or others permissions they do not hold.
- Check both the current and the requested state during a change, for example cannot-remove-last-admin and cannot-escalate-beyond-own-role rules.
- Restrict role grants by scope when roles are tenant-specific.
- Protect admin routes separately and consider step-up authentication and audit logging.
- Guard state transitions: who may approve, publish, refund, cancel, or delete, and whether separation of duties requires a different actor.
- Impersonation features need explicit permission, are visible to the target, are time-limited, and are heavily audited.

## Tokens, scopes, and service identities

- Scopes express delegated permission, normally coarse. They do not replace object-level checks in the resource server.
- Validate token audience so a token minted for one service cannot be replayed against another.
- Do not trust role or tenant claims from unverified tokens. Validate signature, issuer, audience, and expiry before reading any claim.
- Long-lived tokens can carry stale permissions. Prefer short lifetimes, token versioning, revocation checks, or server-side lookup where immediate changes matter.
- Service accounts and background jobs need their own least-privilege identities. Do not run them with a shared superuser credential.
- When a service acts on behalf of a user, keep the user subject attached end to end. A service that can fetch any resource by ID becomes a confused deputy if it does not enforce the original caller's permission.

## Denial, errors, and enumeration

- Pick a consistent policy for inaccessible resources: `403` when the caller may know the resource exists, or `404` to hide existence. Do not mix them in a way that reveals protected resources.
- Error bodies should not include details such as owner IDs or internal permission names.
- Pagination totals, search suggestions, and validation errors can leak the existence or attributes of records the caller cannot access. Apply the same scope to them.
- Rate-limit authorization-sensitive endpoints such as invitation acceptance, sharing, and admin user lookup.

## Audit and verification

- Log authorization denials and privileged actions with actor, tenant, action, target, outcome, and request ID. Avoid logging sensitive resource contents.
- Alert on repeated denials, role changes, and cross-tenant attempts.
- Build an authorization test matrix for every resource: role or permission, ownership, tenant, action, and expected result.
- Include negative tests for every endpoint: unauthenticated, wrong role, wrong owner, wrong tenant, and malformed subject or resource IDs.
- Re-run the matrix after adding roles, changing policies, or adding nested resources.
- Review generated route lists in CI and flag any endpoint without an authorization test or policy declaration.

## Anti-patterns to reject

- Checking a permission in the client and assuming the server is safe.
- Using the presence of an ID or valid token as proof of access.
- Trusting a tenant or user ID from a header, query parameter, or body.
- One global admin flag used as a shortcut for object-level checks.
- Role checks duplicated inconsistently in handlers instead of a reviewed policy layer.
- Superuser database credentials used by the application for all operations.
- Disabling authorization checks to make a test or local setup pass.
