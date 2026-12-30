from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.exceptions import RequestValidationError
from redis.asyncio import Redis
from sqlalchemy.exc import DBAPIError
from starlette.exceptions import HTTPException

from abstractions import ExceptionLayer
from abstractions.router import API_ATTRIBUTE
from configurations.runtime import Settings
from constants.api.definition import APIS
from constants.layer.utility import Utility
from constants.middleware import RateLimit
from constants.middleware.blacklist import BlacklistType
from constants.request_headers import header_parameters
from controllers.api.v1.upload import UploadController
from controllers.health.metrics import MonitoringMiddleware
from controllers.health.routes import router as probes
from dependencies.utility import UtilityDependency
from dtos.middleware.api_definition import APIDefinitionDTO
from dtos.middleware.rate_limit import RateLimitDTO
from middlewares import (
    AgentAccessMiddleware,
    BlacklistMiddleware,
    CompressionMiddleware,
    ExceptionMiddleware,
    JWTAuthenticationMiddleware,
    PathMiddleware,
    PayloadSizeMiddleware,
    RateLimitMiddleware,
    RequestContextMiddleware,
    SecurityHeadersMiddleware,
    StaffAccessLogMiddleware,
    TransactionLogMiddleware,
    UploadConcurrencyMiddleware,
    WebSocketContextMiddleware,
    WebSocketExceptionMiddleware,
    WebSocketMessageMiddleware,
    WebSocketOriginMiddleware,
    WhitelistMiddleware,
)
from orchestrator.readiness import ReadinessOrchestrator
from repositories.blacklist import BlacklistRepository
from repositories.local_upload import LocalDocuments
from repositories.middleware_log import MiddlewareLogRepository
from repositories.upload import UploadRepository
from services.readiness import ReadinessService
from services.staff_access import StaffAccessService
from services.transaction_log import TransactionLogWriter
from services.upload import Records, Storage
from utilities.cache.redis import RedisUtility, close_redis
from utilities.database.mongo import MongoDatabaseUtility
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.document.claims import UploadClaims
from utilities.document.scanner import DocumentScanner
from utilities.hmac import DeviceHMAC
from utilities.request.client import trusted_proxies
from utilities.request.response import (
    handle_database_error,
    handle_exception,
    handle_http_error,
    handle_validation_error,
)
from utilities.security.blacklist import BlacklistUtility
from utilities.security.jwt import JWTUtility
from utilities.storage.s3 import S3StorageUtility


