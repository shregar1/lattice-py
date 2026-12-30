"""Configure process logging and application startup.

Import configure_record from startup.

Class:
    None.

Method:
    configure_record(record) (None): Configure record.

Var:
    None.

Example:
    >>> from startup import configure_record
    >>> from inspect import signature
    >>> 'record' in signature(configure_record).parameters
    True
"""

import sys

from loguru import logger


def configure_record(record):
    """Configure record.

    Args:
        record (Any): Record.

    Returns:
        None.

    Raises:
        None.
    """
    extra = record["extra"]
    for field in (
        "user_urn",
        "user_type_code",
        "tenant_urn",
        "urn",
        "reference_urn",
        "idempotency_key",
        "device_fingerprint",
    ):
        if extra.get(field) is None:
            extra[field] = "-"
    channel = extra.get("channel")
    if channel and channel.startswith("services."):
        record["name"] = channel


logger.configure(
    patcher=configure_record,
    handlers=[
        {
            "sink": sys.stderr,
            "diagnose": False,
            "backtrace": False,
            "format": (
                "{time:YYYY-MM-DD HH:mm:ss.SSS} {level} {name} urn={extra[urn]} "
                "reference_urn={extra[reference_urn]} "
                "user_urn={extra[user_urn]} user_type_code={extra[user_type_code]} tenant_urn={extra[tenant_urn]} "
                "idempotency_key={extra[idempotency_key]} device_fingerprint={extra[device_fingerprint]} {message}"
            ),
        }
    ],
)
