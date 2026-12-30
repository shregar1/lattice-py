## 1. Database logging

- [x] 1.1 Add schema, repository, application lifecycle and middleware writes.
- [x] 1.2 Verify local and PostgreSQL persistence, failures and deployment requirements.

## 2. Operations

- [x] 2.1 Keep probes and scrapes out of the table and add a retention job with its timer.
- [x] 2.2 Count lost summaries and failed staff writes and alert on both.
- [x] 2.3 Refuse snapshots and restores whose tables differ from the migration history.
- [ ] 2.4 Run `promtool test rules` and a staging deployment with the new timer and alerts.
