"""Test import order behavior.

Run these cases with python -m pytest tests/test_import_order.py.

Class:
    ImportOrderTests: Exercise import order behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from unittest import TestCase

from scripts.check_imports import ordered
from tests.abstraction import ITest


class ImportOrderTests(ITest, TestCase):
    """Exercise import order behavior.

    Attributes:
        None.

    Methods:
        test_groups_aliases_and_scopes() (None): Verify that groups aliases and scopes.

    Example:
        None.
    """

    def test_groups_aliases_and_scopes(self):
        """Verify that groups aliases and scopes.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        source = """from __future__ import annotations
from services import Z, A
from fastapi import Request, FastAPI
import json
from pathlib import Path
import base64 as codec

def probe():
    from .context import actor
    from pydantic import BaseModel
    import sys
"""
        expected = """from __future__ import annotations

import base64 as codec
import json
from pathlib import Path

from fastapi import FastAPI, Request

from services import A, Z

def probe():
    import sys

    from pydantic import BaseModel

    from .context import actor
"""
        self.assertEqual(ordered(source, {"services"}), expected)
        self.assertEqual(ordered(expected, {"services"}), expected)
