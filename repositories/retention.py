from sqlalchemy import text

from utilities.database.postgres import PostgresDatabaseUtility

BATCH = 5000
TABLES = ("transaction_log", "staff_access_log")


async def prune(database: PostgresDatabaseUtility, table: str, days: int, batch: int = BATCH) -> int:
    """Short committed batches keep locks brief and let an interrupted run resume."""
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
