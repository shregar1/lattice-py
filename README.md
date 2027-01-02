# Lattice (Python)

[Engineering rules, request flow and repository structure](docs/rules.md)

Lattice is a FastAPI backend with an admin document upload API. It runs locally with files and uses PostgreSQL and a private S3-compatible bucket in production.

## Compression and performance utilities

`Settings.from_env()` reads `HTTP_COMPRESSION=br,gzip` and
`HTTP_COMPRESSION_MIN_BYTES=1024` by default. Set `HTTP_COMPRESSION=zstd,br,gzip` to
enable all codecs or `off` to disable compression. Client quality weights take priority.
The server list breaks ties. Explicit refusals are respected. The middleware leaves
streams, partial or encoded responses, cookies, digests and `no-transform` responses
alone. Mark routes that return secrets with `Cache-Control: no-transform`.

```python
from constants.layer.utility import Utility
from factories.utility import UtilityFactory

factory = UtilityFactory()
codec = factory.get_instance(Utility.PAYLOAD_COMPRESSION, algorithms="gzip,br", minimum_bytes=1024)


async def encode_report(body: bytes):
    return await codec.encode(body, ["br, gzip"])
```

The configured `encode` method returns a pair of bytes and the selected coding.
A coding of `None` means uncompressed. A missing pair means the client refused
every available representation. The middleware returns HTTP 406 in that case.
The legacy class methods `pack` and `choose` use the default policy.

| Factory constant | Implementation and scope |
| --- | --- |
| `GZIP`, `BROTLI`, `ZSTD` | Python gzip, the Brotli package and Python 3.14 compression.zstd or zstandard on earlier versions |
| `LOCAL_CACHE` | cachetools TTLCache with LRU eviction and one computation per concurrent key |
| `ACCESS_CACHE` | async-lru for concurrent reads with the same access scope and inputs. Include tenant, principal, permissions and resource version in the key. |
| `RESILIENT_READ` | Tenacity bounds attempts on idempotent reads. Redis GET uses up to two calls in 1.25 s. Three exhausted calls open a five-second cooldown before a single probe. |
| `REQUEST_BUDGET` | Application admission, asynchronous read deadlines and optional adaptive limits |
| `EXPORT` | Write an authorized DuckDB-compatible relation to a new CSV, JSON or Parquet path. Supply the relation from the calling application. |

The GET and HEAD deadline covers time to response headers. `HTTP_READ_TIMEOUT_SECONDS`
defaults to 30. Set it to 0 to disable. Async cancellation propagates to awaiting work.
Running native calls and worker threads may finish later. Writes and started streams
are exempt. `HTTP_ADAPTIVE_TARGET_MS` defaults to 0 for fixed admission. With a
positive target the limit adjusts every 32 successful or timed-out reads, within
the configured hard cap. Changes never evict an admitted request.

The protected metrics endpoint includes Prometheus counters for compression bytes,
operation timings for database checkout and queries, event-loop delay, worker CPU
and resident memory via psutil. OpenTelemetry spans use the configured provider.
An application must configure an SDK and exporter to send spans to a collector.
No collector is contacted by default.

## Local wrk benchmark

Install native `wrk` (`brew install wrk` on macOS). The default command starts a disposable
worker on `127.0.0.1` for each step and issues its own temporary credentials. The worker
receives no live database URLs, signing keys or tokens. Run from the repository root.

```sh
make wrk
make wrk WRK_ARGS="--mode overload -c 64 128 256 512 1024 2048 -t 8 -d 5"
make wrk-stress
make wrk-sockets
```

`make wrk-stress` runs 1, 32, 64, 65, 100, 256, 512, 1,024 and 2,048 connections for
30 seconds each. Use `WRK_ARGS="--dry-run"` to preview the plan. When the requested thread
count does not divide the connection count, the runner uses the largest smaller divisor.

`make wrk-sockets` runs the 256, 512, 1,024 and 2,048 connection steps with eight threads
for 30 seconds each. The service and its isolated worker both use the asyncio
selector loop on every system to accept queued connections in batches. This trades some
throughput for admission under load. For macOS socket budgets above 1,024, a dedicated thread
accepts TCP connections and sends batches to the same asyncio worker. A reservation
counts against the socket cap from acceptance through disconnect, including queue time.
The initial header deadline also starts at acceptance. The default 512-socket service
continues using the regular asyncio listener. The listen backlog is a request to the OS, separate from the
accepted socket limit and the handler limit. The kernel can clamp that request.

