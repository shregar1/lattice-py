"""Test mcp behavior.

Run these cases with python -m pytest tests/test_mcp.py.

Class:
    FakeRedis: Provide a fake redis fixture for mcp tests.
    FakeBackend: Provide a fake backend fixture for mcp tests.

Method:
    make_grant() (MCPGrantDTO): Return make grant.
    setting() (MCPSettingDTO): Return setting.
    oauth() (tuple): Return oauth.
    test_shared_code_is_private_and_can_only_be_spent_once(setting, oauth) (None): Verify that shared code is private and can only be spent once.
    test_code_expiry_is_checked_even_after_lookup(setting, oauth, monkeypatch, shared) (None): Verify that code expiry is checked even after lookup.
    test_mcp_sign_in_and_shared_store_outage(setting, oauth) (None): Verify that mcp sign in and shared store outage.
    test_injected_client_keeps_ownership_and_sends_no_session_cookies(setting) (None): Verify that injected client keeps ownership and sends no session cookies.
    test_invalid_tool_results_are_errors(response) (None): Verify that invalid tool results are errors.
    test_tool_results_preserve_enveloped_data_and_empty_success() (None): Verify that tool results preserve enveloped data and empty success.
    configured_agent(monkeypatch, tmp_path, setting) (Any): Return configured agent.
    test_mcp_requires_explicit_opt_in_and_read_access(setting, configured_agent, monkeypatch) (None): Verify that mcp requires explicit opt in and read access.
    test_external_sign_in_and_read_only_tool_over_mcp(setting, oauth, configured_agent, monkeypatch, tmp_path) (None): Verify that external sign in and read only tool over mcp.
    test_login_rejections_and_invalid_grants(setting, status, body, error) (None): Verify that login rejections and invalid grants.
    test_login_endpoint_is_fixed_to_an_approved_origin(setting, address) (None): Verify that login endpoint is fixed to an approved origin.

Var:
    None.

Example:
    None.
"""

import asyncio
import base64
import hashlib
import httpx
import json
import pytest
import time
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit
from uuid import UUID, uuid4

pytest.importorskip("mcp")
pytest.importorskip("jinja2")

from mcp.server.auth.provider import AuthorizationParams, TokenError
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from redis.exceptions import RedisError

from app import Application
from configurations.auth.agent import AgentConfiguration
from configurations.runtime import Settings
from configurations.store import ConfigStore
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.mcp import MCP
from dtos.configuration.auth.agent import AgentConfigurationDTO, AgentCredentialDTO
from dtos.mcp import MCPGrantDTO, MCPSettingDTO
from mcp_server.__main__ import from_environment
from mcp_server.auth import SignInProvider
from mcp_server.backend import Backend, BackendUnavailable, ExternalLoginBackend, SignInRefused
from mcp_server.server import MCPServer
from mcp_server.tools import ToolCatalog
from utilities.hmac import DeviceHMAC
from utilities.security.key import KeyUtility


