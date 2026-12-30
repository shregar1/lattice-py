"""Define the supported values for configuration.

Import Configuration from constants.layer.configuration.

Class:
    Configuration: Define the supported values for configuration.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.configuration import Configuration
    >>> hasattr(Configuration, "AGENT")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Configuration(ILayerConstant):
    # Add each configuration here. The value is the name itself.
    """Define the supported values for configuration.

    Attributes:
        AGENT (Final[str]): Named value for agent.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.configuration import Configuration
        >>> hasattr(Configuration, "AGENT")
        True
    """

    AGENT: Final[str] = "AGENT"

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
