import sys

from loguru import logger

# Only audit writes must propagate sink failures to the HTTP exception handler.
_sink = {"sink": sys.stderr, "diagnose": False, "backtrace": False}
logger.configure(
    handlers=[
        {**_sink, "filter": lambda record: not record["extra"].get("staff_access")},
        {**_sink, "filter": lambda record: record["extra"].get("staff_access", False), "catch": False},
    ]
)
