"""Define the common interface for tests.exceptions.api.security.

Use this module when assembling fixtures and test helpers for security exceptions.

Class:
    ISecurityExceptionTest: Define the shared security exception test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.exceptions.api.abstraction import IAPIExceptionTest


class ISecurityExceptionTest(IAPIExceptionTest):
    """Define the shared security exception test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
