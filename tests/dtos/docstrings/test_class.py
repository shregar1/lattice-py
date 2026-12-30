"""Test parsing and validation of class docstrings.

Run these cases with python -m pytest tests/dtos/docstrings/test_class.py.

Class:
    ClassDocstringDTOTests: Exercise class docstring DTO behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from unittest import TestCase

from dependencies.dto import DTODependency
from dtos.docstrings import ClassDocstringDTO
from tests.dtos.docstrings.abstraction import IDocstringDTOTest


class ClassDocstringDTOTests(IDocstringDTOTest, TestCase):
    """Exercise class docstring DTO behavior.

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
        schema = DTODependency(ClassDocstringDTO.__name__).resolve()
        self.assertIs(schema, ClassDocstringDTO)
        text = "Describe this interface.\n\nUsed by callers.\n\nAttributes:\n    value (int): Input.\n\nMethods:\n    None.\n\nExample:\n    None."
        parsed = schema.from_docstring(text)
        indented = text.replace("\n", "\n    ")
        self.assertEqual(schema.from_docstring(indented), parsed)
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("    ", "", 1))
        self.assertEqual(parsed.summary, "Describe this interface.")
        self.assertEqual(parsed.description, "Used by callers.")
        self.assertEqual(list(parsed.model_dump(by_alias=True))[2:], ["Attributes", "Methods", "Example"])
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("Attributes:", "Unknown:"))
        with self.assertRaises(ValueError):
            schema.from_docstring(text + "\n\nAttributes:\n    None.")
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("Example:\n    None.", "Example:\n    prose"))