Compare the worker's peak admitted sockets with the requested concurrency. The worker
includes preflight and recovery connections in its accepted total. It reports the time
from first admission to peak, capacity refusals, header and idle expirations, closes
without a request, and transport exceptions. The client reports its own errors independently.
Both socket errors and client timeouts fail the run even if the recovery request succeeds.
Run one sweep at a time. Check the `acceptor` field, time to peak and `max_handoff_s`.
Compare the first and last transport error times with the end of the client run. A
reset during teardown is counted separately from a failed client read. Confirm that
`queue_rejected` and `handoff_errors` stay at zero.

The default GET exercises `/health`. Use `--path /ready` to check the disposable app's readiness.
Both probes already have a rate-limit exemption and still require the signed device header.
These probes measure HTTP and middleware behavior. They do not exercise document storage or uploads.

One worker admits 64 simultaneous HTTP handlers and 512 open connections by default.
Set `LATTICE_MAX_IN_FLIGHT` and `LATTICE_MAX_CONNECTIONS` to change these limits together.
An excess request receives a correlated 503 and `Retry-After: 1`. A new connection over the
socket limit closes immediately. The separate upload limit remains in force.

The capacity profile allows at least 512 sockets and reserves 64 spare sockets above the
requested client count when needed. This lets the load generator exercise the 64-handler limit
without exhausting the connection budget first. Use the policy profile to test the normal limits.

```sh
make wrk WRK_ARGS="--policy -c 64 65 512 -d 5"
```

HTTP 429 and 503 responses ask the client to retry later. The server paces immediate retries
on reusable connections for one second after sending the rejection. Above 512 connections,
policy mode can report socket errors because the worker closes surplus connections.

Compare successful requests per second and 2xx latency across steps. The native distribution
mixes successes and rejections. The Lua script also reports separate p50, p95 and p99 values
using echoed request references and histogram bins with 0.5% relative precision. The runner checks a fresh read after each step and exits
nonzero on socket errors, unexpected responses, missing measurements, zero successes or failed
recovery. A 503 alone does not establish that the server recovered.

To use an existing development server, pass `--port 8000` and set `LATTICE_DEVICE_FINGERPRINT`
to an issued credential. Attached steps share the server's limits and configuration.
Readiness may contact its configured stores.

### Compare compression and load profiles

Run `uv sync --locked` before benchmarking. The compression profile uses a disposable
authenticated JSON fixture at `/_bench/payload`. The regular server never registers this
route. Each preflight checks the actual coding and the decoded bytes. The default comparison
requests identity, Gzip, Brotli and Zstandard separately. A configured allowlist also applies
to the isolated worker, so select matching codecs when overriding it.

```sh
make wrk-compression
HTTP_COMPRESSION=gzip make wrk-compression WRK_ENCODINGS="identity gzip"
make wrk-sustained
make wrk-spike
make wrk-soak
```

Normal load fails on any 429 or 503, fewer than `--min-rps` successful requests per second
or a successful p99 above `--max-p99-ms`. Defaults are 1 request/s and 250 ms.
CI uses a 25 request/s floor on the synthetic payload. Overload runs allow controlled
rejections and still fail on socket errors or failed recovery. The spike profile checks
normal load before and after a high-concurrency step on one worker. The soak profile
keeps one worker alive for five two-minute steps. Compare successful latency and CPU
alongside wire bytes. A smaller body alone does not establish a faster response.

## Request headers

Every HTTP API request, including health checks and login where applicable,
must send one `X-Reference-ID`. Use 1–128 ASCII letters, digits or characters
from `._:-`. A missing, duplicate or invalid reference returns HTTP 400.
The server generates a transaction identifier for each attempt and returns it
in `X-Transaction-ID` and `X-Transaction-URN`. Both `X-Reference-ID` and
`X-Reference-URN` echo the validated client reference. Rejected references
produce empty reference headers.

Send exactly one `X-Device-Fingerprint` on every HTTP request, including health
checks and login. Use a server-issued `v1.<32 lowercase hex ID>.<64 lowercase hex HMAC>`.
This credential can be reused until key rotation. It proves issuance only.
It cannot attest physical hardware or replace user authentication.

For local testing, set the following in the server shell before startup.
Provision each client separately and share only its issued credential.

```sh
export LATTICE_DEVICE_HMAC_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
device="$(.venv/bin/python -m utilities.hmac)"
```

