"""Define auth mcp server types.

Import GrantToken, SignInProvider from mcp_server.auth.

Class:
    GrantToken: Define grant token behavior for AccessToken.
    SignInProvider: Define sign in provider behavior for OAuthAuthorizationServerProvider[GrantCode, RefreshToken, GrantToken].

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.auth import GrantToken
    >>> GrantToken.__name__
    'GrantToken'
"""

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
from dependencies.dto import dto_type
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from mcp_server.codes import AuthorizationCodes, GrantCode
from mcp_server.seal import Seal


class GrantToken(AccessToken):
    """Define grant token behavior for AccessToken.

    Attributes:
        grant (MCPGrantDTO): Grant.

    Methods:
        None.

    Example:
        >>> from mcp_server.auth import GrantToken
        >>> GrantToken.__name__
        'GrantToken'
    """

    grant: MCPGrantDTO


# Lets an AI app connect without ever seeing the person's password. The app and its token are
# kept encrypted in the values handed to the app, so a restart signs nobody out.
class SignInProvider(OAuthAuthorizationServerProvider[GrantCode, RefreshToken, GrantToken]):
    """Define sign in provider behavior for OAuthAuthorizationServerProvider[GrantCode, RefreshToken, GrantToken].

    Attributes:
        CLIENT (str): Named value for client.
        REQUEST (str): Named value for request.
        TOKEN (str): Named value for token.
        setting (MCPSettingDTO): Setting.
        seal (Seal): Seal.

    Methods:
        register_client(client_info) (None): Register client.
        get_client(client_id) (OAuthClientInformationFull | None): Get client.
        authorize(client, params) (str): Authorize sign in provider.
        open_request(request) (tuple[dict[str, Any], AuthorizationParams] | None): Open request.
        create_code(client_id, params, grant) (str): Create code.
        load_authorization_code(client, authorization_code) (GrantCode | None): Load authorization code.
        exchange_authorization_code(client, authorization_code) (OAuthToken): Return exchange authorization code for SignInProvider.
        load_access_token(token) (GrantToken | None): Load access token.
        load_refresh_token(client, refresh_token) (RefreshToken | None): Load refresh token.
        exchange_refresh_token(client, refresh_token, scopes) (OAuthToken): Return exchange refresh token for SignInProvider.
        revoke_token(token) (None): Revoke token.

    Example:
        >>> from mcp_server.auth import SignInProvider
        >>> hasattr(SignInProvider, "CLIENT")
        True
    """

    CLIENT = "client"
    REQUEST = "request"
    TOKEN = "token"

    def __init__(self, setting: MCPSettingDTO, *, code_redis: Redis | None = None) -> None:
        """Initialize SignInProvider with setting, code_redis.

        Args:
            setting (MCPSettingDTO): Setting.
            code_redis (Redis | None): Code redis.

        Returns:
            None.

        Raises:
            None.
        """
        self.setting = setting
        self.seal = Seal(
            key=setting.mcp_key,
            agent=setting.agent,
        )
        self._codes = AuthorizationCodes(self.seal, code_redis)

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        """Register client.

        Args:
            client_info (OAuthClientInformationFull): Client info.

        Returns:
            None.

        Raises:
            RegistrationError: When not self._is_safe(str(address)) evaluates to true. When len(client_info.client_id) > 4096 evaluates to true.
        """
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
        """Get client.

        Args:
            client_id (str): Identifier assigned to the client.

        Returns:
            OAuthClientInformationFull | None: Client returned to the caller.

        Raises:
            None.
        """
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
        """Authorize sign in provider.

        Args:
            client (OAuthClientInformationFull): Client used to communicate with the underlying service.
            params (AuthorizationParams): Params.

        Returns:
            str: Authorize result for SignInProvider.

        Raises:
            AuthorizeError: The operation reports authorize error.
        """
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
        """Open request.

        Args:
            request (str): Incoming request and its scoped state.

        Returns:
            tuple[dict[str, Any], AuthorizationParams] | None: Open request result for SignInProvider.

        Raises:
            None.
        """
        value = self.seal.open(self.REQUEST, request)
        return None if value is None else (value, AuthorizationParams.model_validate(value["params"]))

    async def create_code(self, client_id: str, params: AuthorizationParams, grant: MCPGrantDTO) -> str:
        """Create code.

        Args:
            client_id (str): Identifier assigned to the client.
            params (AuthorizationParams): Params.
            grant (MCPGrantDTO): Grant.

        Returns:
            str: Code returned to the caller.

        Raises:
            None.
        """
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
        """Load authorization code.

        Args:
            client (OAuthClientInformationFull): Client used to communicate with the underlying service.
            authorization_code (str): Authorization code.

        Returns:
            GrantCode | None: Authorization code returned to the caller.

        Raises:
            None.
        """
        code = await self._codes.lookup(authorization_code)
        if code is None or code.client_id != client.client_id or code.resource != self.setting.resource:
            return None
        return code

    async def exchange_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: GrantCode
    ) -> OAuthToken:
        """Return exchange authorization code for SignInProvider.

        Args:
            client (OAuthClientInformationFull): Client used to communicate with the underlying service.
            authorization_code (GrantCode): Authorization code.

        Returns:
            OAuthToken: Exchange authorization code result for SignInProvider.

        Raises:
            TokenError: The operation reports token error. When stored is None or stored != authorization_code evaluates to true.
        """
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
        """Load access token.

        Args:
            token (str): Token associated with the operation.

        Returns:
            GrantToken | None: Access token returned to the caller.

        Raises:
            None.
        """
        value = self.seal.open(self.TOKEN, token)
        if value is None:
            return None
        grant = dto_type(MCPGrantDTO).model_validate(value["grant"])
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
        """Load refresh token.

        Args:
            client (OAuthClientInformationFull): Client used to communicate with the underlying service.
            refresh_token (str): Refresh token.

        Returns:
            RefreshToken | None: Refresh token returned to the caller.

        Raises:
            None.
        """
        return None

    async def exchange_refresh_token(
        self, client: OAuthClientInformationFull, refresh_token: RefreshToken, scopes: list[str]
    ) -> OAuthToken:
        """Return exchange refresh token for SignInProvider.

        Args:
            client (OAuthClientInformationFull): Client used to communicate with the underlying service.
            refresh_token (RefreshToken): Refresh token.
            scopes (list[str]): Scopes.

        Returns:
            OAuthToken: Exchange refresh token result for SignInProvider.

        Raises:
            TokenError: The operation reports token error.
        """
        raise TokenError(error="invalid_grant")

    async def revoke_token(self, token: Any) -> None:
        """Revoke token.

        Args:
            token (Any): Token associated with the operation.

        Returns:
            None.

        Raises:
            None.
        """
        return

    @staticmethod
    def _is_safe(address: str) -> bool:
        """Return is safe for SignInProvider.

        Args:
            address (str): Address.

        Returns:
            bool: Whether the is safe check succeeds.

        Raises:
            None.
        """
        parts = urlsplit(address)
        if parts.fragment or parts.scheme in MCP.UNSAFE_SCHEMES:
            return False
        return parts.scheme != "http" or parts.hostname in MCP.LOOPBACK_HOSTS
