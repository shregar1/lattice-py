"""Collect the MCP suites only when the optional SDK is installed."""

import secrets
from importlib.util import find_spec

import pytest


@pytest.fixture(autouse=True)
def device_signing_key(monkeypatch):
    monkeypatch.setenv("LATTICE_DEVICE_HMAC_KEY", secrets.token_hex(32))


collect_ignore_glob = ["test_mcp*.py"] if find_spec("mcp") is None else []