Production requires a private 32-byte signing key encoded as 64 hex characters.
Keep it stable across workers and separate from other apps. Without configuration,
development uses a process-local key unsuitable for separate clients.
Set `LATTICE_DEVICE_FINGERPRINT` for the MCP client and mount a separately issued
credential at `/run/secrets/lattice_device_fingerprint` for Prometheus.

`request.state.request_context` starts as `PreRequestContext`. After authentication,
`PostRequestContext` adds trusted user fields. Logs use `urn`, `reference_urn`,
`user_urn`, `user_type_code` and `tenant_urn`. Fields ending in `_id` stay
out of log bindings.
Lattice keeps the original `tenant_urn` claim separate from `user_urn`
and takes `user_type_code` from the verified role claim.
Service accounts can have null IDs. Both DTOs and logs use worker-specific
`hmac-…` digests for the device ID and optional retry key.
These digests cannot be used as device credentials.
Use the transaction URN for tracing. Keep secrets out of reference IDs.

Only `Idempotency-Key` is recognized for retries. This optional header accepts
1–255 characters from `A-Z a-z 0-9 : . _ ~ + / = -` without spaces.

For `POST /api/v1/admin/document/{urn}/upload`, the same tenant and owner
can retry the same key, document URN, normalized filename and file bytes for
24 hours. The server returns the saved metadata without uploading again.
Changing the multipart boundary is safe. After expiry, an existing document
still returns HTTP 409. Apply migration `0005_upload_replay.sql` with the
existing migration runner before deploying PostgreSQL workers.

Keyed successes return `Idempotency-Replayed: false` on the first write and
`true` on retries. Each attempt gets fresh transaction and reference context.
An overlapping write or changed payload returns HTTP 409. Retry an in-progress
request with the same key. Failed writes that roll back leave the key available.

## Run locally

Use Python 3.11 or newer and uv (CI pins uv 0.11.6). From a fresh checkout run

```sh
make install
cp .env.example .env
make simulate
make run
```

