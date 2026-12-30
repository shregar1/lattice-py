"""Define the common interface for tests.controllers.api.

Use this module when assembling fixtures and test helpers for controllers.

Class:
    IAPIControllerTest: Define the shared API controller test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.controllers.abstraction import IControllerTest


class IAPIControllerTest(IControllerTest):
    """Define the shared API controller test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
