"""Define the common interface for tests.

Use this module when assembling fixtures and test helpers for tests.

Class:
    ITest: Define the shared test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from abstractions.test import TestLayer


class ITest(TestLayer):
    """Define the shared test contract.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        None.
    """

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
