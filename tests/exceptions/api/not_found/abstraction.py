"""Define the common interface for tests.exceptions.api.not_found.

Use this module when assembling fixtures and test helpers for not found exceptions.

Class:
    INotFoundExceptionTest: Define the shared not found exception test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.exceptions.api.abstraction import IAPIExceptionTest


class INotFoundExceptionTest(IAPIExceptionTest):
    """Define the shared not found exception test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