class FakeRedis:
    """Provide a fake redis fixture for mcp tests.

    Attributes:
        values (dict): Values.
        available (bool): Available.

    Methods:
        set(key, value, *, ex, nx) (bool): Set fake redis.
        get(key) (Any): Get fake redis.
        getdel(key) (Any): Return getdel for FakeRedis.

    Example:
        None.
    """

    def __init__(self):
        """Initialize FakeRedis.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.values = {}
        self.available = True

    async def set(self, key, value, *, ex, nx):
        """Set fake redis.

        Args:
            key (Any): Lookup key for the requested entry.
            value (Any): Value to process.
            ex (Any): Ex.
            nx (Any): Nx.

        Returns:
            bool: Whether the set check succeeds.

        Raises:
            RedisError: When not self.available evaluates to true.
        """
        if not self.available:
            raise RedisError
        assert ex == MCP.CODE_SECONDS and nx
        if key in self.values:
            return False
        self.values[key] = value.encode()
        return True

    async def get(self, key):
        """Get fake redis.

        Args:
            key (Any): Lookup key for the requested entry.

        Returns:
            Any: Get result for FakeRedis.

        Raises:
            RedisError: When not self.available evaluates to true.
        """
        if not self.available:
            raise RedisError
        return self.values.get(key)

    async def getdel(self, key):
        """Return getdel for FakeRedis.

        Args:
            key (Any): Lookup key for the requested entry.

        Returns:
            Any: Getdel result for FakeRedis.

        Raises:
            None.
        """
        return self.values.pop(key, None)


class FakeBackend(Backend):
    """Provide a fake backend fixture for mcp tests.

    Attributes:
        None.

    Methods:
        sign_in(email, password, ip_address) (Any): Sign in.

    Example:
        None.
    """

    async def sign_in(self, email, password, ip_address):
        """Sign in.

        Args:
            email (Any): Email.
            password (str): Secret supplied for credential verification.
            ip_address (Any): Network address of the peer.

        Returns:
            Any: Sign in result for FakeBackend.

        Raises:
            None.
        """
        return make_grant()


def make_grant():
    """Return make grant.

    Args:
        None.

    Returns:
        MCPGrantDTO: Make grant result.

    Raises:
        None.
    """
    return MCPGrantDTO(
        access_token="example-backend-token",
        user_urn="demo",
        user_type="ADMIN",
        expires_at=int(time.time()) + 300,
    )


@pytest.fixture
def setting():
    """Return setting.

    Args:
        None.

    Returns:
        MCPSettingDTO: Setting result.

    Raises:
        None.
    """
    return MCPSettingDTO(
        agent="DOCUMENT_READER",
        agent_key=KeyUtility().generate(),
        mcp_key=KeyUtility().generate(),
        public_url="http://localhost:8100",
        backend_url="http://localhost:8000",
    )


@pytest.fixture
def oauth():
    """Return oauth.

    Args:
        None.

    Returns:
        tuple: Oauth result.

    Raises:
        None.
    """
    redirect = "http://localhost:3333/return"
    client = OAuthClientInformationFull(
        client_id="client", redirect_uris=[redirect], token_endpoint_auth_method="none"
    )
    params = AuthorizationParams(
        state="example",
        scopes=[MCP.SCOPE],
        code_challenge="sample",
        redirect_uri=redirect,
        redirect_uri_provided_explicitly=True,
    )
    return client, params


@pytest.mark.asyncio
async def test_shared_code_is_private_and_can_only_be_spent_once(setting, oauth):
    """Verify that shared code is private and can only be spent once.

    Args:
        setting (Any): Test fixture for setting.
        oauth (Any): Test fixture for oauth.

    Returns:
        None.

    Raises:
        None.
    """
    redis = FakeRedis()
    a = SignInProvider(setting, code_redis=redis)
    b = SignInProvider(setting, code_redis=redis)
    client, params = oauth
    grant = make_grant()
    code = await a.create_code(client.client_id, params, grant)
    assert code not in repr(redis.values)
    assert grant.access_token not in repr(redis.values)
    other = client.model_copy(update={"client_id": "other"})
    assert await b.load_authorization_code(other, code) is None
    first = await a.load_authorization_code(client, code)
    second = await b.load_authorization_code(client, code)
    assert first == second and second is not None
    outcomes = await asyncio.gather(
        b.exchange_authorization_code(client, second),
        a.exchange_authorization_code(client, first),
        return_exceptions=True,
    )
    (token,) = [outcome for outcome in outcomes if isinstance(outcome, OAuthToken)]
    assert (await a.load_access_token(token.access_token)).grant == grant
    assert sum(isinstance(outcome, TokenError) for outcome in outcomes) == 1
    assert await b.load_authorization_code(client, code) is None
    assert not redis.values


@pytest.mark.asyncio
@pytest.mark.parametrize("shared", [True, False])
async def test_code_expiry_is_checked_even_after_lookup(setting, oauth, monkeypatch, shared):
    """Verify that code expiry is checked even after lookup.

    Args:
        setting (Any): Test fixture for setting.
        oauth (Any): Test fixture for oauth.
        monkeypatch (Any): Fixture that restores patched state after the test.
        shared (Any): Test fixture for shared.

    Returns:
        None.

    Raises:
        None.
    """
    provider = SignInProvider(setting, code_redis=FakeRedis() if shared else None)
    client, params = oauth
    code = await provider.create_code(client.client_id, params, make_grant())
    loaded = await provider.load_authorization_code(client, code)
    monkeypatch.setattr(time, "time", lambda: loaded.expires_at)
    assert await provider.load_authorization_code(client, code) is None
    with pytest.raises(TokenError):
        await provider.exchange_authorization_code(client, loaded)


@pytest.mark.asyncio
async def test_mcp_sign_in_and_shared_store_outage(setting, oauth):
    """Verify that mcp sign in and shared store outage.

    Args:
        setting (Any): Test fixture for setting.
        oauth (Any): Test fixture for oauth.

    Returns:
        None.

    Raises:
        None.
    """
    credential = AgentCredentialDTO(
        key_hash=KeyUtility().hash(setting.agent_key),
        access={"read": True, "write": False, "delete": True},
        tags=["DOCUMENT"],
    )
    configuration = AgentConfigurationDTO.model_construct(
        agents={setting.agent: credential}, mcp_key_hash=KeyUtility().hash(setting.mcp_key)
    )
    backend = FakeBackend(setting)
    redis = FakeRedis()
    server = MCPServer(setting, backend, SimpleNamespace(config=configuration), code_redis=redis)
    app = server.build()
    client, params = oauth
    await server.provider.register_client(client)
    url = await server.provider.authorize(client, params)
    form = {"request": parse_qs(urlsplit(url).query)["request"][0], "decision": "allow"}
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=setting.public_url) as http,
    ):
        page = await http.get(url)
        assert page.status_code == 200 and "It can delete records." in page.text
        approved = await http.post(MCP.SIGN_IN_PATH, data=form)
        assert approved.status_code == 302
        code = parse_qs(urlsplit(approved.headers["location"]).query)["code"][0]
        assert await SignInProvider(setting, code_redis=redis).load_authorization_code(client, code)
        redis.available = False
        refused = await http.post(MCP.SIGN_IN_PATH, data=form)
        assert refused.status_code == 503
        exchange = await http.post(
            "/token",
            data={
                "grant_type": "authorization_code",
                "client_id": client.client_id,
                "code": code,
                "code_verifier": "sample",
                "redirect_uri": str(params.redirect_uri),
            },
        )
        assert exchange.status_code == 503
        assert exchange.json() == {"error": "temporarily_unavailable"}
    assert backend.client.is_closed


@pytest.mark.asyncio
async def test_injected_client_keeps_ownership_and_sends_no_session_cookies(setting):
    """Verify that injected client keeps ownership and sends no session cookies.

    Args:
        setting (Any): Test fixture for setting.

    Returns:
        None.

    Raises:
        None.
    """

    def reply(request):
        """Return reply.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Response: Reply result.

        Raises:
            None.
        """
        assert "cookie" not in request.headers
        return httpx.Response(307, headers={"location": "/other"})

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(reply), base_url=setting.backend_url, follow_redirects=True
    ) as client:
        client.cookies.set("session", "sample")
        backend = FakeBackend(setting, client)
        result = await backend.call(make_grant(), "GET", "/sample")
        assert result.status_code == 307
        await backend.aclose()
        assert not client.is_closed


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(307, headers={"location": "/moved"}),
        httpx.Response(200, text="unexpected"),
        httpx.Response(200, content="{", headers={"content-type": "application/json"}),
        httpx.Response(200, json=[1, 2]),
        httpx.Response(200, json={"status": "FAILED", "data": {}}),
        httpx.Response(200, json={"status": "SUCCESS"}),
        httpx.Response(201, json={"status": "SUCCESS", "data": {}}),
        httpx.Response(503, text="unavailable"),
    ],
)
def test_invalid_tool_results_are_errors(response):
    """Verify that invalid tool results are errors.

    Args:
        response (Response): Response sent to the caller.

    Returns:
        None.

    Raises:
        None.
    """
    catalog = ToolCatalog("DEMO", SimpleNamespace(tools=lambda **kwargs: []), None)
    assert catalog._result(response, 200).is_error


def test_tool_results_preserve_enveloped_data_and_empty_success():
    """Verify that tool results preserve enveloped data and empty success.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    catalog = ToolCatalog("DEMO", SimpleNamespace(tools=lambda **kwargs: []), None)
    response = httpx.Response(200, json={"status": "SUCCESS", "data": [1, 2]})
    assert catalog._result(response, 200).content[0].text == "[1,2]"
    empty = catalog._result(httpx.Response(204), 204)
    assert not empty.is_error and empty.content[0].text == "null"


