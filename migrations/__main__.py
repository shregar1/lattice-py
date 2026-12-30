"""Provide main migrations operations.

Import migration_url, main from migrations.__main__.

Class:
    None.

Method:
    migration_url(migration, runtime, stage) (str): Validate both files without accepting missing values from the operator's environment.
    main() (None): Run the main command using the supplied command-line options.

Var:
    None.

Example:
    None.
"""

import argparse
import asyncio
import os
from pathlib import Path

from dotenv import dotenv_values, load_dotenv

from migrations import migrate
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.database.target import postgres_target, postgres_url


def migration_url(migration: Path, runtime: Path, stage: str) -> str:
    """Validate both files without accepting missing values from the operator's environment.

    Args:
        migration (Path): Migration.
        runtime (Path): Runtime.
        stage (str): Decorator that records start, completion and failure events.

    Returns:
        str: Migration url result.

    Raises:
        ValueError: Migration and runtime settings must identify the selected stage. Migration and runtime database targets must match.
    """
    config = dotenv_values(migration, interpolate=False)
    host = dotenv_values(runtime, interpolate=False)
    if config.get("LATTICE_STAGE") != stage or host.get("LATTICE_STAGE") != stage:
        raise ValueError("Migration and runtime settings must identify the selected stage")
    url = config.get("DATABASE_URL")
    target = host.get("DATABASE_URL")
    if not url or not target or postgres_target(url) != postgres_target(target):
        raise ValueError("Migration and runtime database targets must match")
    return postgres_url(url)


async def main() -> None:
    """Run the main command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    parser = argparse.ArgumentParser(description="Apply the released PostgreSQL migrations")
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--runtime-file", type=Path)
    parser.add_argument("--stage", choices=("staging", "production"))
    args = parser.parse_args()
    if args.env_file or args.runtime_file or args.stage:
        if not (args.env_file and args.runtime_file and args.stage):
            parser.error("Provide --env-file, --runtime-file and --stage together")
        url = migration_url(args.env_file, args.runtime_file, args.stage)
    else:
        load_dotenv()
        url = postgres_url(os.getenv("DATABASE_URL", ""))
    database = PostgresDatabaseUtility(url=url)
    try:
        applied = await migrate(database)
        print("Applied " + ", ".join(applied) if applied else "Database is up to date")
    finally:
        await database.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
