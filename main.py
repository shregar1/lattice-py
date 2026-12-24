import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from sqlalchemy.exc import DBAPIError

from abstractions import ExceptionLayer
from configurations.store import config_store
from constants.middleware.blacklist import BlacklistType
from middlewares import (
    AgentAccessMiddleware,
    BlacklistMiddleware,
    CompressionMiddleware,
    ExceptionMiddleware,
    PathMiddleware,
    PayloadSizeMiddleware,
    RequestContextMiddleware,
    SecurityHeadersMiddleware,
    WebSocketContextMiddleware,
    WebSocketExceptionMiddleware,
    WebSocketMessageMiddleware,
    WebSocketOriginMiddleware,
    WhitelistMiddleware,
)
from repositories.blacklist import BlacklistRepository
from startup import logger
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.request.response import handle_database_error, handle_exception
from utilities.security.blacklist import BlacklistUtility

load_dotenv()

blacklist = BlacklistUtility()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    repository = BlacklistRepository() if config_store.url() else None
    if repository:
        await blacklist.start(repository)
    else:
        logger.warning("MONGO_URL not set; nobody is blocked by the blacklist")
    try:
        yield
    finally:
        if repository:
            await repository.mongo_database.disconnect()
        await PostgresDatabaseUtility().disconnect()


app = FastAPI(title=os.getenv("PROJECT_NAME", "lattice-py"), lifespan=lifespan)
app.add_exception_handler(ExceptionLayer, handle_exception)
app.add_exception_handler(DBAPIError, handle_database_error)

# The middleware added last runs first.
# The whitelist and the AFTER_LOGIN blacklist need the user, so add a login middleware right after them.
app.add_middleware(WhitelistMiddleware)
app.add_middleware(AgentAccessMiddleware)
app.add_middleware(BlacklistMiddleware, blacklist=blacklist, types=BlacklistType.AFTER_LOGIN)
app.add_middleware(BlacklistMiddleware, blacklist=blacklist, types=BlacklistType.BEFORE_LOGIN)
app.add_middleware(WebSocketMessageMiddleware)
app.add_middleware(WebSocketOriginMiddleware)
app.add_middleware(WebSocketContextMiddleware)
app.add_middleware(WebSocketExceptionMiddleware)
app.add_middleware(PayloadSizeMiddleware)
app.add_middleware(PathMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(CompressionMiddleware)
# Keep this one last, so it also catches errors raised by the other middlewares.
app.add_middleware(ExceptionMiddleware)

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting on {host}:{port}")
    uvicorn.run(app, host=host, port=port)