@pytest.fixture
def configured_agent(monkeypatch, tmp_path, setting):
    """Return configured agent.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        tmp_path (Any): Temporary directory isolated to this test.
        setting (Any): Setting.

    Returns:
        Any: Configured agent result.

    Raises:
        None.
    """
    config = {
        "mcp_key_hash": KeyUtility().hash(setting.mcp_key),
        "agents": {
            setting.agent: {
                "key_hash": KeyUtility().hash(setting.agent_key),
                "tags": ["DOCUMENT"],
                "access": {"read": True, "write": False, "delete": False},
            }
        },
    }
    path = tmp_path / "auth" / "agent" / "config.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(config), encoding="utf-8")
    monkeypatch.delenv("MONGO_URL", raising=False)
    monkeypatch.delenv("MCP_LOGIN_PATH", raising=False)
    monkeypatch.delenv("MCP_HOST", raising=False)
    monkeypatch.delenv("MCP_PORT", raising=False)
    for name, value in {
        "LATTICE_CONFIG_DIR": str(tmp_path),
        "MCP_AGENT": setting.agent,
        "MCP_AGENT_KEY": setting.agent_key,
        "MCP_KEY": setting.mcp_key,
        "MCP_PUBLIC_URL": setting.public_url,
        "MCP_BACKEND_URL": setting.backend_url,
        "MCP_LOGIN_URL": "https://identity.test/sign-in",
        "LATTICE_DOCUMENT_READ": "true",
    }.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr("configurations.auth.agent.config_store", ConfigStore())
    monkeypatch.setattr(AgentConfiguration, "_instances", {})
    return AgentConfiguration.get_instance()


