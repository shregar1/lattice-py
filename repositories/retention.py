"""Provide retention repositories operations.

Import prune, BATCH, TABLES from repositories.retention. Obtain the repository through its dependency provider.

Class:
    None.

Method:
    prune(database, table, days, batch=...) (int): Short committed batches keep locks brief and let an interrupted run resume.

Var:
    BATCH (int): Named value for batch.
    TABLES (tuple): Named value for tables.

Example:
    >>> from repositories.retention import prune
    >>> from inspect import signature
    >>> 'database' in signature(prune).parameters
    True
"""

from sqlalchemy import text

from utilities.database.postgres import PostgresDatabaseUtility

BATCH = 5000
TABLES = ("transaction_log", "staff_access_log")


async def prune(database: PostgresDatabaseUtility, table: str, days: int, batch: int = BATCH) -> int:
    """Short committed batches keep locks brief and let an interrupted run resume.

    Args:
        database (PostgresDatabaseUtility): Database used by this operation.
        table (str): Table.
        days (int): Days.
        batch (int): Batch.

    Returns:
        int: Total returned to the caller.

    Raises:
        ValueError: Choose a log table and a retention of at least one day.
    """
    if table not in TABLES or days < 1:
        raise ValueError("Choose a log table and a retention of at least one day")
    query = text(f"""
        DELETE FROM public.{table} WHERE transaction_urn IN (
            SELECT transaction_urn FROM public.{table}
            WHERE created_at < now() - make_interval(days => :days)
            ORDER BY created_at LIMIT :batch
        )
    """).bindparams(days=days, batch=batch)
    total = 0
    while removed := await database.execute(query):
        total += removed
        if removed < batch:
            break
    return total
