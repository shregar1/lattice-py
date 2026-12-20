from typing import Final

from constants.abstraction import IConstant


class Context(IConstant):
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
        return "Context"
