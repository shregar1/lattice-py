# Tasks

## 1. Data and deployment isolation

- [x] 1.1 Add explicit storage provisioning and enforce pairing on production reads, upload attempts and maintenance.
- [x] 1.2 Exclude source cleanup authority from new and legacy restores and test a concurrent snapshot.
- [x] 1.3 Enforce consistent database endpoints and rollback stage before mutations.
- [x] 1.4 Persist original document digests and reject changed content on audit and backup.

## 2. Serving and release checks

- [x] 2.1 Verify quota operations, production policy and the running artifact.
- [x] 2.2 Bound dependency waits and reject wrong roles before parsing.
- [x] 2.3 Promote the tested artifact and monitor overdue probes and maintenance jobs.

## 3. Verification

- [x] 3.1 Document upgrade, staging, monitoring and rollback requirements.
- [x] 3.2 Run isolated database and Redis tests, validate specifications and test the packaged candidate.
