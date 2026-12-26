from typing import Final

from constants.layer.abstraction import ILayerConstant


class Middleware(ILayerConstant):
    AGENT_ACCESS: Final[str] = "AGENT_ACCESS"
    BLACKLIST: Final[str] = "BLACKLIST"
    CONDITIONAL_CACHE: Final[str] = "CONDITIONAL_CACHE"
    ECDH_DECRYPTION: Final[str] = "ECDH_DECRYPTION"
    EXCEPTION: Final[str] = "EXCEPTION"
    INJECTION_VALIDATION: Final[str] = "INJECTION_VALIDATION"
    JWT_AUTHENTICATION: Final[str] = "JWT_AUTHENTICATION"
    PAYLOAD_SIZE: Final[str] = "PAYLOAD_SIZE"
    PII_REDACTION: Final[str] = "PII_REDACTION"
    RATE_LIMIT: Final[str] = "RATE_LIMIT"
    REQUEST_CONTEXT: Final[str] = "REQUEST_CONTEXT"
    SECRET_LEAK: Final[str] = "SECRET_LEAK"
    SECURITY_HEADERS: Final[str] = "SECURITY_HEADERS"
    STAFF_ACCESS_LOG: Final[str] = "STAFF_ACCESS_LOG"
    TRANSACTION_LOG: Final[str] = "TRANSACTION_LOG"
    WEBSOCKET_CONTEXT: Final[str] = "WEBSOCKET_CONTEXT"
    WEBSOCKET_EXCEPTION: Final[str] = "WEBSOCKET_EXCEPTION"
    WEBSOCKET_MESSAGE: Final[str] = "WEBSOCKET_MESSAGE"
    WEBSOCKET_ORIGIN: Final[str] = "WEBSOCKET_ORIGIN"
    WHITELIST: Final[str] = "WHITELIST"

    @property
    def entity(self) -> str:
        return type(self).__name__
