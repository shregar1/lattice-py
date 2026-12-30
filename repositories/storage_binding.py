"""Bind one database to one document store, independently of a worker's configuration.

Import StorageMismatch, storage_identity, require_binding from repositories.storage_binding. Obtain the repository through its dependency provider.

Class:
    StorageMismatch: A binding is missing, belongs to another database, or specifies a different store.

Method:
    storage_identity(bucket, endpoint_url=None) (dict[str, str]): Return storage identity.
    require_binding(database, bucket, endpoint_url=None) (None): Require binding.
    bind_storage(database, bucket, endpoint_url=None) (None): Provision once. Concurrent or repeated calls can only confirm the same identity.

Var:
    None.

Example:
    >>> from repositories.storage_binding import StorageMismatch
    >>> StorageMismatch.__name__
    'StorageMismatch'
"""

from urllib.parse import urlsplit

from sqlalchemy import text

from utilities.database.postgres import PostgresDatabaseUtility


class StorageMismatch(RuntimeError):
    """A binding is missing, belongs to another database, or specifies a different store.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from repositories.storage_binding import StorageMismatch
        >>> StorageMismatch.__name__
        'StorageMismatch'
    """


def storage_identity(bucket: str, endpoint_url: str | None = None) -> dict[str, str]:
    """Return storage identity.

    Args:
        bucket (str): Object storage bucket.
        endpoint_url (str | None): Endpoint url.

    Returns:
        dict[str, str]: Storage identity result.

    Raises:
        ValueError: An explicit storage bucket is required. Use a storage endpoint without credentials, query or fragment.
    """
    if not bucket or any(c.isspace() for c in bucket):
        raise ValueError("An explicit storage bucket is required")
    endpoint = ""
    if endpoint_url:
        parsed = urlsplit(endpoint_url)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.query
            or parsed.fragment
            or any(c.isspace() for c in endpoint_url)
        ):
            raise ValueError("Use a storage endpoint without credentials, query or fragment")
        endpoint = parsed._replace(netloc=parsed.netloc.lower(), path=parsed.path.rstrip("/")).geturl()
    return {"bucket": bucket, "endpoint": endpoint}


async def require_binding(
    database: PostgresDatabaseUtility, bucket: str, endpoint_url: str | None = None
) -> None:
    """Require binding.

    Args:
        database (PostgresDatabaseUtility): Database used by this operation.
        bucket (str): Object storage bucket.
        endpoint_url (str | None): Endpoint url.

    Returns:
        None.

    Raises:
        StorageMismatch: Document storage does not match the database binding.
    """
    identity = storage_identity(bucket, endpoint_url)
    match = await database.fetch_one(
        text("""SELECT 1 FROM public.lattice_storage
                WHERE singleton AND database_name = current_database()
                AND bucket = :bucket AND endpoint = :endpoint""").bindparams(**identity)
    )
    if match is None:
        raise StorageMismatch("Document storage does not match the database binding")


async def bind_storage(
    database: PostgresDatabaseUtility, bucket: str, endpoint_url: str | None = None
) -> None:
    """Provision once. Concurrent or repeated calls can only confirm the same identity.

    Args:
        database (PostgresDatabaseUtility): Database used by this operation.
        bucket (str): Object storage bucket.
        endpoint_url (str | None): Endpoint url.

    Returns:
        None.

    Raises:
        None.
    """
    async with database.transaction() as connection:
        await connection.execute(
            text("""INSERT INTO public.lattice_storage (bucket, endpoint)
                    VALUES (:bucket, :endpoint) ON CONFLICT DO NOTHING"""),
            storage_identity(bucket, endpoint_url),
        )
        await require_binding(database, bucket, endpoint_url)
