"""Define the common interface for tests.middlewares.validation.

Use this module when assembling fixtures and test helpers for validation middlewares.

Class:
    IValidationMiddlewareTest: Define the shared validation middleware test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.middlewares.abstraction import IMiddlewareTest


class IValidationMiddlewareTest(IMiddlewareTest):
    """Define the shared validation middleware test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
