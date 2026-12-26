import asyncio

from dotenv import load_dotenv

from configurations.store import config_store
from repositories.blacklist import BlacklistRepository


async def provision() -> None:
    if not config_store.url():
        raise RuntimeError("Set MONGO_URL first")
    repository = BlacklistRepository()
    try:
        await repository.create_indexes()
    finally:
        await repository.mongo_database.disconnect()


if __name__ == "__main__":
    load_dotenv()
    asyncio.run(provision())
