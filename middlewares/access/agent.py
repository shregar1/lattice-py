"""Apply agent access policy to the request lifecycle.

Import AgentAccessMiddleware from middlewares.access.agent. Install the middleware through the application middleware factory.

Class:
    AgentAccessMiddleware: Apply agent access policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.access.agent import AgentAccessMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(AgentAccessMiddleware.dispatch).parameters
    True
"""

from collections.abc import Sequence
from typing import Any

from starlette.requests import HTTPConnection
from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from configurations.auth.agent import AgentConfiguration
from constants.api.agent_action import AgentAction
from constants.context import Context
from constants.exception import ExceptionKey, ExceptionMessage
from constants.http import HTTPHeader, HTTPMethod, HTTPStatus
from constants.layer.utility import Utility
from constants.middleware.agent import AgentAccess
from dependencies.utility import UtilityDependency
from dtos.middleware.api import APIDTO
from middlewares.access.abstraction import IAccessMiddleware
from utilities.request.client import route_path
from utilities.request.context import set_request_context
from utilities.request.response import error_response
from utilities.websocket import refuse_websocket


# The MCP server sends the agent's name, the agent's key and its own key on every call, the
# login included. The token it gets there is marked as the agent's and is refused without them.
class AgentAccessMiddleware(IAccessMiddleware):
    """Apply agent access policy to the request lifecycle.

    Attributes:
        apis (tuple): Apis.
        agents (dict): Agents.
        mcp_key_hash (Any): Mcp key hash.
        key_utility (Any): Key utility.
        agent_tool_utility (Any): Agent tool utility.

    Methods:
        dispatch(request, call_next) (Any): Dispatch agent access middleware.

    Example:
        >>> from middlewares.access.agent import AgentAccessMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(AgentAccessMiddleware.dispatch).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        apis: Sequence[APIDTO] | None = None,
        agent_configuration: AgentConfiguration | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize AgentAccessMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            apis (Sequence[APIDTO] | None): Apis.
            agent_configuration (AgentConfiguration | None): Agent configuration.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.apis = tuple(AgentAccess.APIS if apis is None else apis)
        if not any(api.agent_access.action for api in self.apis):
            self.agents = {}
            self.mcp_key_hash = None
            return
        configuration = agent_configuration or AgentConfiguration.get_instance()
        self.mcp_key_hash = configuration.config.mcp_key_hash
        self.agents = configuration.config.agents
        self.key_utility = UtilityDependency(Utility.KEY).resolve()
        self.agent_tool_utility = UtilityDependency(Utility.AGENT_TOOL).resolve(
            agent_configuration=configuration
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply agent access to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "websocket":
            await super().__call__(scope, receive, send)
            return
        refusal = self._refusal(HTTPConnection(scope), HTTPMethod.WEBSOCKET)
        if refusal is not None:
            await refuse_websocket(refusal, scope, receive, send)
            return
        await self.app(scope, receive, send)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch agent access middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for AgentAccessMiddleware.

        Raises:
            None.
        """
        refusal = self._refusal(request, request.method)
        return refusal if refusal is not None else await call_next(request)

    def _refusal(self, connection: HTTPConnection, method: str) -> Response | None:
        """Return refusal for AgentAccessMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.
            method (str): HTTP verb for the operation.

        Returns:
            Response | None: Refusal result for AgentAccessMiddleware.

        Raises:
            None.
        """
        headers = {name: connection.headers.get(name) for name in AgentAccess.HEADERS}
        claims = getattr(connection.state, Context.CLAIMS, None)
        token_agent = (claims or {}).get(Context.AGENT)
        if token_agent is None and all(value is None for value in headers.values()):
            return None
        agent = headers[HTTPHeader.X_AGENT] or ""
        if (
            self._has_keys(
                agent=agent,
                agent_key=headers[HTTPHeader.X_AGENT_KEY] or "",
                mcp_key=headers[HTTPHeader.X_MCP_KEY] or "",
            )
            # A signed-in user's own token does not become an agent's by adding the keys.
            and (claims is None or token_agent == agent)
            and self._allows(agent, method, route_path(connection.scope))
        ):
            set_request_context(**{Context.AGENT: agent})
            return None
        return error_response(HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, ExceptionMessage.FORBIDDEN)

    def _has_keys(self, agent: str, agent_key: str, mcp_key: str) -> bool:
        """Return has keys for AgentAccessMiddleware.

        Args:
            agent (str): Agent.
            agent_key (str): Agent key.
            mcp_key (str): Mcp key.

        Returns:
            bool: Whether the has keys check succeeds.

        Raises:
            None.
        """
        credential = self.agents.get(agent)
        return (
            credential is not None
            and self.mcp_key_hash is not None
            and self.key_utility.matches(key=mcp_key, key_hash=self.mcp_key_hash)
            and self.key_utility.matches(key=agent_key, key_hash=credential.key_hash)
        )

    def _allows(self, agent: str, method: str, path: str) -> bool:
        # A path can match more than one API, so every match has to allow the agent.
        """Return allows for AgentAccessMiddleware.

        Args:
            agent (str): Agent.
            method (str): HTTP verb for the operation.
            path (str): Location of the target resource.

        Returns:
            bool: Whether the allows check succeeds.

        Raises:
            None.
        """
        apis = [api for api in self.apis if api.matches(method, path)]
        return bool(apis) and all(self._allows_api(agent, api) for api in apis)

    def _allows_api(self, agent: str, api: APIDTO) -> bool:
        """Return allows api for AgentAccessMiddleware.

        Args:
            agent (str): Agent.
            api (APIDTO): Api.

        Returns:
            bool: Whether the allows api check succeeds.

        Raises:
            None.
        """
        if api.agent_access.action == AgentAction.LOGIN:
            return agent not in api.agent_access.blocked
        return self.agent_tool_utility.can_use(
            api=api,
            agent=agent,
        )
