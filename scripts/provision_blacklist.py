"""Run the provision blacklist command.

Import provision from scripts.provision_blacklist.

Class:
    None.

Method:
    provision() (None): Provision provision blacklist.

Var:
    None.

Example:
    >>> from scripts.provision_blacklist import provision
    >>> callable(provision)
    True
"""

import asyncio

from dotenv import load_dotenv

from configurations.store import config_store
from constants.layer.repository import Repository
from dependencies.repository import RepositoryDependency


async def provision() -> None:
    """Provision provision blacklist.

    Args:
        None.

    Returns:
        None.

    Raises:
        RuntimeError: Set MONGO_URL first.
    """
    if not config_store.url():
        raise RuntimeError("Set MONGO_URL first")
    repository = RepositoryDependency(Repository.BLACKLIST).resolve()
    try:
        await repository.create_indexes()
    finally:
        await repository.mongo_database.disconnect()


if __name__ == "__main__":
    load_dotenv()
    asyncio.run(provision())
