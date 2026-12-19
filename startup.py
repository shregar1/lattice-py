import sys

from loguru import logger

logger.configure(handlers=[{"sink": sys.stderr, "diagnose": False, "backtrace": False}])
