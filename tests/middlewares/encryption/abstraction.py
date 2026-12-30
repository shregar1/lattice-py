"""Define the common interface for tests.middlewares.encryption.

Use this module when assembling fixtures and test helpers for encryption middlewares.

Class:
    IEncryptionMiddlewareTest: Define the shared encryption middleware test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.middlewares.abstraction import IMiddlewareTest


class IEncryptionMiddlewareTest(IMiddlewareTest):
    """Define the shared encryption middleware test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
