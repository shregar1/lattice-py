"""Collect the MCP suites only when the optional SDK is installed.

Use this module when assembling fixtures and test helpers for conftest.

Class:
    None.

Method:
    device_signing_key(monkeypatch) (None): Process device signing key.

Var:
    collect_ignore_glob (Any): Collect ignore glob.

Example:
    None.
"""

import pytest
import secrets
from importlib.util import find_spec


@pytest.fixture(autouse=True)
def device_signing_key(monkeypatch):
    """Process device signing key.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("LATTICE_DEVICE_HMAC_KEY", secrets.token_hex(32))


collect_ignore_glob = ["test_mcp*.py"] if find_spec("mcp") is None else []
