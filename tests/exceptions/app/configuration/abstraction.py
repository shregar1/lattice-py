"""Define the common interface for tests.exceptions.app.configuration.

Use this module when assembling fixtures and test helpers for configuration app exceptions.

Class:
    IConfigurationExceptionTest: Define the shared configuration exception test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.exceptions.app.abstraction import IAppExceptionTest


class IConfigurationExceptionTest(IAppExceptionTest):
    """Define the shared configuration exception test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
