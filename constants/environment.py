"""Define the supported values for environment.

Import Environment from constants.environment.

Class:
    Environment: Define the supported values for environment.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.environment import Environment
    >>> hasattr(Environment, "DEVELOPMENT")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class Environment(IConstant):
    """Define the supported values for environment.

    Attributes:
        DEVELOPMENT (Final[str]): Named value for development.
        STAGING (Final[str]): Named value for staging.
        PRODUCTION (Final[str]): Named value for production.
        TESTING (Final[str]): Named value for testing.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.environment import Environment
        >>> hasattr(Environment, "DEVELOPMENT")
        True
    """

    DEVELOPMENT: Final[str] = "DEVELOPMENT"
    STAGING: Final[str] = "STAGING"
    PRODUCTION: Final[str] = "PRODUCTION"
    TESTING: Final[str] = "TESTING"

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
        return "Environment"
