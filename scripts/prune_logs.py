"""Delete HTTP transaction summaries past their retention period.

Run python -m scripts.prune_logs from the repository root.

Class:
    None.

Method:
    main() (None): Run the prune logs command using the supplied command-line options.

Var:
    None.

Example:
    None.
"""

import argparse
import asyncio
import os

from dotenv import load_dotenv

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from repositories.retention import prune
from utilities.database.target import postgres_url


async def main() -> None:
    """Run the prune logs command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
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
    database = UtilityDependency(Utility.POSTGRES_DATABASE).resolve(postgres_url(url))
    try:
        print(f"transaction_log pruned={await prune(database, 'transaction_log', options.days)}")
        if options.staff_days is not None:
            print(f"staff_access_log pruned={await prune(database, 'staff_access_log', options.staff_days)}")
    finally:
        await database.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
