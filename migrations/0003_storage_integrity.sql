-- Pre-upgrade documents have no independently verified digest.
ALTER TABLE public.document ADD COLUMN sha256 TEXT
    CHECK (sha256 IS NULL OR sha256 ~ '^[0-9a-f]{64}$');

-- Provision separately. Only the provisioning role may insert this singleton.
CREATE TABLE public.lattice_storage (
    singleton BOOLEAN PRIMARY KEY DEFAULT true CHECK (singleton),
    database_name TEXT NOT NULL DEFAULT current_database(),
    bucket TEXT NOT NULL CHECK (bucket <> ''),
    endpoint TEXT NOT NULL
);

REVOKE ALL ON public.lattice_storage FROM PUBLIC;
