# runtime-lifecycle Specification

## Purpose

Defines when a server can serve protected requests and how it manages shared resources.

## Requirements

### Requirement: Health and policy
The service SHALL distinguish liveness from readiness and preserve the last successful block list.

#### Scenario: Policy has never loaded
- **WHEN** a configured block list cannot be read on startup
- **THEN** readiness and protected requests return 503 while liveness succeeds

#### Scenario: Shared request policies
- **WHEN** traffic exceeds a configured request budget
- **THEN** requests are rejected with 429 and a retry interval

### Requirement: Storage consistency
Repositories SHALL hold locks until the caller's transaction ends and enforce declared relational constraints.

#### Scenario: Aborted transaction
- **WHEN** a service fails after a locking read and multiple writes
- **THEN** all its writes roll back and the locks are released

### Requirement: Shared resource lifetime
The service SHALL isolate request dependencies and share process resources across requests.

#### Scenario: Fallback cache
- **WHEN** a request increments a temporary value stored by an earlier request
- **THEN** the new value retains its original expiration time

### Requirement: Response compression
The server SHALL compress eligible buffered responses on negotiation.

#### Scenario: Configurable encoding
- **WHEN** a buffered GET is eligible and the client accepts several enabled codecs
- **THEN** the factory-selected utility honors quality values and uses the configured order for ties
- **AND** the response varies by Accept-Encoding and carries the correct length
- **AND** an explicit refusal of every representation returns HTTP 406

#### Scenario: Streamed response
- **WHEN** a client accepts Brotli and requests a stream
- **THEN** chunks pass through without buffering for compression

### Requirement: Writable dependencies
The service SHALL verify database write permission and bound storage probes.

#### Scenario: Writable dependencies
- **WHEN** the runtime role only has read access
- **THEN** readiness fails while liveness succeeds

### Requirement: Mounted deployments
The service SHALL apply the same route policies under an ASGI prefix and at root.

#### Scenario: Mounted deployments
- **WHEN** an operation is mounted under a prefix
- **THEN** its probe exemptions, permissions and size limits remain consistent

### Requirement: Shared quotas
The limiter SHALL charge only accepted quota checks across all applicable buckets.

#### Scenario: Shared quotas
- **WHEN** a user has exhausted their budget
- **THEN** rejecting the request does not consume another bucket

### Requirement: Bound optional dependencies
Scanning and configured policy reads SHALL complete or fail within bounded time and policy refresh intervals SHALL allow healthy reads to stay fresh.

#### Scenario: Scanner stalls
- **WHEN** the scanner stalls during writes and socket teardown
- **THEN** the request fails without publication and releases capacity

### Requirement: Test operational quotas
Every supported production entry point MUST enforce release policy and preflight MUST demonstrate shared quota enforcement.

#### Scenario: Limited Redis permissions
- **WHEN** the quota service can run a constant script but cannot charge a budget
- **THEN** preflight fails even if worker-local limits are available

### Requirement: Bounded Redis shutdown
The application SHALL retry closing its own Redis clients once after a Redis close timeout. It SHALL preserve caller ownership of injected cache clients and propagate persistent errors and cancellation.

#### Scenario: Temporary delay
- **WHEN** closing an owned client times out once and the next close succeeds
- **THEN** shutdown completes without replaying application requests

#### Scenario: Persistent failure
- **WHEN** a client times out on both close attempts
- **THEN** shutdown surfaces the error and still attempts the remaining cleanup

### Requirement: Client reference ID
Every HTTP API request SHALL carry exactly one valid X-Reference-ID. Service logs SHALL identify their module and include the client reference and server transaction URN.

#### Scenario: Missing or invalid client reference
- **WHEN** the ID is missing, repeated, empty or malformed
- **THEN** middleware returns HTTP 400 before executing the operation

#### Scenario: Accepted client reference
- **WHEN** the ID is valid
- **THEN** request state, downstream layers, logs and response headers share the client reference while the server generates its own transaction URN

#### Scenario: Correlation metadata
- **WHEN** a client supplies a verified X-Device-Fingerprint and optionally Idempotency-Key
- **THEN** state retains the verified device ID and optional retry key, logs use keyed digests, and X-Idempotency-Key is ignored

#### Scenario: Response headers
- **WHEN** a request succeeds or fails
- **THEN** X-Transaction-ID and X-Transaction-URN carry the server transaction ID and X-Reference-ID and X-Reference-URN carry the validated reference or an empty value

### Requirement: Production safeguards
The service SHALL protect sensitive correlation fields in logs and isolate replay by caller.
Coalesce concurrent scanning, check tenant isolation and expiry, and automate local adversarial verification.

