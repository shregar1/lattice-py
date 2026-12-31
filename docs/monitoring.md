# Monitor the API

1. Give each API process a dedicated `METRICS_TOKEN` of at least 32 non-whitespace ASCII characters. Use a separate secret from the JWT keys. The example uses the same metrics token across replicas. With this option enabled, `GET /metrics` requires `Authorization: Bearer <token>` and rejects other credentials with 401.
2. Mount the raw token read-only at `/run/secrets/lattice_metrics_token` in Prometheus. Copy the [scrape job](../deploy/monitoring/prometheus.yml) and [alert rules](../deploy/monitoring/lattice.rules.yml). Replace the example hosts with private HTTPS endpoints, one per worker. Counters live in each process, so a load-balanced scrape mixes unrelated samples. Include any ASGI mount prefix in `metrics_path`.
3. Configure a separate checker to request `GET /ready` on every worker every 15 seconds with a timeout above three seconds. Every completed check updates `lattice_readiness_last_check_timestamp_seconds`, including a 503. It starts at zero. An absent or over-90-second-old heartbeat for one minute triggers an alert. Any caller can advance this timestamp, so also monitor the external checker's own availability. Keep `GET /health` for liveness.
4. Set up the scheduled job targets below. Run `promtool check config prometheus.yml` in the Prometheus configuration directory, reload the configuration, and confirm `up{job="lattice-api"}` is 1 for each worker. Route the `critical` and `warning` severity labels through Alertmanager.
5. Import the [Grafana dashboard](../deploy/monitoring/lattice-dashboard.json) and select your Prometheus data source. Keep the job name `lattice-api` or update its selectors in both files. The pool panel requires PostgreSQL.

## HTTP capacity

Each worker admits up to `LATTICE_MAX_IN_FLIGHT` active HTTP handlers (64 by
default). The local entry point and the supplied service unit accept up to
`LATTICE_MAX_CONNECTIONS` open sockets (512 by default). Both settings must
be positive integers and the socket count must cover the handler count.
The upload limit and per-caller rate limits still apply independently.

- An increase in `lattice_http_concurrency_rejections_total` means requests
  received HTTP 503 with `Retry-After: 1` before body processing. These requests
  still contribute to HTTP status counters and transaction logging. The
  authenticated metrics scrape remains available on admitted sockets.
- An increase in `lattice_connection_rejections_total` means new sockets were
  closed at the transport limit. A client may report a socket error without
  receiving an HTTP response. Existing sockets continue serving traffic.
- Clients should honor `Retry-After` and use jitter. After a retryable 429 or
  503 the listener pauses reads on that persistent socket for one second.
  This applies only to bodyless HTTP/1.1 GET and HEAD requests. A request
  with an unread body closes the connection after the response.

## Monitor the daily jobs

The [backup](../deploy/lattice-backup.service), [reconciliation](../deploy/lattice-reconcile.service) and [log retention](../deploy/lattice-prune.service) units publish the last completion time and success flag from systemd's `SERVICE_RESULT` after each run. Each service writes a separate, atomically replaced `.prom` file under its own `StateDirectory`. These files contain only numeric samples and fixed job names. Keep backup data and service secrets private.

1. On each host running both timers, configure Node Exporter's textfile collector with `--collector.textfile.directory=/var/lib/node_exporter/textfile_collector`. Make these links in that directory and grant the collector read access.

   ```sh
   ln -s /var/lib/lattice-metrics/backup/lattice_backup.prom lattice_backup.prom
   ln -s /var/lib/lattice-metrics/reconcile/lattice_reconcile.prom lattice_reconcile.prom
   ln -s /var/lib/lattice-metrics/prune/lattice_prune.prom lattice_prune.prom
   ```

2. Replace the `lattice-jobs` scrape target with the private, TLS-protected exporter endpoint. Verify both jobs have completed at least once and `lattice_timer_success{job="lattice-jobs"}` reports 1 for each. If you use another scheduler, publish the same two gauges or omit the `lattice-jobs` scrape job and alert group together.
3. A failed job alerts immediately after scraping. A missing exporter or incomplete pair of backup and reconciliation result files alerts after five minutes. The retention job is covered by the failure and overdue alerts once it has run. A completion older than 26 hours alerts even if the last run succeeded. Inspect `journalctl -u lattice-backup.service` or `journalctl -u lattice-reconcile.service` and confirm the next run succeeds. Reconciliation reports unresolved attempts as failures.

Run `promtool test rules lattice.rules.test.yml` from `deploy/monitoring` to check probe and timer alert transitions.

## Respond to alerts

- **Upload cleanup or uncertain commit** — Check the affected database and bucket. Run `python -m scripts.reconcile_uploads` for a read-only report. Verify committed metadata before deleting anything. A recent attempt may still be inside the cleanup grace period.
- **Stale blacklist** — Restore MongoDB reads. Verify `lattice_blacklist_ready` returns to 1 and the snapshot age drops below `BLACKLIST_MAX_STALE_SECONDS`.
- **Scanner failure** — Check the clamd socket and service. Scanner rejections count blocked files separately.
- **Staff audit write failed** — Admin metadata reads return 500 until audit rows commit. Check PostgreSQL and the runtime role's INSERT on `public.staff_access_log`.
- **Transaction log dropped** — Summaries were lost to a full queue, a database error or a shutdown timeout. Check PostgreSQL and pool saturation. The stderr line for each request still exists for the gap.
- **Redis fallback** — Each worker enforces quotas independently during the outage. Restore Redis and verify the fallback counter stops increasing under traffic.

Tune thresholds against normal traffic. The error alert requires over 5% server errors and at least 100 HTTP requests per worker in a rolling five-minute window for three minutes. HTTP totals include probes. Counter increases are estimates and can miss events before the first scrape, so retain application logs for incident review.