class Application(FastAPI):
    """Assemble the API and manage the lifespan of its local resources."""

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        storage: Storage | None = None,
        records: Records | None = None,
        blacklist_repository: BlacklistRepository | None = None,
        rate_limit: RateLimitDTO = RateLimit.GLOBAL,
    ) -> None:
        settings = settings or Settings.from_env()
        trusted_proxies()  # Reject invalid network settings before accepting requests.
        production = settings.environment == "production"
        device_signer = DeviceHMAC.from_env(production=production)
        jwt = JWTUtility(
            secret=settings.jwt_secret,
            refresh_secret=settings.refresh_secret,
            previous_secret=settings.previous_secret,
            previous_refresh_secret=settings.previous_refresh_secret,
        )
        blacklist = BlacklistUtility(max_stale_seconds=settings.blacklist_max_stale_seconds)
        cache = RedisUtility(url=settings.redis_url)
        rate_client = (
            Redis.from_url(
                settings.rate_limit_url,
                socket_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
                socket_connect_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
            )
            if settings.rate_limit_url
            else None
        )

        local = LocalDocuments(settings.local_directory)
        s3 = S3StorageUtility(bucket=settings.bucket) if settings.bucket and storage is None else None
        db = PostgresDatabaseUtility(url=settings.database_url) if settings.database_url else None
        mongo = (
            MongoDatabaseUtility(url=settings.mongo_url)
            if settings.mongo_url and blacklist_repository is None
            else None
        )
        if mongo is not None:
            blacklist_repository = BlacklistRepository(mongo_database=mongo)

        logs = MiddlewareLogRepository(db, settings.local_directory)
        transactions = TransactionLogWriter(logs)

        @asynccontextmanager
        async def lifespan(_: FastAPI) -> AsyncIterator[None]:
            async with AsyncExitStack() as stack:
                stack.push_async_callback(cache.close)
                if rate_client is not None:
                    stack.push_async_callback(close_redis, rate_client)
                if s3 is not None:
                    stack.push_async_callback(s3.close)
                if db is not None:
                    stack.push_async_callback(db.disconnect)
                if mongo is not None:
                    stack.push_async_callback(mongo.disconnect)
                if blacklist_repository is not None:
                    stack.push_async_callback(blacklist.stop)
                    await blacklist.start(blacklist_repository)
                await logs.initialize()
                await stack.enter_async_context(transactions.running())
                yield

        super().__init__(
            title=settings.title, lifespan=lifespan, openapi_url=None if production else "/openapi.json"
        )
        self.state.storage = storage or s3 or local
        self.state.records = records or (
            UploadRepository(postgres_database=db, storage=s3 if production else None)
            if db is not None
            else local
        )
        self.state.blacklist = blacklist
        self.state.last_readiness_check = 0
        self.state.upload_claims = UploadClaims(rate_client, cache.prefix)
        self.state.scanner = DocumentScanner(settings.scanner_socket) if settings.scanner_socket else None
        self.state.database = db
        self.state.logs = logs
        self.state.jwt = jwt
        self.state.cache = cache
        self.dependency_overrides[UtilityDependency(Utility.REDIS)] = lambda: cache
        self.dependency_overrides[UtilityDependency(Utility.JWT)] = lambda: jwt
        self.dependency_overrides[UtilityDependency(Utility.BLACKLIST)] = lambda: blacklist
        if db is not None:
            self.dependency_overrides[UtilityDependency(Utility.POSTGRES_DATABASE)] = lambda: db
        if mongo is not None:
            self.dependency_overrides[UtilityDependency(Utility.MONGO_DATABASE)] = lambda: mongo
        if s3 is not None:
            self.dependency_overrides[UtilityDependency(Utility.STORAGE_S3)] = lambda: s3

        self.add_exception_handler(ExceptionLayer, handle_exception)
        self.add_exception_handler(DBAPIError, handle_database_error)
        self.add_exception_handler(HTTPException, handle_http_error)
        self.add_exception_handler(RequestValidationError, handle_validation_error)
        self.include_router(probes)
        router = APIRouter()
        controllers = [UploadController]
        apis = APIS
        if settings.document_read:
            from constants.api.definition.metadata import DOCUMENT_METADATA
            from controllers.api.v1.metadata import MetadataController

            controllers.append(MetadataController)
            apis = (*apis, DOCUMENT_METADATA)
        self.state.api_definition = APIDefinitionDTO(apis=apis)
        apis = self.state.api_definition.apis
        declared = tuple(getattr(controller.handle, API_ATTRIBUTE, (None,))[0] for controller in controllers)
        if len(declared) != len(apis) or any(api not in declared for api in apis):
            raise ValueError("Controller declarations must match the enabled API definitions")
        for controller in controllers:
            controller.register(router)
        self.state.readiness = ReadinessOrchestrator(ReadinessService(self.state))
        self.include_router(router)

        public = ["/health", "/ready"]
        if not production:
            public.extend(("/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect"))
        # Last added runs first. Compression needs the original ASGI response frames.
        self.add_middleware(StaffAccessLogMiddleware, apis=apis, service=StaffAccessService(logs))
        self.add_middleware(CompressionMiddleware)
        self.add_middleware(UploadConcurrencyMiddleware, max_concurrent=settings.max_concurrent_uploads)
        self.add_middleware(WhitelistMiddleware)
        self.add_middleware(
            RateLimitMiddleware,
            limit=rate_limit,
            client=rate_client,
            prefix=cache.prefix,
            use_environment=False,
        )
        self.add_middleware(AgentAccessMiddleware, apis=apis)
        self.add_middleware(BlacklistMiddleware, blacklist=blacklist, types=BlacklistType.AFTER_LOGIN)
        self.add_middleware(JWTAuthenticationMiddleware, jwt_utility=jwt, public_paths=public, apis=apis)
        self.add_middleware(BlacklistMiddleware, blacklist=blacklist, types=BlacklistType.BEFORE_LOGIN)
        self.add_middleware(WebSocketMessageMiddleware)
        self.add_middleware(WebSocketOriginMiddleware)
        self.add_middleware(WebSocketContextMiddleware)
        self.add_middleware(WebSocketExceptionMiddleware)
        self.add_middleware(PayloadSizeMiddleware)
        self.add_middleware(PathMiddleware)
        self.add_middleware(ExceptionMiddleware)
        self.add_middleware(MonitoringMiddleware, token=settings.metrics_token)
        self.add_middleware(TransactionLogMiddleware, writer=transactions)
        self.add_middleware(RequestContextMiddleware, signer=device_signer)
        self.add_middleware(SecurityHeadersMiddleware)

    def openapi(self) -> dict:
        document = super().openapi()
        for item in document.get("paths", {}).values():
            for operation in item.values():
                if not isinstance(operation, dict):
                    continue
                parameters = operation.setdefault("parameters", [])
                existing = {p.get("name", "").lower() for p in parameters if p.get("in") == "header"}
                parameters.extend(p for p in header_parameters() if p["name"].lower() not in existing)
        return document
