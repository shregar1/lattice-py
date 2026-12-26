"""Collect the MCP suites only when the optional SDK is installed."""

from importlib.util import find_spec

collect_ignore_glob = ["test_mcp*.py"] if find_spec("mcp") is None else []
