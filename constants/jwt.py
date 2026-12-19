from typing import Final

from constants.abstraction import IConstant


class JWT(IConstant):
    ACCESS: Final[str] = "access"
    REFRESH: Final[str] = "refresh"
    HS256: Final[str] = "HS256"
    HS384: Final[str] = "HS384"
    HS512: Final[str] = "HS512"
    RS256: Final[str] = "RS256"
    SUBJECT_CLAIM: Final[str] = "sub"
    TYPE_CLAIM: Final[str] = "type"
    TENANT_CLAIM: Final[str] = "tenant_urn"
    SESSION_CLAIM: Final[str] = "session_urn"
    SCOPES_CLAIM: Final[str] = "scopes"

    @property
    def entity(self) -> str:
        return "JWT"
