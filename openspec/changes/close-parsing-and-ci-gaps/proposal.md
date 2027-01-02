## Why
A client could choose its own address behind a proxy that appends a separate `X-Forwarded-For` line. Some malformed Word archives caused a server error. CI skipped the adversarial uploads, the docstring check and the audit of optional dependencies.

## What Changes
Read repeated forwarding headers as one ordered list. Accept only stored and deflated Word archive entries. Check every entry for damage and bound the memory used to inspect it. Run the missing checks in CI.

## Capabilities
### Modified Capabilities
- `runtime-lifecycle` defines the client address behind trusted proxies.
- `document-upload` refuses malformed Word archives.
- `release-operations` lists the required CI checks.

## Impact
Word archives compressed with other methods now return 400. The Office format does not allow them. No migration is required.
