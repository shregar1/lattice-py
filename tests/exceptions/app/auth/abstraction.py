"""Define the common interface for tests.exceptions.app.auth.

Use this module when assembling fixtures and test helpers for auth app exceptions.

Class:
    IAuthExceptionTest: Define the shared auth exception test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.exceptions.app.abstraction import IAppExceptionTest


class IAuthExceptionTest(IAppExceptionTest):
    """Define the shared auth exception test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
