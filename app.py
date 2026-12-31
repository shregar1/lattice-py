"""Assemble the FastAPI routes, middleware and application-scoped providers.

Instantiate Application with the resources for one deployment. Importing this module does not start an HTTP server.

Class:
    Application: Assemble the FastAPI routes, middleware and application-scoped providers.

Method:
    None.

Var:
    None.

Example:
    >>> from app import Application
    >>> callable(Application.openapi)
    True
"""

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
from constants.layer.orchestrator import Orchestrator
from constants.layer.repository import Repository
from constants.layer.service import Service
from constants.layer.utility import Utility
from constants.middleware import RateLimit
from constants.request_headers import header_parameters
from controllers.api.v1.upload import UploadController
from controllers.health.routes import router as probes
from dependencies.dto import dto_type
from dependencies.orchestrator import OrchestratorDependency
from dependencies.repository import RepositoryDependency
from dependencies.service import ServiceDependency
from dependencies.utility import UtilityDependency
from dtos.middleware.api_definition import APIDefinitionDTO
from dtos.middleware.rate_limit import RateLimitDTO
from factories.middleware import MiddlewareFactory
from repositories.blacklist import BlacklistRepository
from services.upload import Records, Storage
from utilities.cache.redis import close_redis
from utilities.performance import monitor_loop
from utilities.request.client import trusted_proxies
from utilities.request.response import (
    handle_database_error,
    handle_exception,
    handle_http_error,
    handle_validation_error,
)


class Application(FastAPI):
    """Assemble the FastAPI routes, middleware and application-scoped providers.

    Attributes:
        None.

    Methods:
        openapi() (dict): Publish the API schema with the required correlation headers.

    Example:
        >>> from app import Application
        >>> callable(Application.openapi)
        True
    """

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        storage: Storage | None = None,
        records: Records | None = None,
        blacklist_repository: BlacklistRepository | None = None,
        rate_limit: RateLimitDTO = RateLimit.GLOBAL,
    ) -> None:
        """Configure application resources, request handling and route registration.

        Args:
            settings (Settings | None): Runtime configuration for this component.
            storage (Storage | None): Backend responsible for reading and writing data.
            records (Records | None): Records.
            blacklist_repository (BlacklistRepository | None): Blacklist repository.
            rate_limit (RateLimitDTO): Rate limit.

        Returns:
            None.

        Raises:
            ValueError: Controller declarations must match the enabled API definitions.
        """
        settings = settings or Settings.from_env()
        trusted_proxies()  # Reject invalid network settings before accepting requests.
        production = settings.environment == "production"
        device_signer = UtilityDependency(Utility.DEVICE_HMAC).get_class().from_env(production=production)
        jwt = UtilityDependency(Utility.JWT).resolve(
            secret=settings.jwt_secret,
            refresh_secret=settings.refresh_secret,
            previous_secret=settings.previous_secret,
            previous_refresh_secret=settings.previous_refresh_secret,
        )
        blacklist = UtilityDependency(Utility.BLACKLIST).resolve(
            max_stale_seconds=settings.blacklist_max_stale_seconds
        )
        cache = UtilityDependency(Utility.REDIS).resolve(url=settings.redis_url)
        rate_client = (
            Redis.from_url(
                settings.rate_limit_url,
                socket_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
                socket_connect_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
            )
            if settings.rate_limit_url
            else None
        )

        local = RepositoryDependency(Repository.LOCAL_DOCUMENTS).resolve(settings.local_directory)
        s3 = (
            UtilityDependency(Utility.STORAGE_S3).resolve(bucket=settings.bucket)
            if settings.bucket and storage is None
            else None
        )
        db = (
            UtilityDependency(Utility.POSTGRES_DATABASE).resolve(url=settings.database_url)
            if settings.database_url
            else None
        )
        mongo = (
            UtilityDependency(Utility.MONGO_DATABASE).resolve(url=settings.mongo_url)
            if settings.mongo_url and blacklist_repository is None
            else None
        )
        if mongo is not None:
            blacklist_repository = RepositoryDependency(Repository.BLACKLIST).resolve(mongo_database=mongo)

        logs = RepositoryDependency(Repository.MIDDLEWARE_LOG).resolve(db, settings.local_directory)
        transactions = ServiceDependency(Service.TRANSACTION_LOG).resolve(repository=logs)

        @asynccontextmanager
        async def lifespan(_: FastAPI) -> AsyncIterator[None]:
            """Manage application startup and release resources during shutdown.

            Args:
                _ (FastAPI): _.

            Returns:
                AsyncIterator[None]: Values yielded during lifespan.

            Raises:
                None.
            """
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
                await stack.enter_async_context(monitor_loop())
                yield

        super().__init__(
            title=settings.title, lifespan=lifespan, openapi_url=None if production else "/openapi.json"
        )
        self.state.max_connections = settings.max_connections
        self.state.storage = storage or s3 or local
        self.state.records = records or (
            RepositoryDependency(Repository.UPLOAD).resolve(
                postgres_database=db, storage=s3 if production else None
            )
            if db is not None
            else local
        )
        self.dependency_overrides[RepositoryDependency(Repository.UPLOAD)] = lambda: self.state.records
        self.state.blacklist = blacklist
        self.state.last_readiness_check = 0
        self.state.upload_claims = UtilityDependency(Utility.UPLOAD_CLAIMS).resolve(rate_client, cache.prefix)
        self.state.scanner = (
            UtilityDependency(Utility.DOCUMENT_SCANNER).resolve(settings.scanner_socket)
            if settings.scanner_socket
            else None
        )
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
        self.dependency_overrides[UtilityDependency(Utility.STORAGE_S3)] = lambda: self.state.storage
        self.dependency_overrides[UtilityDependency(Utility.DOCUMENT_SCANNER)] = lambda: self.state.scanner
        self.dependency_overrides[UtilityDependency(Utility.UPLOAD_CLAIMS)] = lambda: self.state.upload_claims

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
        self.state.api_definition = dto_type(APIDefinitionDTO)(apis=apis)
        apis = self.state.api_definition.apis
        declared = tuple(getattr(controller.handle, API_ATTRIBUTE, (None,))[0] for controller in controllers)
        if len(declared) != len(apis) or any(api not in declared for api in apis):
            raise ValueError("Controller declarations must match the enabled API definitions")
        for controller in controllers:
            controller.register(router)
        self.state.readiness = OrchestratorDependency(Orchestrator.READINESS).resolve(
            service=ServiceDependency(Service.READINESS).resolve(state=self.state)
        )
        self.include_router(router)

        MiddlewareFactory.install_stack(
            self,
            settings=settings,
            apis=apis,
            logs=logs,
            transactions=transactions,
            rate_limit=rate_limit,
            rate_client=rate_client,
            cache=cache,
            blacklist=blacklist,
            jwt=jwt,
            device_signer=device_signer,
        )

    def openapi(self) -> dict:
        """Publish the API schema with the required correlation headers.

        Args:
            None.

        Returns:
            dict: Document returned to the caller.

        Raises:
            None.
        """
        document = super().openapi()
        for item in document.get("paths", {}).values():
            for operation in item.values():
                if not isinstance(operation, dict):
                    continue
                # Keep internal Python handler documentation out of the public API contract.
                if "\n\nArgs:\n" in operation.get("description", ""):
                    operation.pop("description")
                parameters = operation.setdefault("parameters", [])
                existing = {p.get("name", "").lower() for p in parameters if p.get("in") == "header"}
                parameters.extend(p for p in header_parameters() if p["name"].lower() not in existing)
        return document
