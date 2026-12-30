-- Staff writes commit before the asynchronous transaction summary exists.
CREATE TABLE public.transaction_log (
    transaction_urn UUID PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    method TEXT NOT NULL,
    route TEXT NOT NULL,
    status INTEGER NOT NULL,
    elapsed_ms DOUBLE PRECISION NOT NULL,
    user_urn TEXT,
    tenant_urn TEXT
);
CREATE INDEX transaction_log_created_at_idx ON public.transaction_log (created_at);

CREATE TABLE public.staff_access_log (
    transaction_urn UUID PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    api_name TEXT NOT NULL,
    data_kind TEXT NOT NULL,
    record_urn UUID NOT NULL,
    user_urn TEXT NOT NULL,
    tenant_urn TEXT,
    ip_address TEXT NOT NULL
);
CREATE INDEX staff_access_log_record_idx ON public.staff_access_log (record_urn, created_at);
CREATE INDEX staff_access_log_actor_idx ON public.staff_access_log (tenant_urn, user_urn, created_at);
