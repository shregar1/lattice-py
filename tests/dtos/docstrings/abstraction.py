"""Define the common interface for tests.dtos.docstrings.

Use this module when assembling fixtures and test helpers for docstrings dtos.

Class:
    IDocstringDTOTest: Share the parent DTO test contract across documentation tests.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.dtos.abstraction import IDTOTest


class IDocstringDTOTest(IDTOTest):
    """Share the parent DTO test contract across documentation tests.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
