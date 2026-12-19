from typing import Any

from factories.abstraction import IFactory
from middlewares import IMiddleware
from middlewares.auth.jwt import JWTAuthenticationMiddleware
from middlewares.encryption.ecdh import ECDHDecryptionMiddleware
from middlewares.exception import ExceptionMiddleware
from middlewares.request.body_size import BodySizeLimitMiddleware
from middlewares.request.cache import ConditionalCacheMiddleware
from middlewares.request.context import RequestContextMiddleware
from middlewares.request.rate_limit import RateLimitMiddleware
from middlewares.request.security_headers import SecurityHeadersMiddleware
from middlewares.validation.injection import InjectionValidationMiddleware
from middlewares.validation.pii import PIIRedactionMiddleware
from middlewares.validation.secret_leak import SecretLeakMiddleware


class MiddlewareFactory(IFactory[IMiddleware]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "BodySizeLimitMiddleware": BodySizeLimitMiddleware,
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
        }
