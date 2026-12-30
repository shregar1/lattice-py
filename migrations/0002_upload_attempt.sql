-- A committed attempt survives a crash between object storage and metadata commit.
CREATE TABLE public.upload_attempt (
    storage_key VARCHAR(36) PRIMARY KEY CHECK (storage_key = storage_key::uuid::text),
    urn UUID NOT NULL,
    bucket TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

CREATE INDEX upload_attempt_by_bucket_age ON public.upload_attempt (bucket, created_at);

-- Existing rows belong only to subjects without a tenant claim.
ALTER TABLE public.document ADD COLUMN tenant_urn TEXT;
