"""Test the documentation checker against isolated source files.

Run these tests to verify that stale package, class and parameter inventories fail before review.

Class:
    DocumentationCheckerTests: Exercise the command with valid and stale source inventories.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import io
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import check_docstrings
from tests.scripts.abstraction import IScriptTest


class DocumentationCheckerTests(IScriptTest, TestCase):
    """Exercise the command with valid and stale source inventories.

    Attributes:
        None.

    Methods:
        test_source_inventory() (None): Check valid sources and detect undocumented interface changes.
        test_missing_package_file() (None): Reject an initializer with a stale file inventory.

    Example:
        None.
    """

    def test_source_inventory(self):
        """Check valid sources and detect undocumented interface changes.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        source = Path(check_docstrings.__file__).read_text()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "sample.py"
            with (
                patch.object(check_docstrings, "ROOT", root),
                patch.object(check_docstrings.subprocess, "check_output", return_value=b"sample.py\0"),
                redirect_stdout(io.StringIO()) as output,
            ):
                path.write_text(source)
                self.assertEqual(check_docstrings.main(), 0)
                path.write_text(source.replace("def check_file(path:", "def check_file(other:"))
                self.assertEqual(check_docstrings.main(), 1)
                self.assertIn("Args differ", output.getvalue())
                for addition, expected in (
                    ("class Extra: pass", "Class inventory"),
                    ("async def extra(): pass", "Method inventory"),
                ):
                    path.write_text(source + "\n" + addition)
                    self.assertEqual(check_docstrings.main(), 1)
                    self.assertIn(expected, output.getvalue())

    def test_missing_package_file(self):
        """Reject an initializer with a stale file inventory.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        path = Path(check_docstrings.__file__).with_name("__init__.py")
        errors = check_docstrings.check_file(path, {"__init__.py"})
        self.assertTrue(any("File list differs" in error for error in errors))
