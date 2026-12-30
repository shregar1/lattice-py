## Context
Separate the device signing secret from ephemeral log masking keys.
## Goals / Non-Goals
Reject arbitrary device strings before authentication. Device issuance does not establish user identity.
## Decisions
Use versioned HMAC-SHA256 credentials with a service-specific domain. Validate with a constant-time comparison and log only keyed pseudonyms. Enrich identity only after successful authentication.
## Risks / Trade-offs
Issued values are reusable until key rotation. Keep them private and use HTTPS.
