# Release the document API

The supplied deployment targets a Linux host with systemd and a same-host TLS ingress. Each host runs one worker per service and reports its own metrics. The workflow installs a wheel with the AWS extra and locked, hash-checked dependencies. The separate [MCP worker](mcp.md#deploy-as-a-service) has its own service unit, release root and credentials, and installs from the same bundle.

## Prepare staging and production

Use separate databases, buckets, Redis namespaces, service accounts, host environment files and signing keys. Choose matching infrastructure for staging and production. Before adopting the workflow, verify the networking, retention, restore and traffic assumptions with the operators.

1. Install system Python 3.13, uv 0.11.6 and a PostgreSQL client at least as new as the server. Use a system interpreter visible outside home directories. Create the unprivileged `lattice` service user and a separate release operator. The operator needs write access to `/srv/lattice`, read access to the host deployment files, and permission to restart and stop only `lattice.service`. Keep releases read-only to the service user.
2. Install [lattice.service](../deploy/lattice.service) under `/etc/systemd/system`, reload systemd and enable it. The first activation supplies `/srv/lattice/current`. Bind the ingress to the loopback service on port 8000. Restrict probe and metrics routes to the infrastructure network. Set HTTPS headers, aggregate limits above 25 MiB with room for form overhead, body and upstream timeouts, and an IP limit before authentication. An ingress serving a prefix should strip it upstream and pass the matching `--root-path` to `scripts.serve_release`.
3. Place runtime settings in `/etc/lattice/runtime.env`. Use plain single-line values compatible with systemd and dotenv. Supply the migration role's `DATABASE_URL` and an identical `LATTICE_STAGE` in `/etc/lattice/migration.env`. Use exactly one unquoted line `LATTICE_STAGE=staging` or `LATTICE_STAGE=production` in each file. Both roles must target the same host, port and database. Specify an explicit TCP host (port defaults to 5432), or a hostless URL such as `postgresql://role@/documents?host=/run/postgresql&port=5432` with a single absolute socket directory and port. The only other accepted query setting is `ssl` or `sslmode`. Store neither file in source control. All deployments run migrations using the candidate release's copy of the SQL.
4. Provision database role grants before promotion. Set default privileges for new tables or apply migrations once and grant explicitly. A release whose migration adds a table, such as 0004, fails preflight after migrating and before switching when the runtime role lacks its grants. Running `ALTER DEFAULT PRIVILEGES FOR ROLE <migration role> IN SCHEMA public GRANT INSERT ON TABLES TO <runtime role>` beforehand covers the two log tables. Take a [paired backup](backup.md) before any migration on an existing deployment.
5. Set up [Prometheus, alerts and Grafana](monitoring.md) and test notification delivery. Configure probes per worker and monitor the host's disk, memory, temporary upload space and service restarts.

### Required runtime settings for this workflow

| Setting | Purpose |
| --- | --- |
| `LATTICE_ENV=production` | Enforces production checks in both environments. |
| `LATTICE_STAGE` | Use `staging` or `production` to identify the host. |
| `LATTICE_INGRESS_URL` | Trusted HTTPS origin and optional prefix for this host. Only loopback permits HTTP. Forward Authorization and the two release response headers on `/ready` and disable caching. |
| `DATABASE_URL` | Writable PostgreSQL primary. Grant the runtime role USAGE on schema public, SELECT and INSERT on public.document, USAGE on public.document_id_seq and SELECT, INSERT and DELETE on public.upload_attempt, plus SELECT on public.lattice_storage and INSERT on public.transaction_log and public.staff_access_log (migration 0004). |
| `STORAGE_BUCKET` | Dedicated private bucket. Configure region, endpoint if required, and a workload identity or both storage keys. Verify head-bucket access, put, read and cleanup. The release check creates and deletes a random 32-byte object under `_lattice_checks/`. Configure expiry for interrupted checks and noncurrent versions in this prefix. |
| `REDIS_URL` or `RATE_LIMIT_REDIS_URL` | Shared quotas. Give each deployment a different `REDIS_PREFIX`. Preflight checks that two clients share a quota using the actual limiter script. Ensure the service role can execute the sorted-set, expiry and server-time operations used by the limiter. |
| `JWT_SECRET`, `JWT_REFRESH_SECRET` | Independent secrets with at least 32 bytes of randomness. Configure the matching issuer and audience. See [token claims](../README.md#deploy). |
| `METRICS_TOKEN` | Separate random bearer credential of at least 32 ASCII characters. |
| `DOCUMENT_SCAN_POLICY` | Use `required` and provide `CLAMD_SOCKET` for a private clamd Unix socket. Choose `private-only` only for isolated uploads that will remain inaccessible for processing or distribution. |

Reserve enough capacity for at most `MAX_CONCURRENT_UPLOADS` per worker (default 4). Slots are acquired before form parsing. Excess requests return 503 and Retry-After. Each accepted upload can hold 25 MiB plus parser, decoding and temporary file overhead. PostgreSQL keeps the attempt locked during PUT. The default connection limit is ten per worker, including overflow. Reserve headroom for readiness and other queries. Measure p95 latency and memory with your own file mix before raising concurrency.

### First installation or upgrade from an unmanaged release

1. Drain writes and take a paired backup on an existing deployment. Before migration 0003, use the previous version's backup tool, then use the new restore tool for recovery. Keep the prior executable, service file and settings separately. Start with a clean release root and no `current` or `previous` links. The controller refuses links to installations without a managed digest. Do not create a digest marker for legacy code.
2. Use `install-test` below to install the verified candidate in a temporary directory. Run its printed installation path's `bin/python -I -m migrations --env-file /etc/lattice/migration.env --runtime-file /etc/lattice/runtime.env --stage staging`. Use `--stage production` on production. Supply the grants in the runtime settings table. Grant the audit and backup roles SELECT on public.lattice_storage as well.
3. In a separate provisioning environment, set `DATABASE_URL`, `STORAGE_BUCKET`, the optional `STORAGE_ENDPOINT_URL` and the required storage credentials. The provisioning role needs SELECT on public.document and SELECT and INSERT on public.lattice_storage. Give it bucket and object read access. Confirm the intended destination and run the candidate's `bin/python -I -m scripts.bind_storage --database DBNAME --bucket BUCKET`. For custom storage add `--endpoint URL`. Provisioning verifies existing objects and records the binding once. Deployment preflight requires that binding and never creates it.
4. Deploy the first managed release. If it fails, keep traffic drained and restore the previous service and compatible configuration manually. Automatic rollback becomes available once there is a working managed installation. Subsequent deployments run migrations before activation and retain the existing binding.

### Scanning and tenant ownership

Grant the API process access to the clamd socket. Configure the scanner's stream size to accept 25 MiB, verify its engines and signature updates, and set an alert for scanner errors. While waiting for clearance the API keeps the file in its private request buffer or spool. Rejected files are never written to S3. An unavailable scanner returns 503 and blocks readiness. There is no public download route. Choose a retention period and deletion procedure covering data, noncurrent versions and backups.

Migration 0002 adds tenant ownership and upload reservations. Legacy rows have no tenant and are visible only to the same owner with no tenant claim. Inventory and migrate legacy ownership from an authoritative mapping before enabling tenant-scoped reads. Document UUIDs remain globally unique. Version 0001 is immutable. Do not roll back to code without tenant filters while the optional metadata route is active.

### Rotate signing keys

For a planned rotation, provision new independent current keys on the API and place the old keys in `JWT_PREVIOUS_SECRET` and `JWT_PREVIOUS_REFRESH_SECRET`. Roll out verification support before the external issuer starts signing with the new keys. Check issuer, audience, admin role, tenant and expiry with real staging tokens. Remove the old verification keys as soon as the agreed token lifetime has elapsed and verify rejection. For an emergency revocation, remove the compromised key immediately and require reauthentication. Changing these variables requires restarting every worker.

## Build, promote and roll back

The [release workflow](../.github/workflows/release.yml) is manual and restricted to main. Create protected GitHub environments named staging and production with required production reviewers. Use dedicated trusted self-hosted Linux runners labeled `lattice-staging` and `lattice-production` on the corresponding hosts. Restrict those runners to reviewed deployment workflows. Keep pull request checks on hosted runners.

- **staging** builds one candidate wheel with pinned build tooling and locked requirements. Both Python jobs install that wheel and check the build manifest against its SHA-256 digest. Only a passing bundle reaches the staging host.
- **promote** runs staging first and sends the same artifact to the production job after staging passes. Approve the environment only after checking smoke results, recovery and alert status.
- **rollback-staging** and **rollback-production** check the host's configured stage before executing the previous installation. Database and object data stay intact. Keep the previous environment settings available separately for configuration rollback. While a host runs a release older than its database schema, the daily backup refuses to run. See [backup creation](backup.md#create).

Before rollout, configure the [TLS proxy](../deploy/nginx.conf) to emit one
`Strict-Transport-Security: max-age=31536000; includeSubDomains` header on
every HTTPS response, including errors. Confirm all subordinate hosts support
HTTPS before enabling this policy. Preserve `Cache-Control: no-store` on
authenticated readiness responses. The release check requires this directive
on both paths and the configured HSTS value on HTTPS. Install the proxy
configuration first so a missing header does not trigger rollback.

The workflow verifies the expected manifest digest, checks both environment files before any migration, runs a dependency preflight, then swaps the current symlink and restarts the service. It checks the running stage and digest on loopback and through the configured ingress, and confirms the systemd service is active. Only a `/ready` request authenticated with the metrics bearer token receives the `X-Lattice-Stage` and `X-Lattice-Release` headers. Direct `main:app` and the service factory enforce the same production policy. Managed release verification requires the installed digest marker. A failed restart, readiness check or staging smoke test restores the prior symlink and restarts it. For an initial installation with no prior version, failure stops the service. A single-host restart briefly interrupts traffic. Drain one host at a time for a multi-host rollout. If a deployment process is killed mid-switch, inspect both links and the service status before resuming.

To validate a bundle without touching any service, start in the release checkout with a new temporary directory.

```sh
scratch=$(mktemp -d)
bash deploy/build.sh "$scratch/bundle"
python3 deploy/release.py install-test "$scratch/bundle" --test-root "$scratch/releases"
```

For a non-GitHub deployment, transfer the verified bundle and matching deployment script over a trusted channel. Obtain the independently retained SHA-256 of `SHA256SUMS` from the approved build. Run `python3 deploy/release.py staging /path/to/bundle --digest DIGEST`, then run the corresponding `production` command on the production host with the same digest. Run `python3 deploy/release.py rollback --stage staging` or `python3 deploy/release.py rollback --stage production` to restore the last working installation. Keep a single deployment in progress per environment. Archive old releases according to the host's retention policy.

## Exercise staging

Give only the staging release operator access to `/etc/lattice/smoke.env` with `STAGING_ADMIN_TOKEN` and `STAGING_USER_TOKEN`. Checks use `LATTICE_INGRESS_URL` from runtime settings and verify the deployed stage and digest before sending either credential. If retained, `STAGING_BASE_URL` must match this URL. Obtain fresh tokens for separate admin and non-admin accounts from the configured issuer. These checks deliberately create documents. Use a dedicated staging database and bucket with a cleanup policy.

```sh
cd /srv/lattice/current
bin/python -I -m scripts.verify_release smoke --env-file /etc/lattice/runtime.env --staging-file /etc/lattice/smoke.env
bin/python -I -m scripts.verify_release load --env-file /etc/lattice/runtime.env --staging-file /etc/lattice/smoke.env --requests 12 --concurrency 2 --file-mib 1
```

Smoke checks missing credentials, wrong role, one byte over the limit, a maximum-size upload, duplicate rejection and exact stored bytes. With `LATTICE_DOCUMENT_READ=true`, smoke also verifies that the owner can retrieve identical metadata and that unsigned and non-admin requests fail. Load checks print upload latencies and verify every row and object. Each run allows up to 80 uploads of 1 to 25 MiB with concurrency bounded by the request count and the configured worker slots. Keep the normal-load test under the configured quota. Separately overload the staging worker to verify controlled 503 responses, and watch recovery after pausing Redis or delaying storage. Set throughput and latency targets for the deployment. The local test results do not establish them.

To enforce the deployment's acceptance criteria, pass `--max-p95-seconds` and `--min-verified-per-second` to the load command. Either limit can be supplied independently. Both must be positive. Latency covers the HTTP upload, while throughput includes checking the database digest and reading the stored bytes. A missed threshold exits nonzero. Record the measured values, workload, peak memory, temporary disk usage and artifact digest in the staging results. Use a dedicated host-specific ingress for each rollout. The workflow operates on one host per environment.

## Reconcile documents

Every PostgreSQL upload reserves a random storage key before PUT. A transaction locks this attempt and commits the document row and removal of the attempt together. On an uncertain response, retain the object and look up the original URN and key. Retrying the same UUID may return 409 when the first request committed.

Run `python -m scripts.reconcile_uploads` with the database and bucket for one environment. It checks object presence and recomputes SHA-256 for each committed object with a digest. Budget bandwidth for reading every such object. Legacy rows receive presence checks only. The summary reports `missing`, `corrupted`, `legacy`, `pending` and `cleared`. Missing or corrupted objects block cleanup. Check any nonzero exit before attempting recovery. The audit role needs SELECT on public.document, public.upload_attempt and public.lattice_storage, plus `s3:GetObject` and bucket listing permission for reliable missing-object responses.

After review, `python -m scripts.reconcile_uploads --apply` can clear stale, unreferenced reservations and their associated objects. It rechecks eligibility while locking each row and skips an active writer. Grant this role DELETE and UPDATE on public.upload_attempt for row locking and S3 object deletion. Never grant cleanup permissions to the scheduled report job. The command cannot infer ownership of historical objects created before migration 0002. Compare a separate read-only inventory with the database before reviewing those manually.

The supplied systemd timers run daily. Install the matching service and timer files together, populate `/etc/lattice/reconcile.env` for a read-only audit and `/etc/lattice/backup.env` for a separate `lattice-backup` user, and grant that user access to an encrypted `/var/backups/lattice` mount. Install `lattice-prune.service` and its timer the same way, with `/etc/lattice/prune.env` holding a `DATABASE_URL` for a role that has only SELECT and DELETE on public.transaction_log. It deletes transaction summaries older than 90 days in small batches. Edit `--days` in the unit to change the period. Staff access rows are kept unless you add `--staff-days` and grant that role the same rights on public.staff_access_log. Enable the timers only after testing each service. Alert on failed jobs, verify off-site copies and run a periodic restore drill with measured recovery time and loss targets. No timer deletes uploads or backup history.

## Updating the HTTP listener

The current [service unit](../deploy/lattice.service) runs
`python -I -m scripts.serve_release`. It preserves the production checks,
loopback address and 45-second shutdown budget. The
[HTTP capacity settings](monitoring.md#http-capacity) take effect on restart.
When upgrading an existing host, first deploy a version that contains this
module. Keep the previous service unit alongside its matching release for
rollback. Install the updated unit, reload systemd and restart the service.
An older unit using the Uvicorn CLI enforces the application's handler limit
but lacks the new socket budget and retry pacing.
