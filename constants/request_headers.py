"""HTTP correlation fields. Never put rejected input into state, logs or responses.

Import parse_headers, verified_headers, correlation_headers from constants.request_headers.

Class:
    None.

Method:
    parse_headers(headers) (tuple): Check header cardinality and syntax before accepting request metadata.
    verified_headers(headers, signer) (tuple): Verify the device signature and replace the credential with its identifier.
    correlation_headers(urn, reference) (dict): Build the transaction and reference headers for the response.
    header_parameters() (list): Describe required and optional request headers for OpenAPI.

Var:
    REFERENCE_PATTERN (str): Named value for reference pattern.
    OPTIONAL_PATTERN (str): Named value for optional pattern.
    FIELDS (tuple): Named value for fields.

Example:
    >>> from constants.request_headers import parse_headers
    >>> from inspect import signature
    >>> 'headers' in signature(parse_headers).parameters
    True
"""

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
    """Check header cardinality and syntax before accepting request metadata.

    Args:
        headers (Mapping): Header values for the exchange.

    Returns:
        tuple: Parse headers result.

    Raises:
        None.
    """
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
    """Verify the device signature and replace the credential with its identifier.

    Args:
        headers (Mapping): Header values for the exchange.
        signer (DeviceHMAC): Signer.

    Returns:
        tuple: Verified headers result.

    Raises:
        None.
    """
    fields, error = parse_headers(headers)
    device = signer.verify(fields["device_fingerprint"])
    # The signed credential never enters state or logs.
    fields["device_fingerprint"] = device
    if not device:
        error = error or "Expected one valid X-Device-Fingerprint header"
    return fields, error


def correlation_headers(urn, reference):
    """Build the transaction and reference headers for the response.

    Args:
        urn (str): Stable resource or transaction identifier.
        reference (Any): Reference.

    Returns:
        dict: Correlation headers result.

    Raises:
        None.
    """
    return {
        "X-Transaction-ID": urn,
        "X-Transaction-URN": urn,
        "X-Reference-ID": reference or "",
        "X-Reference-URN": reference or "",
    }


def header_parameters():
    """Describe required and optional request headers for OpenAPI.

    Args:
        None.

    Returns:
        list: Header parameters result.

    Raises:
        None.
    """
    return [
        {
            "in": "header",
            "name": name,
            "required": field != "idempotency_key",
            "schema": {"type": "string", "pattern": pattern},
        }
        for name, field, pattern in FIELDS
    ]
