## ADDED Requirements

### Requirement: Bounded Redis shutdown
The application SHALL retry closing its own Redis clients once after a Redis close timeout. It SHALL preserve caller ownership of injected cache clients and propagate persistent errors and cancellation.

#### Scenario: Temporary delay
- **WHEN** closing an owned client times out once and the next close succeeds
- **THEN** shutdown completes without replaying application requests

#### Scenario: Persistent failure
- **WHEN** a client times out on both close attempts
- **THEN** shutdown surfaces the error and still attempts the remaining cleanup
