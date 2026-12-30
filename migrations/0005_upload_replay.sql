-- Owner, tenant, document URN and verified content are already stored on this row.
ALTER TABLE public.document ADD COLUMN replay_key_hash TEXT
    CHECK (replay_key_hash IS NULL OR replay_key_hash ~ '^[0-9a-f]{64}$');
