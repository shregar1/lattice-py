CREATE TABLE public.document (
    id BIGSERIAL PRIMARY KEY,
    urn UUID NOT NULL UNIQUE,
    owner VARCHAR(255) NOT NULL,
    storage_key VARCHAR(1024) NOT NULL UNIQUE,
    file_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(255) NOT NULL,
    size_bytes BIGINT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    CONSTRAINT document_owner_minimum CHECK (char_length(owner) >= 1),
    CONSTRAINT document_storage_key_minimum CHECK (char_length(storage_key) >= 1),
    CONSTRAINT document_file_name_minimum CHECK (char_length(file_name) >= 1),
    CONSTRAINT document_content_type_minimum CHECK (char_length(content_type) >= 1),
    CONSTRAINT document_size_bytes_range CHECK (size_bytes > 0)
);
