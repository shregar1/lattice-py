"""Process-scoped correlation. Deliberately rotate the key on restart.

Import log_identity from utilities.log_identity.

Class:
    None.

Method:
    log_identity(field, value) (str): Log identity.

Var:
    None.

Example:
    >>> from utilities.log_identity import log_identity
    >>> from inspect import signature
    >>> 'field' in signature(log_identity).parameters
    True
"""

import hmac
import secrets

_KEY = secrets.token_bytes(32)


def log_identity(field: str, value: str | None) -> str:
    """Log identity.

    Args:
        field (str): Field.
        value (str | None): Value to process.

    Returns:
        str: Log identity result.

    Raises:
        None.
    """
    if not value:
        return "-"
    return "hmac-" + hmac.digest(_KEY, f"{field}:{value}".encode(), "sha256").hex()[:32]
