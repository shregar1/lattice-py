"""Define the common interface for tests.middlewares.auth.

Use this module when assembling fixtures and test helpers for auth middlewares.

Class:
    IAuthMiddlewareTest: Define the shared auth middleware test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.middlewares.abstraction import IMiddlewareTest


class IAuthMiddlewareTest(IMiddlewareTest):
    """Define the shared auth middleware test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
