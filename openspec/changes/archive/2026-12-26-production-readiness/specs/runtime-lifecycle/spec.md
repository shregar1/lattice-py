# Spec Delta

## Purpose

Defines when a server can serve protected requests and how it manages shared resources.

## ADDED Requirements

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

#### Scenario: Streamed response
- **WHEN** a client accepts Brotli and requests a stream
- **THEN** chunks pass through without buffering for compression
