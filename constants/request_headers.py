"""HTTP correlation fields. Never put rejected input into state, logs or responses."""

import re

from utilities.hmac import DEVICE_PATTERN, DeviceHMAC

REFERENCE_PATTERN = r"^[A-Za-z0-9:._-]{1,128}$"
OPTIONAL_PATTERN = r"^[A-Za-z0-9:._~+/=-]{1,255}$"
FIELDS = (
    ("X-Reference-ID", "reference_id", REFERENCE_PATTERN),
    ("Idempotency-Key", "idempotency_key", OPTIONAL_PATTERN),
    ("X-Device-Fingerprint", "device_fingerprint", DEVICE_PATTERN),
)


def parse_headers(headers):
    values = {}
    error = None
    for header, field, pattern in FIELDS:
        entries = headers.getlist(header)
        value = entries[0] if len(entries) == 1 else None
        if field == "idempotency_key" and value and value.startswith('"') and value.endswith('"'):
            value = value[1:-1]
        if (entries or field != "idempotency_key") and not (value and re.fullmatch(pattern, value)):
            error = error or f"Expected one valid {header} header"
            value = None
        values[field] = value
    return values, error


def verified_headers(headers, signer: DeviceHMAC):
    fields, error = parse_headers(headers)
    device = signer.verify(fields["device_fingerprint"])
    # The signed credential never enters state or logs.
    fields["device_fingerprint"] = device
    if not device:
        error = error or "Expected one valid X-Device-Fingerprint header"
    return fields, error


def correlation_headers(urn, reference):
    return {
        "X-Transaction-ID": urn,
        "X-Transaction-URN": urn,
        "X-Reference-ID": reference or "",
        "X-Reference-URN": reference or "",
    }


def header_parameters():
    return [
        {
            "in": "header",
            "name": name,
            "required": field != "idempotency_key",
            "schema": {"type": "string", "pattern": pattern},
        }
        for name, field, pattern in FIELDS
    ]
