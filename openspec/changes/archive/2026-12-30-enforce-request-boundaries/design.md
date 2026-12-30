## Decisions
Use injected services for middleware concerns. Preserve atomic writes and audit ordering. Keep error translation and response construction with controllers. Exercise schema compatibility and failure paths.

Bind controller methods with @api and validate enabled APIDTO entries using APIDefinitionDTO. Derive tool eligibility from agent grants and enabled operations. Preserve disabled integrations.

Place @timer below @api to preserve request context and record handler timing once. Keep SQL for administration in repositories and use the same connection for snapshot reads.
