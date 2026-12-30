"""Define codes mcp server types.

Import GrantCode, AuthorizationCodes from mcp_server.codes.

Class:
    GrantCode: Define grant code behavior for AuthorizationCode.
    AuthorizationCodes: Only single-worker deployments can keep pending sign-ins in memory.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.codes import GrantCode
    >>> GrantCode.__name__
    'GrantCode'
"""

import time

from mcp.server.auth.provider import AuthorizationCode, AuthorizeError
from redis.asyncio import Redis

from constants.mcp import MCP
from dtos.mcp.grant import MCPGrantDTO
from mcp_server.abstraction import IMCPServer
from mcp_server.seal import Seal


class GrantCode(AuthorizationCode):
    """Define grant code behavior for AuthorizationCode.

    Attributes:
        grant (MCPGrantDTO): Grant.

    Methods:
        None.

    Example:
        >>> from mcp_server.codes import GrantCode
        >>> GrantCode.__name__
        'GrantCode'
    """

    grant: MCPGrantDTO


class AuthorizationCodes(IMCPServer):
    """Only single-worker deployments can keep pending sign-ins in memory.

    Attributes:
        seal (Seal): Seal.
        redis (Redis | None): Redis.

    Methods:
        put(item) (None): Process put for AuthorizationCodes.
        lookup(code, *, consume=False) (GrantCode | None): Lookup authorization codes.

    Example:
        >>> from mcp_server.codes import AuthorizationCodes
        >>> from inspect import signature
        >>> 'item' in signature(AuthorizationCodes.put).parameters
        True
    """

    def __init__(self, seal: Seal, redis: Redis | None) -> None:
        """Initialize AuthorizationCodes with seal, redis.

        Args:
            seal (Seal): Seal.
            redis (Redis | None): Redis.

        Returns:
            None.

        Raises:
            None.
        """
        self.seal = seal
        self.redis = redis
        self._memory: dict[str, GrantCode] = {}

    def _key(self, code: str) -> str:
        # Keep both the raw code and the backend grant out of Redis logs.
        """Return key for AuthorizationCodes.

        Args:
            code (str): Machine-readable code.

        Returns:
            str: Key result for AuthorizationCodes.

        Raises:
            None.
        """
        return "lattice:mcp:code:" + self.seal.secret("code-key", code)

    async def put(self, item: GrantCode) -> None:
        """Process put for AuthorizationCodes.

        Args:
            item (GrantCode): Item.

        Returns:
            None.

        Raises:
            AuthorizeError: The operation reports authorize error. When len(self._memory) >= MCP.MAX_CODES or item.code in self._memory evaluates to true.
        """
        if self.redis is not None:
            value = self.seal.close("code", item.model_dump(mode="json"))
            if not await self.redis.set(self._key(item.code), value, ex=MCP.CODE_SECONDS, nx=True):
                raise AuthorizeError(error="temporarily_unavailable")
            return

        now = time.time()
        self._memory = {key: code for key, code in self._memory.items() if code.expires_at > now}
        if len(self._memory) >= MCP.MAX_CODES or item.code in self._memory:
            raise AuthorizeError(error="temporarily_unavailable")
        self._memory[item.code] = item

    async def lookup(self, code: str, *, consume: bool = False) -> GrantCode | None:
        # The SDK checks the redirect URI and challenge between lookup and
        # exchange. Only the exchange consumes the code, atomically.
        """Lookup authorization codes.

        Args:
            code (str): Machine-readable code.
            consume (bool): Consume.

        Returns:
            GrantCode | None: Lookup result for AuthorizationCodes.

        Raises:
            None.
        """
        if self.redis is not None:
            read = self.redis.getdel if consume else self.redis.get
            value = await read(self._key(code))
            if value is None:
                return None
            payload = self.seal.open("code", value.decode() if isinstance(value, bytes) else value)
            if payload is None:
                return None
            item = GrantCode.model_validate(payload)
        else:
            item = self._memory.pop(code, None) if consume else self._memory.get(code)
        if item is None or item.code != code or item.expires_at <= time.time():
            return None
        return item
