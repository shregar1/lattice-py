"""Test parsing and validation of method docstrings.

Run these cases with python -m pytest tests/dtos/docstrings/test_method.py.

Class:
    MethodDocstringDTOTests: Exercise method docstring DTO behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from unittest import TestCase

from dependencies.dto import DTODependency
from dtos.docstrings import MethodDocstringDTO
from tests.dtos.docstrings.abstraction import IDocstringDTOTest


class MethodDocstringDTOTests(IDocstringDTOTest, TestCase):
    """Exercise method docstring DTO behavior.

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
        schema = DTODependency(MethodDocstringDTO.__name__).resolve()
        self.assertIs(schema, MethodDocstringDTO)
        text = "Describe this interface.\n\nUsed by callers.\n\nArgs:\n    value (int): Input.\n\nReturns:\n    int: Output.\n\nRaises:\n    None."
        parsed = schema.from_docstring(text)
        indented = text.replace("\n", "\n    ")
        self.assertEqual(schema.from_docstring(indented), parsed)
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("    ", "", 1))
        self.assertEqual(parsed.summary, "Describe this interface.")
        self.assertEqual(parsed.description, "Used by callers.")
        self.assertEqual(list(parsed.model_dump(by_alias=True))[2:], ["Args", "Returns", "Raises"])
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("Args:", "Unknown:"))
        with self.assertRaises(ValueError):
            schema.from_docstring(text + "\n\nArgs:\n    None.")
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("value (int)", "value"))
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("int: Output.", "Output."))
        with self.assertRaises(ValueError):
            schema.from_docstring(text.replace("Input.", "Input.\n    value (int): Duplicate."))
