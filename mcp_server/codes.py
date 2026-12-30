import time

from mcp.server.auth.provider import AuthorizationCode, AuthorizeError
from redis.asyncio import Redis

from constants.mcp import MCP
from dtos.mcp.grant import MCPGrantDTO
from mcp_server.abstraction import IMCPServer
from mcp_server.seal import Seal


class GrantCode(AuthorizationCode):
    grant: MCPGrantDTO


class AuthorizationCodes(IMCPServer):
    """Only single-worker deployments can keep pending sign-ins in memory."""

    def __init__(self, seal: Seal, redis: Redis | None) -> None:
        self.seal = seal
        self.redis = redis
        self._memory: dict[str, GrantCode] = {}

    def _key(self, code: str) -> str:
        # Keep both the raw code and the backend grant out of Redis logs.
        return "lattice:mcp:code:" + self.seal.secret("code-key", code)

    async def put(self, item: GrantCode) -> None:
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
