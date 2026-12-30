"""Define the common interface for tests.middlewares.request.

Use this module when assembling fixtures and test helpers for request middlewares.

Class:
    IRequestMiddlewareTest: Define the shared request middleware test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.middlewares.abstraction import IMiddlewareTest


class IRequestMiddlewareTest(IMiddlewareTest):
    """Define the shared request middleware test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
