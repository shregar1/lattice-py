"""Test parsing and validation of file docstrings.

Run these cases with python -m pytest tests/dtos/docstrings/test_file.py.

Class:
    FileDocstringDTOTests: Exercise file docstring DTO behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from unittest import TestCase

from dependencies.dto import DTODependency
from dtos.docstrings import FileDocstringDTO
from tests.dtos.docstrings.abstraction import IDocstringDTOTest


class FileDocstringDTOTests(IDocstringDTOTest, TestCase):
    """Exercise file docstring DTO behavior.

    Attributes:
        None.

    Methods:
        test_resolves_registered_schema_and_rejects_missing_sections() (None): Verify that resolves registered schema and rejects missing sections.

    Example:
        None.
    """

    def test_resolves_registered_schema_and_rejects_missing_sections(self):
        """Verify that resolves registered schema and rejects missing sections.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        schema = DTODependency(FileDocstringDTO.__name__).resolve()
        self.assertIs(schema, FileDocstringDTO)
        text = "Describe this interface.\n\nUsed by callers.\n\nClass:\n    None.\n\nMethod:\n    None.\n\nVar:\n    None.\n\nExample:\n    None."
        parsed = schema.from_docstring(text)
        indented = text.replace("\n", "\n    ")
        self.assertEqual(schema.from_docstring(indented), parsed)
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("    ", "", 1))
        self.assertEqual(parsed.summary, "Describe this interface.")
        self.assertEqual(parsed.description, "Used by callers.")
        self.assertEqual(list(parsed.model_dump(by_alias=True))[2:], ["Class", "Method", "Var", "Example"])
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("Class:", "Unknown:"))
        with self.assertRaises(ValueError):
            schema.from_docstring(text + "\n\nClass:\n    None.")