#### Scenario: Request logging
- **WHEN** a caller supplies a device fingerprint and idempotency key
- **THEN** log records use keyed digests and the original request state is available to business logic

#### Scenario: Separate callers
- **WHEN** two identities present the same idempotency key
- **THEN** neither identity receives the other identity's replay

### Requirement: Signed HTTP device context
The request middleware SHALL verify exactly one X-Device-Fingerprint and retain matching request and reference identifiers before and after authentication.

#### Scenario: Untrusted device
- **WHEN** a fingerprint is missing, duplicated, malformed or incorrectly signed
- **THEN** return HTTP 400 before dispatch without logging the supplied value

#### Scenario: Authenticated device
- **WHEN** a verified request authenticates without an idempotency key
- **THEN** post-validation context carries the verified identity and preserves the original correlation fields

### Requirement: URN-based request logging
Lattice SHALL omit fields ending in _id from shared request logging and preserve the authenticated tenant claim.

#### Scenario: Distinct tenant and user
- **WHEN** a signed request authenticates with a distinct tenant
- **THEN** log urn, reference_urn, user_urn, tenant_urn and user_type_code without substituting the user for the tenant

### Requirement: Inherited layer logging
Factory, service, exception, dependency, decorator, model, repository, configuration, middleware and constant layers SHALL inherit ILayer.

#### Scenario: A model is logged
- **WHEN** a stored row has its own URN
- **THEN** the logging context uses the request URN and preserves the row identity

### Requirement: Application entry point
Lattice SHALL construct its FastAPI application using app.Application.

#### Scenario: Application initialization
- **WHEN** production startup, local startup or a test constructs Application
- **THEN** preserve the existing routes, lifecycle, configuration and dependency overrides

### Requirement: Package boundaries and conventions
Every Python package SHALL expose its local interface through __init__.py and define it in abstraction.py. Nested interfaces SHALL inherit their immediate parent interface.

#### Scenario: Checking an import block
- **WHEN** a Python source file is checked
- **THEN** require direct imports followed by standard-library from imports, third-party from imports and local from imports in sorted groups separated by blank lines

### Requirement: Request routing rules
The architecture rules SHALL document the responsibility of each layer and the mandatory inbound and outbound paths.

#### Scenario: Adding a use case
- **WHEN** a developer adds an endpoint
- **THEN** dispatch through middleware, controller validation, orchestration and services, restrict database operations to repositories using models, and return through the controller and middleware

### Requirement: Enforced request boundaries
Middleware SHALL reach repositories through services. Controllers SHALL own endpoint responses. Database statements in request processing SHALL run in repositories.

#### Scenario: Processing a protected operation
- **WHEN** a middleware policy or audit needs persisted information
- **THEN** the middleware calls a service which accesses the repository

#### Scenario: Completing an endpoint
- **WHEN** orchestration completes
- **THEN** the controller returns the public response without consulting storage directly

### Requirement: Declared operations and agent access
Business controllers SHALL use @api with an APIDTO. APIDefinitionDTO SHALL validate enabled operations. Agent tools SHALL require explicit permission.

#### Scenario: Duplicate operation
- **WHEN** two enabled definitions have the same operation ID or method and path
- **THEN** application assembly fails

#### Scenario: Disabled agent access
- **WHEN** a caller requests an operation without a permitted agent action
- **THEN** the operation is unavailable as an MCP tool

### Requirement: Factory-backed layer composition
The application SHALL assemble middleware through its factory and supply dependencies through the corresponding model, repository, service, orchestrator, utility, DTO and exception factories.

#### Scenario: Two application instances
- **WHEN** requests use different application dependencies
- **THEN** state and overrides remain local and newly constructed payloads and errors are independent

#### Scenario: Request lifecycle
- **WHEN** a request succeeds or fails
- **THEN** the stack preserves security checks, audit behavior, correlation and cleanup

### Requirement: Bounded HTTP overload and recovery
The worker SHALL bound active handlers independently from open sockets. It SHALL return a
correlated retryable refusal for a valid HTTP request when all handler slots are in use.

#### Scenario: Concurrent requests exceed available handlers
- **WHEN** every request slot is busy and a verified client submits another HTTP request
- **THEN** the worker replies with 503 and a retry interval before dispatching the operation
- **AND** the slots become available again on completion, failure or cancellation

#### Scenario: Connection pressure
- **WHEN** another socket arrives at the connection limit
- **THEN** the worker closes the new socket and existing connections remain usable

#### Scenario: Isolated capacity measurement
- **WHEN** the local benchmark runs without an explicit server port
- **THEN** each step uses a disposable loopback worker and fresh device credentials
- **AND** the benchmark separates successful latency from rejections, checks recovery and reports a failing step when no reads succeed
