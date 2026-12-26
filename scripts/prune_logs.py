"""Delete HTTP transaction summaries past their retention period."""

import argparse
import asyncio
import os

from dotenv import load_dotenv
from sqlalchemy import text

from utilities.database.postgres import PostgresDatabaseUtility
from utilities.database.target import postgres_url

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


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=90, help="Keep transaction summaries this long.")
    parser.add_argument(
        "--staff-days",
        type=int,
        help="Also delete staff access rows older than this. Omit to keep the audit trail.",
    )
    options = parser.parse_args()
    if options.days < 1 or (options.staff_days is not None and options.staff_days < 1):
        parser.error("Retention must be at least one day")
    load_dotenv()
    url = os.getenv("DATABASE_URL")
    if not url:
        parser.error("Set DATABASE_URL before pruning logs")
    database = PostgresDatabaseUtility(postgres_url(url))
    try:
        print(f"transaction_log pruned={await prune(database, 'transaction_log', options.days)}")
        if options.staff_days is not None:
            print(f"staff_access_log pruned={await prune(database, 'staff_access_log', options.staff_days)}")
    finally:
        await database.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
