import os

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

from abstractions import ExceptionLayer
from middlewares import (
    ExceptionMiddleware,
    PayloadSizeMiddleware,
    RequestContextMiddleware,
    SecurityHeadersMiddleware,
    WebSocketContextMiddleware,
    WebSocketExceptionMiddleware,
    WebSocketMessageMiddleware,
    WebSocketOriginMiddleware,
)
from startup import logger
from utilities.response import handle_exception

load_dotenv()

app = FastAPI(title=os.getenv("PROJECT_NAME", "lattice-py"))
app.add_exception_handler(ExceptionLayer, handle_exception)

# The middleware added last runs first.
app.add_middleware(WebSocketMessageMiddleware)
app.add_middleware(WebSocketOriginMiddleware)
app.add_middleware(WebSocketContextMiddleware)
app.add_middleware(WebSocketExceptionMiddleware)
app.add_middleware(PayloadSizeMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestContextMiddleware)
# Keep this one last, so it also catches errors raised by the other middlewares.
app.add_middleware(ExceptionMiddleware)

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting on {host}:{port}")
    uvicorn.run(app, host=host, port=port)
