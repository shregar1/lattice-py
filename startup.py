import sys

from loguru import logger


def configure_record(record):
    extra = record["extra"]
    for field in (
        "user_id",
        "user_urn",
        "user_type_id",
        "urn",
        "reference_id",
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
                "reference_id={extra[reference_id]} reference_urn={extra[reference_urn]} "
                "user_id={extra[user_id]} user_urn={extra[user_urn]} user_type_id={extra[user_type_id]} "
                "idempotency_key={extra[idempotency_key]} device_fingerprint={extra[device_fingerprint]} {message}"
            ),
        }
    ],
)
