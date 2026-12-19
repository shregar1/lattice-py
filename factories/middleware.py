from typing import Any

from factories.abstraction import IFactory
from middlewares import IMiddleware
from middlewares.auth.jwt import JWTAuthenticationMiddleware
from middlewares.encryption.ecdh import ECDHDecryptionMiddleware
from middlewares.exception import ExceptionMiddleware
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


class MiddlewareFactory(IFactory[IMiddleware]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "PayloadSizeMiddleware": PayloadSizeMiddleware,
            "ConditionalCacheMiddleware": ConditionalCacheMiddleware,
            "ECDHDecryptionMiddleware": ECDHDecryptionMiddleware,
            "ExceptionMiddleware": ExceptionMiddleware,
            "InjectionValidationMiddleware": InjectionValidationMiddleware,
            "JWTAuthenticationMiddleware": JWTAuthenticationMiddleware,
            "PIIRedactionMiddleware": PIIRedactionMiddleware,
            "RateLimitMiddleware": RateLimitMiddleware,
            "RequestContextMiddleware": RequestContextMiddleware,
            "SecretLeakMiddleware": SecretLeakMiddleware,
            "SecurityHeadersMiddleware": SecurityHeadersMiddleware,
            "WhitelistMiddleware": WhitelistMiddleware,
            "WebSocketContextMiddleware": WebSocketContextMiddleware,
            "WebSocketExceptionMiddleware": WebSocketExceptionMiddleware,
            "WebSocketMessageMiddleware": WebSocketMessageMiddleware,
            "WebSocketOriginMiddleware": WebSocketOriginMiddleware,
        }
