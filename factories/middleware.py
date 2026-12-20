from typing import Any

from abstractions.middleware import MiddlewareLayer
from constants.layer.middleware import Middleware
from factories.abstraction import IFactory
from middlewares.auth.jwt import JWTAuthenticationMiddleware
from middlewares.encryption.ecdh import ECDHDecryptionMiddleware
from middlewares.exception import ExceptionMiddleware
from middlewares.request.agent import AgentAccessMiddleware
from middlewares.request.blacklist import BlacklistMiddleware
from middlewares.request.cache import ConditionalCacheMiddleware
from middlewares.request.context import RequestContextMiddleware
from middlewares.request.payload_size import PayloadSizeMiddleware
from middlewares.request.rate_limit import RateLimitMiddleware
from middlewares.request.security_headers import SecurityHeadersMiddleware
from middlewares.request.whitelist import WhitelistMiddleware
from middlewares.validation.injection import InjectionValidationMiddleware
from middlewares.validation.pii import PIIRedactionMiddleware
from middlewares.validation.secret_leak import SecretLeakMiddleware
from middlewares.websocket.context import WebSocketContextMiddleware
from middlewares.websocket.exception import WebSocketExceptionMiddleware
from middlewares.websocket.message import WebSocketMessageMiddleware
from middlewares.websocket.origin import WebSocketOriginMiddleware


class MiddlewareFactory(IFactory[MiddlewareLayer]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            Middleware.AGENT_ACCESS: AgentAccessMiddleware,
            Middleware.BLACKLIST: BlacklistMiddleware,
            Middleware.CONDITIONAL_CACHE: ConditionalCacheMiddleware,
            Middleware.ECDH_DECRYPTION: ECDHDecryptionMiddleware,
            Middleware.EXCEPTION: ExceptionMiddleware,
            Middleware.INJECTION_VALIDATION: InjectionValidationMiddleware,
            Middleware.JWT_AUTHENTICATION: JWTAuthenticationMiddleware,
            Middleware.PAYLOAD_SIZE: PayloadSizeMiddleware,
            Middleware.PII_REDACTION: PIIRedactionMiddleware,
            Middleware.RATE_LIMIT: RateLimitMiddleware,
            Middleware.REQUEST_CONTEXT: RequestContextMiddleware,
            Middleware.SECRET_LEAK: SecretLeakMiddleware,
            Middleware.SECURITY_HEADERS: SecurityHeadersMiddleware,
            Middleware.WEBSOCKET_CONTEXT: WebSocketContextMiddleware,
            Middleware.WEBSOCKET_EXCEPTION: WebSocketExceptionMiddleware,
            Middleware.WEBSOCKET_MESSAGE: WebSocketMessageMiddleware,
            Middleware.WEBSOCKET_ORIGIN: WebSocketOriginMiddleware,
            Middleware.WHITELIST: WhitelistMiddleware,
        }