@pytest.mark.asyncio
async def test_mcp_requires_explicit_opt_in_and_read_access(setting, configured_agent, monkeypatch):
    """Verify that mcp requires explicit opt in and read access.

    Args:
        setting (Any): Test fixture for setting.
        configured_agent (Any): Test fixture for configured agent.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.delenv("LATTICE_DOCUMENT_READ")
    server = from_environment()
    try:
        assert not server.catalog.list("ADMIN")
    finally:
        await server.backend.aclose()
    credential = configured_agent.config.agents[setting.agent]
    no_read = credential.model_copy(update={"access": credential.access.model_copy(update={"read": False})})
    config = configured_agent.config.model_copy(update={"agents": {setting.agent: no_read}})
    backend = FakeBackend(setting)
    try:
        restricted = MCPServer(setting, backend, SimpleNamespace(config=config), document_read=True)
        assert not restricted.catalog.list("ADMIN")
        assert (
            await restricted.catalog.call(make_grant(), "document_metadata", {"urn": str(uuid4())})
        ).is_error
    finally:
        await backend.aclose()


@pytest.mark.asyncio
async def test_external_sign_in_and_read_only_tool_over_mcp(
    setting, oauth, configured_agent, monkeypatch, tmp_path
):
    """Verify that external sign in and read only tool over mcp.

    Args:
        setting (Any): Test fixture for setting.
        oauth (Any): Test fixture for oauth.
        configured_agent (Any): Test fixture for configured agent.
        monkeypatch (Any): Fixture that restores patched state after the test.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    urn = str(uuid4())
    metadata = {
        "urn": urn,
        "file_name": "file.txt",
        "content_type": "text/plain",
        "size_bytes": 3,
        "created_at": "2026-01-01T00:00:00Z",
    }
    calls = []
    proof = DeviceHMAC.from_env().issue()
    monkeypatch.setenv("LATTICE_DEVICE_FINGERPRINT", proof)
    api = Application(Settings(document_read=True, local_directory=tmp_path / "documents"))
    await api.state.records.record(
        urn=UUID(urn), owner="demo", **{k: v for k, v in metadata.items() if k != "urn"}
    )
    api_transport = httpx.ASGITransport(app=api)
    access_token = api.state.jwt.create_access_token("demo", user_type_code="ADMIN", agent=setting.agent)

    async def reply(request):
        """Return reply.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Any | Response: Reply result.

        Raises:
            None.
        """
        calls.append(request.url)
        if request.url.host == "identity.test":
            assert "x-device-fingerprint" not in request.headers
            assert request.method == "POST"
            assert json.loads(request.content) == {
                "email": "user@example.org",
                "password": "test",
                "agent": setting.agent,
            }
            assert not {"x-agent-key", "x-mcp-key", "cookie", "authorization"}.intersection(request.headers)
            return httpx.Response(
                200,
                json={
                    "status": "SUCCESS",
                    "data": {**make_grant().model_dump(), "access_token": access_token},
                },
            )
        assert request.method == "GET"
        assert request.headers["x-device-fingerprint"] == proof
        assert str(request.url) == setting.backend_url + DOCUMENT_METADATA.url.format(urn=urn)
        assert request.headers["x-agent-key"] == setting.agent_key
        assert request.headers["x-mcp-key"] == setting.mcp_key
        assert request.headers["authorization"] == f"Bearer {access_token}"
        return await api_transport.handle_async_request(request)

    client, params = oauth
    verifier = "a" * 50
    params.code_challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    )

    def local_client(**kwargs):
        """Return local client.

        Args:
            kwargs (dict): Additional keyword arguments.

        Returns:
            AsyncClient: Local client result.

        Raises:
            None.
        """
        return httpx.AsyncClient(**kwargs, transport=httpx.MockTransport(reply))

    monkeypatch.setattr("mcp_server.backend.AsyncClient", local_client)
    server = from_environment()
    assert not server.catalog.list("USER")
    await server.provider.register_client(client)
    url = await server.provider.authorize(client, params)
    form = {
        "request": parse_qs(urlsplit(url).query)["request"][0],
        "decision": "allow",
        "email": "user@example.org",
        "password": "test",
    }
    app = server.build()
    async with (
        api.router.lifespan_context(api),
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=setting.public_url) as http,
    ):
        approved = await http.post(MCP.SIGN_IN_PATH, data=form)
        assert approved.status_code == 302, approved.text
        code = parse_qs(urlsplit(approved.headers["location"]).query)["code"][0]
        token = await http.post(
            "/token",
            data={
                "grant_type": "authorization_code",
                "client_id": client.client_id,
                "code": code,
                "code_verifier": verifier,
                "redirect_uri": str(params.redirect_uri),
            },
        )
        assert token.status_code == 200, token.text
        http.headers.update(
            {
                "authorization": "Bearer " + token.json()["access_token"],
                "accept": "application/json, text/event-stream",
            }
        )

        async def request(method, arguments):
            """Request test mcp.

            Args:
                method (str): HTTP verb for the operation.
                arguments (Any): Arguments.

            Returns:
                Any: Request result.

            Raises:
                None.
            """
            response = await http.post(
                MCP.PATH, json={"id": 1, "jsonrpc": "2.0", "method": method, "params": arguments}
            )
            assert response.status_code == 200, response.text
            return response.json()["result"]

        tools = (await request("tools/list", {}))["tools"]
        assert [tool["name"] for tool in tools] == ["document_metadata"]
        assert tools[0]["annotations"]["readOnlyHint"]
        result = await request("tools/call", {"name": "document_metadata", "arguments": {"urn": urn}})
        assert json.loads(result["content"][0]["text"]) == metadata
        assert (await request("tools/call", {"name": "document_upload", "arguments": {"urn": urn}}))[
            "isError"
        ]
        assert (await server.catalog.call(make_grant(), "document_metadata", {"urn": "invalid"})).is_error
        assert len(calls) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,body,error",
    [
        (401, {}, SignInRefused),
        (302, {}, BackendUnavailable),
        (200, {"status": "SUCCESS", "data": {"access_token": "x"}}, BackendUnavailable),
        (
            200,
            {"status": "SUCCESS", "data": {**make_grant().model_dump(), "expires_at": 1}},
            BackendUnavailable,
        ),
    ],
)
async def test_login_rejections_and_invalid_grants(setting, status, body, error):
    """Verify that login rejections and invalid grants.

    Args:
        setting (Any): Test fixture for setting.
        status (Any): Outcome or current state of the operation.
        body (Any): Payload supplied by the caller.
        error (Any): Failure to report or translate.

    Returns:
        None.

    Raises:
        None.
    """
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda req: httpx.Response(status, json=body, headers={"location": "/elsewhere"})
        )
    ) as client:
        backend = ExternalLoginBackend(setting, "/login", client)
        with pytest.raises(error):
            await backend.sign_in("test@example.org", "test", None)


@pytest.mark.parametrize(
    "address", ["http://external.test/login", "//elsewhere.test", "https://name@external.test/login"]
)
def test_login_endpoint_is_fixed_to_an_approved_origin(setting, address):
    """Verify that login endpoint is fixed to an approved origin.

    Args:
        setting (Any): Test fixture for setting.
        address (Any): Test fixture for address.

    Returns:
        None.

    Raises:
        None.
    """
    with pytest.raises(ValueError):
        ExternalLoginBackend(setting, address)
