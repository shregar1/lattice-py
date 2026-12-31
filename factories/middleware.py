"""Select and construct middleware implementations.

Import MiddlewareFactory from factories.middleware. Resolve registered implementations through the corresponding dependency.

Class:
    MiddlewareFactory: Select and construct middleware implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.middleware import MiddlewareFactory
    >>> callable(MiddlewareFactory.registry)
    True
"""

from typing import Any

from fastapi import FastAPI

from abstractions.middleware import MiddlewareLayer
from constants.layer.middleware import Middleware
from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.middleware.blacklist import BlacklistType
from controllers.health.metrics import MonitoringMiddleware
from dependencies.middleware import MiddlewareDependency
from dependencies.service import ServiceDependency
from dependencies.utility import UtilityDependency
from factories.abstraction import IFactory
from middlewares.access.agent import AgentAccessMiddleware
from middlewares.access.blacklist import BlacklistMiddleware
from middlewares.access.rate_limit import RateLimitMiddleware
from middlewares.access.whitelist import WhitelistMiddleware
from middlewares.auth.jwt import JWTAuthenticationMiddleware
from middlewares.encryption.ecdh import ECDHDecryptionMiddleware
from middlewares.exception import ExceptionMiddleware
from middlewares.logging.staff_access_log import StaffAccessLogMiddleware
from middlewares.logging.transaction_log import TransactionLogMiddleware
from middlewares.request.concurrency import HTTPConcurrencyMiddleware
from middlewares.request.context import RequestContextMiddleware
from middlewares.request.path import PathMiddleware
from middlewares.request.payload_size import PayloadSizeMiddleware
from middlewares.request.upload_concurrency import UploadConcurrencyMiddleware
from middlewares.response.cache import ConditionalCacheMiddleware
from middlewares.response.compression import CompressionMiddleware
from middlewares.response.security_headers import SecurityHeadersMiddleware
from middlewares.validation.injection import InjectionValidationMiddleware
from middlewares.validation.pii import PIIRedactionMiddleware
from middlewares.validation.secret_leak import SecretLeakMiddleware
from middlewares.websocket.context import WebSocketContextMiddleware
from middlewares.websocket.exception import WebSocketExceptionMiddleware
from middlewares.websocket.message import WebSocketMessageMiddleware
from middlewares.websocket.origin import WebSocketOriginMiddleware


class MiddlewareFactory(IFactory[MiddlewareLayer]):
    """Select and construct middleware implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to middleware implementations.
        install_stack(app, *, settings, apis, logs, transactions, rate_limit, rate_client, cache, blacklist, jwt, device_signer) (None): Install stack.

    Example:
        >>> from factories.middleware import MiddlewareFactory
        >>> callable(MiddlewareFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to middleware implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Middleware.COMPRESSION: CompressionMiddleware,
            Middleware.HTTP_CONCURRENCY: HTTPConcurrencyMiddleware,
            Middleware.UPLOAD_CONCURRENCY: UploadConcurrencyMiddleware,
            Middleware.PATH: PathMiddleware,
            Middleware.MONITORING: MonitoringMiddleware,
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
            Middleware.STAFF_ACCESS_LOG: StaffAccessLogMiddleware,
            Middleware.TRANSACTION_LOG: TransactionLogMiddleware,
            Middleware.WEBSOCKET_CONTEXT: WebSocketContextMiddleware,
            Middleware.WEBSOCKET_EXCEPTION: WebSocketExceptionMiddleware,
            Middleware.WEBSOCKET_MESSAGE: WebSocketMessageMiddleware,
            Middleware.WEBSOCKET_ORIGIN: WebSocketOriginMiddleware,
            Middleware.WHITELIST: WhitelistMiddleware,
        }

    @staticmethod
    def install_stack(
        app: FastAPI,
        *,
        settings: Any,
        apis: Any,
        logs: Any,
        transactions: Any,
        rate_limit: Any,
        rate_client: Any,
        cache: Any,
        blacklist: Any,
        jwt: Any,
        device_signer: Any,
    ) -> None:
        """Install stack.

        Args:
            app (FastAPI): Application that owns the request lifecycle.
            settings (Any): Runtime configuration for this component.
            apis (Any): Apis.
            logs (Any): Logs.
            transactions (Any): Transactions.
            rate_limit (Any): Rate limit.
            rate_client (Any): Rate client.
            cache (Any): Previously resolved values available for reuse.
            blacklist (Any): Blacklist.
            jwt (Any): Jwt.
            device_signer (Any): Device signer.

        Returns:
            None.

        Raises:
            None.
        """

        def install(key: str, **options: Any) -> None:
            """Install middleware.

            Args:
                key (str): Lookup key for the requested entry.
                options (Any): Options controlling the operation.

            Returns:
                None.

            Raises:
                None.
            """
            app.add_middleware(MiddlewareDependency(key).get_class(), **options)

        production = settings.environment == "production"
        public = ["/health", "/ready"]
        if not production:
            public.extend(("/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect"))
        # Last added runs first. Compression needs the original ASGI response frames.
        install(
            Middleware.STAFF_ACCESS_LOG,
            apis=apis,
            service=ServiceDependency(Service.STAFF_ACCESS).resolve(repository=logs),
        )
        install(
            Middleware.COMPRESSION,
            compressor=UtilityDependency(Utility.PAYLOAD_COMPRESSION).resolve(
                algorithms=settings.http_compression,
                minimum_bytes=settings.http_compression_min_bytes,
            ),
        )
        install(Middleware.UPLOAD_CONCURRENCY, max_concurrent=settings.max_concurrent_uploads)
        install(Middleware.WHITELIST)
        install(
            Middleware.RATE_LIMIT,
            limit=rate_limit,
            client=rate_client,
            prefix=cache.prefix,
            use_environment=False,
        )
        install(Middleware.AGENT_ACCESS, apis=apis)
        install(Middleware.BLACKLIST, blacklist=blacklist, types=BlacklistType.AFTER_LOGIN)
        install(Middleware.JWT_AUTHENTICATION, jwt_utility=jwt, public_paths=public, apis=apis)
        install(Middleware.BLACKLIST, blacklist=blacklist, types=BlacklistType.BEFORE_LOGIN)
        install(Middleware.WEBSOCKET_MESSAGE)
        install(Middleware.WEBSOCKET_ORIGIN)
        install(Middleware.WEBSOCKET_CONTEXT)
        install(Middleware.WEBSOCKET_EXCEPTION)
        install(Middleware.PAYLOAD_SIZE)
        install(Middleware.PATH)
        install(
            Middleware.HTTP_CONCURRENCY,
            max_in_flight=settings.max_in_flight,
            budget=UtilityDependency(Utility.REQUEST_BUDGET).resolve(
                maximum=settings.max_in_flight,
                deadline=settings.read_timeout_seconds,
                target_ms=settings.adaptive_target_ms,
            ),
        )
        install(Middleware.EXCEPTION)
        install(Middleware.MONITORING, token=settings.metrics_token)
        install(Middleware.TRANSACTION_LOG, writer=transactions)
        install(Middleware.REQUEST_CONTEXT, signer=device_signer)
        install(Middleware.SECURITY_HEADERS)
