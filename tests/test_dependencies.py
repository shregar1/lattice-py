"""Test dependencies behavior.

Run these cases with python -m pytest tests/test_dependencies.py.

Class:
    None.

Method:
    test_controller_constructor_resolves_nested_overrides_once_per_request_and_unwinds() (None): Verify that controller constructor resolves nested overrides once per request and unwinds.
    test_redis_dependency_is_shared_across_requests_and_closed_by_lifespan(tmp_path, monkeypatch) (None): Verify that redis dependency is shared across requests and closed by lifespan.

Var:
    None.

Example:
    None.
"""

import httpx
import pytest
from typing import Annotated
from unittest.mock import AsyncMock

from fastapi import APIRouter, Depends, FastAPI, Request

from app import Application
from configurations.runtime import Settings
from constants.layer.orchestrator import Orchestrator
from constants.layer.service import Service
from constants.layer.utility import Utility
from controllers.abstraction import IController
from dependencies.orchestrator import OrchestratorDependency
from dependencies.service import ServiceDependency
from dependencies.utility import UtilityDependency
from orchestrator.api.v1.upload import UploadOrchestrator
from services.upload import UploadService
from utilities.cache.redis import RedisUtility
from utilities.hmac import DeviceHMAC
from utilities.security.blacklist import BlacklistUtility
from utilities.security.jwt import JWTUtility


@pytest.mark.asyncio
async def test_controller_constructor_resolves_nested_overrides_once_per_request_and_unwinds():
    """Verify that controller constructor resolves nested overrides once per request and unwinds.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    app = FastAPI()
    events = []
    controllers = []
    upload_dependency = Depends(OrchestratorDependency(Orchestrator.UPLOAD))

    async def request_name(request: Request):
        """Request name.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Any: Request name result.

        Raises:
            None.
        """
        return request.headers["x-request-id"]

    async def scoped_service(name: Annotated[str, Depends(request_name)]):
        """Return scoped service.

        Args:
            name (str): Name that identifies the requested item.

        Returns:
            Iterator: Values yielded during scoped service.

        Raises:
            None.
        """
        events.append(("opened", name))
        try:
            yield UploadService(storage=object(), records=object())
        finally:
            events.append(("closed", name))

    class Probe(IController):
        """Provide a probe fixture for dependencies tests.

        Attributes:
            path (str): Location of the target resource.
            upload (UploadOrchestrator): Injected upload orchestrator.
            entity (str): Name used to identify the component within its layer.

        Methods:
            handle(request, service) (dict): Handle the probe request and return its response.

        Example:
            None.
        """

        path = "/probe"

        def __init__(self, upload: UploadOrchestrator = upload_dependency):
            """Initialize Probe with upload.

            Args:
                upload (UploadOrchestrator): Injected upload orchestrator.

            Returns:
                None.

            Raises:
                None.
            """
            super().__init__()
            self.upload = upload
            controllers.append(self)

        async def handle(
            self,
            request: Request,
            service: Annotated[UploadService, Depends(ServiceDependency(Service.UPLOAD))],
        ):
            """Handle the probe request and return its response.

            Args:
                request (Request): Incoming request and its scoped state.
                service (UploadService): Service responsible for the underlying business operation.

            Returns:
                dict: Response for the probe endpoint.

            Raises:
                RuntimeError: Simulated handler failure.
            """
            name = request.headers["x-request-id"]
            assert self.upload.service is service
            events.append(("handled", name))
            if name == "failure":
                raise RuntimeError("simulated handler failure")
            return {"name": name}

        @property
        def entity(self):
            """Return the name used to identify this component in its layer.

            Args:
                None.

            Returns:
                str: Layer entity name.

            Raises:
                None.
            """
            return "Probe"

    router = APIRouter()
    Probe.register(router)
    app.include_router(router)
    # Override with a new equivalent key after registration, as a consuming app would.
    app.dependency_overrides[ServiceDependency(Service.UPLOAD)] = scoped_service
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        first = await client.get("/probe", headers={"x-request-id": "first"})
        assert first.json() == {"name": "first"}
        with pytest.raises(RuntimeError, match="simulated handler failure"):
            await client.get("/probe", headers={"x-request-id": "failure"})

    assert events == [
        (event, name) for name in ("first", "failure") for event in ("opened", "handled", "closed")
    ]
    first, second = controllers
    assert first is not second
    assert first.upload is not second.upload
    assert first.upload.service is not second.upload.service


@pytest.mark.asyncio
async def test_redis_dependency_is_shared_across_requests_and_closed_by_lifespan(tmp_path, monkeypatch):
    """Verify that redis dependency is shared across requests and closed by lifespan.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path))
    token = app.state.jwt.create_access_token("user", user_type_code="ADMIN")
    close = AsyncMock(wraps=app.state.cache.close)
    monkeypatch.setattr(app.state.cache, "close", close)

    @app.get("/counter")
    async def counter(
        cache: Annotated[RedisUtility, Depends(UtilityDependency(Utility.REDIS))],
        jwt: Annotated[JWTUtility, Depends(UtilityDependency(Utility.JWT))],
        policy: Annotated[BlacklistUtility, Depends(UtilityDependency(Utility.BLACKLIST))],
    ):
        """Return counter.

        Args:
            cache (RedisUtility): Previously resolved values available for reuse.
            jwt (JWTUtility): Injected JWT utility.
            policy (BlacklistUtility): Injected blacklist utility.

        Returns:
            Any: Counter result.

        Raises:
            None.
        """
        assert jwt is app.state.jwt
        assert policy is app.state.blacklist
        assert cache is app.state.cache
        return await cache.increment("counter")

    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
            headers={
                "X-Device-Fingerprint": DeviceHMAC.from_env().issue(),
                "X-Reference-ID": "counter-test",
                "authorization": f"Bearer {token}",
            },
        ) as client,
    ):
        assert (await client.get("/counter")).json() == 1
        assert (await client.get("/counter")).json() == 2
        close.assert_not_awaited()
    close.assert_awaited_once_with()
