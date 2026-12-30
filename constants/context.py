"""Define the supported values for context.

Import Context from constants.context.

Class:
    Context: Define the supported values for context.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.context import Context
    >>> hasattr(Context, "AGENT")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class Context(IConstant):
    """Define the supported values for context.

    Attributes:
        AGENT (Final[str]): Named value for agent.
        URN (Final[str]): Named value for urn.
        REFERENCE_URN (Final[str]): Named value for reference urn.
        TENANT_URN (Final[str]): Named value for tenant urn.
        USER_URN (Final[str]): Named value for user urn.
        USER_TYPE_CODE (Final[str]): Named value for user type code.
        SESSION_URN (Final[str]): Named value for session urn.
        API_NAME (Final[str]): Named value for api name.
        IP_ADDRESS (Final[str]): Named value for ip address.
        USER_AGENT (Final[str]): Named value for user agent.
        CLAIMS (Final[str]): Named value for claims.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.context import Context
        >>> hasattr(Context, "AGENT")
        True
    """

    AGENT: Final[str] = "agent"
    URN: Final[str] = "urn"
    REFERENCE_URN: Final[str] = "reference_urn"
    TENANT_URN: Final[str] = "tenant_urn"
    USER_URN: Final[str] = "user_urn"
    USER_TYPE_CODE: Final[str] = "user_type_code"
    SESSION_URN: Final[str] = "session_urn"
    API_NAME: Final[str] = "api_name"
    IP_ADDRESS: Final[str] = "ip_address"
    USER_AGENT: Final[str] = "user_agent"
    CLAIMS: Final[str] = "claims"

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
        return "Context"
