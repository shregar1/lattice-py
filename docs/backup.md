# Back up and recover uploaded documents

The backup pairs a PostgreSQL snapshot of committed documents with the immutable S3 objects those documents reference. It includes the document ID sequence and migration history. It preserves the schemas of `upload_attempt` and `lattice_storage` and excludes their rows. Pending uploads can commit on the source after the snapshot, so their reservations must stay on the source. Keep deployment secrets, bucket policies, MongoDB settings, Redis state and any other application tables in their own recovery plans.

## Create

When upgrading a database that predates migration 0003, first take a snapshot with its existing backup tool. The current recovery command accepts those older snapshots. Use the new creation command after migrating and provisioning the binding.

Use the locked application environment with the AWS extra and matching PostgreSQL client tools on `PATH`. Use a `pg_dump` version at least as new as the server and its corresponding `pg_restore`. Connect directly to the PostgreSQL primary. Both the Python driver and the PostgreSQL tools must reach the same instance. Specify one database and either an explicit TCP host (port defaults to 5432) or an absolute Unix socket directory and port, as in `postgresql://user@/documents?host=/var/run/postgresql&port=5432`. These rules also apply during recovery.

Supply `DATABASE_URL`, `STORAGE_BUCKET` and the usual storage credentials through a secret manager or the process environment. Set `STORAGE_ENDPOINT_URL` for a custom store. Before creating a backup, migrate the source and provision its storage binding. The backup job checks the database name, bucket and endpoint against `public.lattice_storage`. It also requires the database's migration history to equal the migrations packaged with the release running the job, because each release dumps only the tables it knows. After an application rollback the older release refuses to back up the newer schema and the job fails. Until you roll forward, run the backup with the interpreter of the release that applied the migrations, for example `/srv/lattice/<newer-release>/bin/python -I -m scripts.backup create`. The backup role needs read access to the tables, sequence and objects. Starting with migration 0004, backups include transaction and staff access records. Grant the backup role SELECT on public.transaction_log and public.staff_access_log. For an older database, take the pre-upgrade backup with the previous release. Avoid printing environment variables in job logs.

Choose a fresh, private directory on encrypted storage with room for every object and the database archive. Keep keys immutable and suspend deletion or replacement of committed objects for the duration of the backup. Uploads with fresh keys can continue.

```sh
umask 077
.venv/bin/python -m scripts.backup create /backups/lattice-20261226
.venv/bin/python -m scripts.backup verify /backups/lattice-20261226
```

The command holds a read-only repeatable-read transaction open while `pg_dump` imports the exported snapshot and the object inventory streams from that same snapshot. Long snapshots delay PostgreSQL vacuum cleanup. Monitor runtime and configure session timeouts accordingly.

The directory contains `database.dump`, streamed files under `objects/`, `manifest.jsonl` and a final `manifest.sha256` completion marker. A missing object, length mismatch or disagreement with the SHA-256 recorded at upload aborts creation, even for a same-length replacement. Leave failed attempts isolated and start again in a fresh directory.

Format 2 records both the backup checksum and the original upload digest. Documents that predate migration 0003 can have a null upload digest. For those rows the backup checks length and computes a checksum over the bytes available today. It cannot detect a same-length replacement that occurred before backup. Check historical documents against an independent trusted copy if you need to establish their original contents.

Verification runs offline and checks the manifest, archive and all referenced objects. Treat a nonzero exit as a failed backup. Checksums detect corruption. They cannot establish who created an archive. Protect the verified snapshot and its checksum using independent access controls and immutable off-site storage. Only restore trusted archives.

## Restore into isolated resources

1. Provision a new empty PostgreSQL database and a new empty private bucket with names distinct from the source. Isolate them from application traffic and all other writers. Do not run migrations there before the restore.
2. Set `RECOVERY_DATABASE_URL` and `RECOVERY_STORAGE_BUCKET`. Configure the standard storage endpoint, region and credentials for the **recovery** environment. Use a dedicated role with no production write permissions. Database credentials need schema creation, restore, migration and storage binding privileges. Storage credentials need object read and conditional create, bucket listing, version listing and multipart upload listing. The S3 endpoint and SDK must support conditional PUT with `If-None-Match: *`.
3. Restore using the same verified directory.

```sh
.venv/bin/python -m scripts.backup restore /backups/lattice-20261226
```

The command verifies the snapshot first, checks the target database and bucket for existing content, conditionally creates objects and verifies their bytes. It filters source reservations and bindings from the archive's table of contents before restoring PostgreSQL in one transaction. This also protects recovery from older format 1 archives that included reservations.

Restore with a release at least as new as the one that created the snapshot. A snapshot recording migrations the restoring release lacks is refused before any write. The command then runs the packaged migrations, confirms every table in the migration history exists, checks that both deployment tables are empty and compares document keys, sizes, content types and upload digests with the manifest. Only then does it bind the recovery database to its own bucket and endpoint. A failed run may leave recovery objects or a restored database behind. Keep the target isolated, investigate the failure and retry with new resources.

4. Reapply least-privilege grants for the runtime role. Ownership and grants are excluded from recovery. Point an isolated application at the recovered database and bucket and check readiness. From that environment, set `DATABASE_URL`, `STORAGE_BUCKET` and the storage settings to the recovered resources and run `python -m scripts.reconcile_uploads` in report mode. The audit reads objects to compare upload digests and counts existing legacy rows that only support presence checks. Missing objects or mismatched bytes block cleanup. Review source reservations only in the source environment.
5. Check representative document metadata, tenant access and downloaded object contents. Record restore duration and the snapshot timestamp in the drill log. Promote only after these checks pass. Keep the source intact until recovery is confirmed.