Configure your browser to send `X-Reference-ID` and the issued `X-Device-Fingerprint` on loopback requests for both the docs and the schema. Open [the development API docs](http://127.0.0.1:8000/docs). `main:app` loads `.env` and builds the server with `app.Application()`. The `lattice-api` command also runs it. With no service URLs or bucket configured, the development app writes a UUID-named `.bin` object and a `.json` metadata record under `LOCAL_DOCUMENT_DIR`. Signing keys left empty in development are random for each app instance.

The installed equivalent of `make simulate` is `lattice-simulate --strict`. See [Simulation and adversarial testing](#simulation-and-adversarial-testing) for expected results and how to replay failures.

### Try an authenticated upload

For local testing only, stop any existing development server and run this in a fresh shell using the example settings. It creates temporary keys for the server and prints one development token.

```sh
export JWT_SECRET="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export JWT_REFRESH_SECRET="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(48))')"
.venv/bin/python -c 'from utilities.security.jwt import JWTUtility; print(JWTUtility().create_access_token("local-admin", user_type_code="ADMIN"))'
make run
```

Paste the token into **Authorize** in the development docs. Open `POST /api/v1/admin/document/{urn}/upload`, enter a fresh UUID and submit one nonempty multipart field named `file`. The maximum file size is 25 MiB. Supported files are PDF, DOCX, RTF and UTF-8 TXT. File checks verify extensions and basic content structure. Use a separate malware scanner before distributing untrusted documents.

A successful request returns 201 with the document's URN, filename, content type, size and creation time under `data`. Reusing the UUID returns 409. Missing or invalid credentials return 401, disallowed roles return 403 and oversized files return 413. Match `transactionUrn` to the `x-transaction-urn` header and server log when investigating failures.

## Verify changes

`make check` runs import and docstring checks, Ruff lint and format checks, pytest and the strict simulation. Set `LATTICE_TEST_DATABASE_URL` and `LATTICE_TEST_REDIS_URL` **only to disposable test services** to include the integration tests. They create tables and write test data. Without those URLs, the integration tests skip. [CI](.github/workflows/checks.yml) runs both Python 3.11 and 3.13 with PostgreSQL 17 and Redis 7, then tests the installed wheel and minimal distribution outside the checkout's import path. It also runs the docstring check and the 100 adversarial upload cases, and audits the locked Linux dependencies for both Python versions, including optional ones.

## Simulation and adversarial testing

### Simulation engine

Run `make simulate` to exercise the upload API without starting a server.
The [simulation runner](scripts/simulation/runner.py) uses temporary storage and
test signing keys. Its [journeys](scripts/simulation/journeys/) check that an
unauthenticated upload is rejected, an authorized upload saves metadata, and a
duplicate is refused. Strict mode fails on a failed case, an empty suite or an
uncovered operation. A clean run reports `3 passed, 0 failed, 0 uncovered operations`.

### Adversarial testing engine

Run `make adversarial` for import checks, the pytest suite, strict simulation and
[100 seeded upload retry cases](tests/adversarial_uploads.py). Each seed creates
a document in a temporary directory and shuffles six follow-up requests.

| Follow-up request | Required result |
| --- | --- |
| Same payload and key, including the quoted form of the key | HTTP 201, the original response data, a fresh transaction URN and `Idempotency-Replayed: true` |
| Changed content, filename, tenant or key for the same document | HTTP 409 without a replay header |

Each case also checks that only one file and one metadata record remain and that the
stored bytes are unchanged. The full suite needs disposable PostgreSQL and Redis
services for integration coverage. See [Verify changes](#verify-changes) for the
environment variables and check the pytest summary for skips.

Pytest reports the seed in brackets. To reproduce a failure for seed 42, run the
individual case from the repository root.

```sh
.venv/bin/python -m pytest -q 'tests/adversarial_uploads.py::test_retry_journey[42]'
```

## Deploy

The [release runbook](docs/release.md) covers the locked wheel, Linux service, staging checks, promotion and automatic rollback. See also [backups and recovery](docs/backup.md), [monitoring](docs/monitoring.md) and [optional MCP](docs/mcp.md). The manual setup below explains the underlying service requirements.

1. Build the locked runtime with `uv sync --locked --no-editable --extra aws`. Production entry points require `LATTICE_ENV=production`, `LATTICE_STAGE` set to staging or production, a dedicated `METRICS_TOKEN`, shared Redis and an explicit `DOCUMENT_SCAN_POLICY`. Use `required` with `CLAMD_SOCKET` for scanned documents. Reserve `private-only` for isolated documents that will remain inaccessible for processing or distribution. Managed deployments also require `LATTICE_INGRESS_URL`.
2. Configure `DATABASE_URL` with one explicit host and database, and `STORAGE_BUCKET` with a private bucket. Grant the service permission to check the bucket, write and read objects and delete failed uploads. Use workload credentials or both storage key settings. Set `STORAGE_REGION` and, for custom S3 endpoints, `STORAGE_ENDPOINT_URL`. Generic SDK endpoint overrides are ignored to keep the binding consistent.
3. Set independent random `JWT_SECRET` and `JWT_REFRESH_SECRET` values of at least 32 bytes each. Share the appropriate keys with the trusted issuer and across workers. The API expects HS256 bearer tokens and has no public login or token endpoint. Required claims are `sub`, `iss` (default `lattice`), `aud` (default `lattice-api`), `iat`, `exp`, `jti` and `type=access`. Uploads require `user_type_code=ADMIN`. The subject owns the document. Include `tenant_urn` when applying tenant policy.
4. Follow the [first installation and upgrade procedure](docs/release.md#first-installation-or-upgrade-from-an-unmanaged-release). Back up existing data, confirm the migration and runtime targets match, apply migrations and provision the storage binding once. The application needs SELECT on `public.lattice_storage`, SELECT and INSERT on `public.document`, USAGE on its ID sequence and SELECT, INSERT and DELETE on `public.upload_attempt`, plus INSERT on `public.transaction_log` and `public.staff_access_log`. Only the provisioning role should insert the binding. Append numbered migrations and leave released SQL unchanged.
5. Run the ASGI server behind your TLS ingress. For a same-host proxy use `.venv/bin/python -I -m scripts.serve_release` from the installed release. `deploy/nginx.conf` is an example of the ingress. Set `TRUSTED_PROXY_CIDRS` to the ingress addresses that supply client IPs. Set ingress timeouts, rate limits, HTTPS headers and an aggregate request limit with room for multipart overhead. Budget temporary disk and memory for concurrent uploads. Each validated file is read into memory before storage.
6. Check `GET /health` for liveness and `GET /ready` for readiness. Both are public. Readiness returns 503 on failed storage or metadata checks, or before the first configured blacklist load. Test one real staging upload and confirm its object and row before promoting the release. Monitor latency, 5xx responses, policy refresh failures and upload cleanup logs.

For rollback, drain the new workers and restore the previous application release. Keep the additive schema and uploaded objects. Object storage and SQL commit separately. Each PostgreSQL upload reserves a durable key before PUT. Confirmed conflicts clean up only their own object. Uncertain attempts are preserved for reconciliation. Start with `python -m scripts.reconcile_uploads` in report-only mode and follow the [recovery procedure](docs/release.md#reconcile-documents).

### HTTP logging

With `DATABASE_URL` configured, migration `0004_middleware_logs.sql` creates `public.transaction_log` and `public.staff_access_log`. Give the runtime role INSERT on both. Readiness checks these grants. Local development without PostgreSQL uses `middleware.sqlite3` in the configured local document directory. PostgreSQL failures never redirect writes to SQLite.

Each HTTP request other than `/health`, `/ready` and `/metrics` queues a transaction summary with its method, route template or `unmatched`, status, elapsed time, timestamp, transaction URN and available user and tenant identifiers. A bounded worker batches inserts and drains for up to five seconds at shutdown. Overload, database errors or an abrupt shutdown can lose summaries. Each loss increments `lattice_transaction_log_drops_total`. A short status line for every request, probes included, also goes to stderr. Query strings, credentials and bodies are excluded.

Successful admin reads of document metadata, including MCP reads, require a committed staff access row before the response starts. A failed write returns HTTP 500 without the metadata. The row identifies the operation, data kind, document, user, tenant and client IP. Use the response's `X-Transaction-URN` to look up `transaction_urn` in either table. A failed staff write increments `lattice_staff_access_log_failures_total`. Restrict access to both tables and their backups. The supplied `lattice-prune` timer deletes transaction summaries after 90 days and keeps staff access rows unless you pass `--staff-days`.

### Shared quotas and optional services

- **MongoDB** — Setting `MONGO_URL` enables the blacklist and switches config reads to MongoDB. Use `MONGO_DATABASE` to select the database. With provisioning credentials, run `.venv/bin/python -m scripts.provision_blacklist` once for indexes. To import existing JSON configs from a source checkout, run `.venv/bin/python -m scripts.import_configs`. A failed first blacklist read blocks protected requests. Subsequent failures retain the last good snapshot until `BLACKLIST_MAX_STALE_SECONDS` (default 300) elapses. Protected requests and readiness then return 503 until recovery.
- **Redis** — Set `REDIS_URL` for shared cache state. Rate limiting uses `RATE_LIMIT_REDIS_URL`, falling back to `REDIS_URL`. The default upload limit is 100 requests in 60 seconds per IP and per authenticated account. Authentication runs first, so rate-limit unauthenticated traffic at ingress. Probes are exempt. Missing or unavailable Redis results in worker-local state. Use shared Redis for consistent limits across workers. Only accepted quota checks charge budgets. When Redis is configured, coordination operations such as `SET NX` and `GETDEL` propagate connection failures.
- **Providers** — Extras include `aws`, `mcp`, `payments`, `images`, `faker` and `dev`. S3 listings follow pagination and accept a total `max_keys` limit. SQS raises `QueueError` on failure and returns an empty list on an idle poll. Check payment results and reconcile uncertain orders before retrying. LLM selection accepts `provider:model` and comma-separated `LLM_FALLBACKS`. The aliases `anthropic` and `vercel` select `claude` and `vercel_gateway`. A requested JSON schema is validated on each attempt. Stripe checkout verifies the payment URN. Supply the expected `payment_urn` when retrieving a session.

## Fail-safe start and shared helpers

- **Start** — `FeatureUtility` checks the settings first. A missing critical one ends the program with exit code 1 and a list of what to fix. Optional features without settings stay off and are logged. Call `FeatureUtility.require(Feature.EMAIL)` where code cannot go on without one. The caller gets a 503.
- **Compression** — `PayloadCompressionUtility` delegates to the configured Gzip, Brotli and Zstandard utilities. Unpacking stops at a size limit.
- **Attack prevention** — in `utilities/security/`: attempt limits per account and single-use codes, look-alike names, slow patterns, XML and text with blanks.
  - Already connected: request framing, dangerous field names in request DTOs, look-alike email addresses, Word files with a document type, WebSocket cookies without an origin, and the allowed token algorithms.
  - To call where you add the feature: `AttemptGuardUtility` at sign-in, `ExternalIdentityUtility` for OAuth, `SamlAssertionUtility` with a maintained signature library, `GraphQLLimitUtility` before a query runs.
- **Performance** — in `utilities/performance/`: one query for many keys, a cache keyed by who is asking, and a log of slow calls.

## Extend the backend

A request passes through the controller, orchestrator, service, repository and model. See [UploadController](controllers/api/v1/upload.py), [UploadOrchestrator](orchestrator/api/v1/upload.py) and [UploadService](services/upload.py) for a working example. Register a new class in `constants/layer/` and the corresponding factory. Register each API definition, controller and simulation journey together.

FastAPI resolves constructor dependencies per request. Use `app.dependency_overrides` for async test providers or pass `storage=` and `records=` to `Application(Settings(...))`. The application lifespan closes its own clients. Callers own injected resources.

A model with `__tablename__` gets a SQLAlchemy `__table__` from its fields. For example

```python
class Order(IModel):
    __tablename__ = "order"

    id: int
    urn: UUID
    user_id: int = ForeignKeyField(references="public.user.id")
    code: str = StringField(max_length=20)
    total: Decimal = MoneyField()
    note: str | None = TextField(default=None)

    @property
    def entity(self) -> str:
        return "Order"


class OrderRepository(IRepository):
    def __init__(
        self,
        *args: Any,
        order: type[Order] = Depends(ModelDependency(key=Model.ORDER)),
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, model=order, order=order, **kwargs)

    async def list_by_user(self, user_id: int) -> list[Order]:
        order = self.order.__table__
        query = select(order).where(order.c.user_id == user_id)
        return await self.run_query(
            query=query,
        )

    @property
    def entity(self) -> str:
        return "OrderRepository"
```

Pydantic validates models in Python. Column types and checks describe relational constraints such as minimum lengths, numeric bounds, multiples, uniqueness and explicit foreign keys. Mirror them in SQL migrations for direct database writes. Request-specific rules belong on DTOs.

For a locking read followed by a write, use `async with db.transaction():` in the service. Inject the same `PostgresDatabaseUtility` into each participating repository and run the operations in the same asyncio task. Nested transactions use savepoints. A repository lock requires an active transaction.

| Layer | Base class | Interface |
|---|---|---|
| `agents/` | `AgentLayer` | `IAgent` |
| `configurations/` | `ConfigurationLayer` | `IConfiguration` |
| `constants/` | `ConstantLayer` | `IConstant` |
| `controllers/` | `ControllerLayer` | `IController` |
| `decorators/` | `DecoratorLayer` | `IDecorator` |
| `dependencies/` | `DependencyLayer` | `IDependency` |
| `dtos/` | `DTOLayer` | `IDTO` |
| `exceptions/` | `ExceptionLayer` | `IException` |
| `factories/` | `FactoryLayer` | `IFactory` |
| `middlewares/` | `MiddlewareLayer` | `IMiddleware` |
| `models/` | `ModelLayer` | `IModel` |
| `orchestrator/` | `OrchestratorLayer` | `IOrchestrator` |
| `repositories/` | `RepositoryLayer` | `IRepository` |
| `services/` | `ServiceLayer` | `IService` |
| `tests/` | `TestLayer` | `ITest` |
| `utilities/` | `UtilityLayer` | `IUtility` |

## Optional document metadata and MCP

Set `LATTICE_DOCUMENT_READ=true` to enable `GET /api/v1/admin/document/{urn}`. Only the signed-in admin who owns the document in the same tenant can read its metadata. The default remains upload-only. The optional `DOCUMENT_READER` agent can call this read operation through MCP and cannot upload or download files. See [MCP setup and the external sign-in contract](docs/mcp.md).

### Retry protection and local adversarial checks

For keyed uploads, the application claims the tenant, owner, document and key
before file inspection or scanning. An overlapping attempt receives HTTP 409.
The shared Redis lease lasts at most 180 seconds. Storage still checks the
document under a separate lock before writing. Local development without
Redis uses one guard per application. Redis coordination errors return 503.
A committed upload remains replayable after a worker restart.

See [simulation and adversarial testing](#simulation-and-adversarial-testing) for the
upload retry checks and instructions for replaying a failure.

Log correlation fields use keyed digests. The bundled pruning timer retains
90 days of database transaction summaries. Staff audit retention is managed
separately through `scripts.prune_logs --staff-days`. Configure retention for
the system journal and any downstream log store independently.
