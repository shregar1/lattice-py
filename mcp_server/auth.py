import secrets
import time
from typing import Any
from urllib.parse import urlencode, urlsplit

from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationParams,
    AuthorizeError,
    OAuthAuthorizationServerProvider,
    RefreshToken,
    RegistrationError,
    TokenError,
)
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from redis.asyncio import Redis

from constants.mcp import MCP
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from mcp_server.codes import AuthorizationCodes, GrantCode
from mcp_server.seal import Seal


class GrantToken(AccessToken):
    grant: MCPGrantDTO


# Lets an AI app connect without ever seeing the person's password. The app and its token are
# kept encrypted in the values handed to the app, so a restart signs nobody out.
class SignInProvider(OAuthAuthorizationServerProvider[GrantCode, RefreshToken, GrantToken]):
    CLIENT = "client"
    REQUEST = "request"
    TOKEN = "token"

    def __init__(self, setting: MCPSettingDTO, *, code_redis: Redis | None = None) -> None:
        self.setting = setting
        self.seal = Seal(
            key=setting.mcp_key,
            agent=setting.agent,
        )
        self._codes = AuthorizationCodes(self.seal, code_redis)

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        for address in client_info.redirect_uris or []:
            if not self._is_safe(str(address)):
                raise RegistrationError(
                    error="invalid_redirect_uri",
                    error_description="Use https, an address on this machine or an app's own scheme",
                )
        client_info.scope = MCP.SCOPE
        client_info.client_id = self.seal.close(
            self.CLIENT,
            client_info.model_dump(
                mode="json",
                include={
                    "client_name",
                    "redirect_uris",
                    "grant_types",
                    "response_types",
                    "scope",
                    "token_endpoint_auth_method",
                },
            ),
        )
        if len(client_info.client_id) > 4096:
            raise RegistrationError(error="invalid_client_metadata", error_description="Too much metadata")
        if client_info.client_secret is not None:
            client_info.client_secret = self.seal.secret(self.CLIENT, client_info.client_id)

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        metadata = self.seal.open(self.CLIENT, client_id)
        if metadata is None:
            return None
        has_secret = metadata.get("token_endpoint_auth_method") != "none"
        return OAuthClientInformationFull.model_validate(
            {
                **metadata,
                "client_id": client_id,
                "client_secret": self.seal.secret(self.CLIENT, client_id) if has_secret else None,
            }
        )

    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        if params.resource is not None and params.resource.rstrip("/") != self.setting.resource:
            raise AuthorizeError(error="invalid_target", error_description="Unknown resource")
        request = self.seal.close(
            self.REQUEST,
            {
                "client_id": client.client_id,
                "client_name": client.client_name,
                "params": params.model_dump(mode="json"),
                "expires_at": int(time.time()) + MCP.SIGN_IN_SECONDS,
            },
        )
        return f"{self.setting.public_url}{MCP.SIGN_IN_PATH}?{urlencode({'request': request})}"

    def open_request(self, request: str) -> tuple[dict[str, Any], AuthorizationParams] | None:
        value = self.seal.open(self.REQUEST, request)
        return None if value is None else (value, AuthorizationParams.model_validate(value["params"]))

    async def create_code(self, client_id: str, params: AuthorizationParams, grant: MCPGrantDTO) -> str:
        now = time.time()
        item = GrantCode(
            code=secrets.token_urlsafe(32),
            scopes=[MCP.SCOPE],
            expires_at=min(now + MCP.CODE_SECONDS, grant.expires_at),
            client_id=client_id,
            code_challenge=params.code_challenge,
            redirect_uri=params.redirect_uri,
            redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
            resource=self.setting.resource,
            subject=grant.user_urn,
            grant=grant,
        )
        await self._codes.put(item)
        return item.code

    async def load_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: str
    ) -> GrantCode | None:
        code = await self._codes.lookup(authorization_code)
        if code is None or code.client_id != client.client_id or code.resource != self.setting.resource:
            return None
        return code

    async def exchange_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: GrantCode
    ) -> OAuthToken:
        if (
            authorization_code.client_id != client.client_id
            or authorization_code.resource != self.setting.resource
        ):
            raise TokenError(error="invalid_grant")
        stored = await self._codes.lookup(authorization_code.code, consume=True)
        if stored is None or stored != authorization_code:
            raise TokenError(error="invalid_grant", error_description="The code expired or was already used")
        grant = stored.grant
        return OAuthToken(
            access_token=self.seal.close(
                self.TOKEN,
                {
                    "grant": grant.model_dump(),
                    "client_id": client.client_id,
                    "expires_at": grant.expires_at,
                },
            ),
            expires_in=max(1, grant.expires_at - int(time.time())),
            scope=MCP.SCOPE,
        )

    async def load_access_token(self, token: str) -> GrantToken | None:
        value = self.seal.open(self.TOKEN, token)
        if value is None:
            return None
        grant = MCPGrantDTO.model_validate(value["grant"])
        return GrantToken(
            token=token,
            client_id=value["client_id"],
            scopes=[MCP.SCOPE],
            expires_at=grant.expires_at,
            resource=self.setting.resource,
            subject=grant.user_urn,
            grant=grant,
        )

    # The backend has no way to renew a sign-in, so there are no refresh tokens.
    async def load_refresh_token(
        self, client: OAuthClientInformationFull, refresh_token: str
    ) -> RefreshToken | None:
        return None

    async def exchange_refresh_token(
        self, client: OAuthClientInformationFull, refresh_token: RefreshToken, scopes: list[str]
    ) -> OAuthToken:
        raise TokenError(error="invalid_grant")

    async def revoke_token(self, token: Any) -> None:
        return None

    @staticmethod
    def _is_safe(address: str) -> bool:
        parts = urlsplit(address)
        if parts.fragment or parts.scheme in MCP.UNSAFE_SCHEMES:
            return False
        return parts.scheme != "http" or parts.hostname in MCP.LOOPBACK_HOSTS
