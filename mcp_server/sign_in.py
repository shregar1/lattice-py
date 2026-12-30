"""Define sign in page for sign in.

Import SignInPage from mcp_server.sign_in.

Class:
    SignInPage: Define sign in page for sign in.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.sign_in import SignInPage
    >>> from inspect import signature
    >>> 'request' in signature(SignInPage.handle).parameters
    True
"""

from typing import Any
from urllib.parse import parse_qs, urlsplit

from jinja2 import Environment, PackageLoader, select_autoescape
from mcp.server.auth.provider import AuthorizeError, construct_redirect_uri
from redis.exceptions import RedisError
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Route

from constants.http import HTTPHeader, HTTPMethod, HTTPStatus
from constants.mcp import MCP
from dtos.middleware.access import AccessDTO
from mcp_server.auth import SignInProvider
from mcp_server.backend import Backend, BackendUnavailable, SignInRefused


# The page where a person signs in and lets an AI app act for them.
class SignInPage:
    """Define sign in page for sign in.

    Attributes:
        template (Any): Template.
        provider (SignInProvider): Provider.
        backend (Backend): Backend.
        access (AccessDTO): Access.
        areas (list[str]): Areas.
        route (Route): Route.

    Methods:
        handle(request) (Response): Handle the sign in page request and return its response.

    Example:
        >>> from mcp_server.sign_in import SignInPage
        >>> from inspect import signature
        >>> 'request' in signature(SignInPage.handle).parameters
        True
    """

    template = Environment(
        loader=PackageLoader("mcp_server"),
        autoescape=select_autoescape(["html"]),
    ).get_template("sign_in.html")

    def __init__(
        self,
        provider: SignInProvider,
        backend: Backend,
        access: AccessDTO,
        areas: list[str],
    ) -> None:
        """Initialize SignInPage.

        Args:
            provider (SignInProvider): Provider.
            backend (Backend): Backend.
            access (AccessDTO): Access.
            areas (list[str]): Areas.

        Returns:
            None.

        Raises:
            None.
        """
        self.provider = provider
        self.backend = backend
        self.access = access
        self.areas = areas

    @property
    def route(self) -> Route:
        """Return route for SignInPage.

        Args:
            None.

        Returns:
            Route: Route result for SignInPage.

        Raises:
            None.
        """
        return Route(MCP.SIGN_IN_PATH, self.handle, methods=[HTTPMethod.GET, HTTPMethod.POST])

    async def handle(self, request: Request) -> Response:
        """Handle the sign in page request and return its response.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Response: Response for the sign in page endpoint.

        Raises:
            None.
        """
        is_post = request.method == HTTPMethod.POST
        form = await self._form(request) if is_post else dict(request.query_params)
        sealed = form.get("request", "")
        opened = self.provider.open_request(sealed)
        if opened is None:
            return self._page(
                status=HTTPStatus.BAD_REQUEST,
                error=f"This link has expired. Go back to your AI app and connect {MCP.TITLE} again.",
            )
        value, params = opened
        shown = {
            "request": sealed,
            "client_name": value.get("client_name") or "An app",
            "destination": self._destination(str(params.redirect_uri)),
            "email": form.get("email", ""),
        }
        if not is_post:
            return self._page(**shown)
        if form.get("decision") != "allow":
            return self._leave(params, error="access_denied")
        try:
            grant = await self.backend.sign_in(
                email=form.get("email", "").strip(),
                password=form.get("password", ""),
                ip_address=request.client.host if request.client else None,
            )
            code = await self.provider.create_code(
                client_id=value["client_id"],
                params=params,
                grant=grant,
            )
        except SignInRefused as exc:
            return self._page(status=HTTPStatus.UNAUTHORIZED, error=str(exc), **shown)
        except (BackendUnavailable, AuthorizeError, RedisError):
            return self._page(
                status=HTTPStatus.SERVICE_UNAVAILABLE,
                error=f"{MCP.TITLE} cannot be reached right now. Try again in a minute.",
                **shown,
            )
        return self._leave(params, code=code)

    @staticmethod
    async def _form(request: Request) -> dict[str, str]:
        """Return form for SignInPage.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            dict[str, str]: Form result for SignInPage.

        Raises:
            None.
        """
        body = bytearray()
        async for chunk in request.stream():
            body += chunk
            if len(body) > MCP.MAX_FORM_BYTES:
                return {}
        try:
            fields = parse_qs(body.decode(), keep_blank_values=True)
        except ValueError:
            return {}
        return {name: values[0] for name, values in fields.items()}

    @staticmethod
    def _leave(params: Any, **values: str) -> Response:
        """Return leave for SignInPage.

        Args:
            params (Any): Params.
            values (str): Values.

        Returns:
            Response: Leave result for SignInPage.

        Raises:
            None.
        """
        return RedirectResponse(
            construct_redirect_uri(str(params.redirect_uri), state=params.state, **values),
            status_code=HTTPStatus.FOUND,
            headers={"cache-control": "no-store", "referrer-policy": "no-referrer"},
        )

    @staticmethod
    def _destination(address: str) -> str:
        """Return destination for SignInPage.

        Args:
            address (str): Address.

        Returns:
            str: Destination result for SignInPage.

        Raises:
            None.
        """
        parts = urlsplit(address)
        return parts.netloc if parts.scheme in {"http", "https"} else f"{parts.scheme}://"

    def _page(self, status: int = HTTPStatus.OK, error: str = "", **values: Any) -> Response:
        """Return page for SignInPage.

        Args:
            status (int): Outcome or current state of the operation.
            error (str): Failure to report or translate.
            values (Any): Values.

        Returns:
            Response: Page result for SignInPage.

        Raises:
            None.
        """
        return HTMLResponse(
            self.template.render(
                title=MCP.TITLE,
                error=error,
                access=self.access,
                areas=self.areas,
                **{"request": "", **values},
            ),
            status_code=status,
            headers={
                "cache-control": "no-store",
                "referrer-policy": "no-referrer",
                "x-frame-options": "DENY",
                HTTPHeader.X_CONTENT_TYPE_OPTIONS: "nosniff",
                # There is no form-action: browsers apply it to the redirect back to the app too.
                "content-security-policy": (
                    "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'"
                ),
            },
        )
