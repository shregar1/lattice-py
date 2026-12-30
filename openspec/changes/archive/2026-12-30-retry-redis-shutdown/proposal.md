## Why
An otherwise successful local upload race failed on seed 637 when the rate limiter's Redis client timed out during shutdown.

## What Changes
Retry closing an owned Redis client once on a Redis timeout. Keep request limits intact and propagate repeated failures.

## Capabilities
### Modified Capabilities
- `runtime-lifecycle` covers Redis teardown under contention.

## Impact
API lifespan, cache ownership and regression tests. No changes to application retries or request budgets.
