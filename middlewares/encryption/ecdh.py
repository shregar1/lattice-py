"""Apply ECDH decryption policy to the request lifecycle.

Import ECDHDecryptionMiddleware from middlewares.encryption.ecdh. Install the middleware through the application middleware factory.

Class:
    ECDHDecryptionMiddleware: Apply ECDH decryption policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.encryption.ecdh import ECDHDecryptionMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(ECDHDecryptionMiddleware.dispatch).parameters
    True
"""

import json
from typing import Any

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from constants.layer.utility import Utility
from constants.middleware import MiddlewareHeader
from dependencies.utility import UtilityDependency
from middlewares.encryption.abstraction import IEncryptionMiddleware
from utilities.crypto.ecdh import ECDHUtility
from utilities.request.response import error_response


class ECDHDecryptionMiddleware(IEncryptionMiddleware):
    """Apply ECDH decryption policy to the request lifecycle.

    Attributes:
        ecdh_utility (bool): Ecdh utility.
        entity (str): Name used to identify the component within its layer.

    Methods:
        dispatch(request, call_next) (Any): Dispatch ECDH decryption middleware.

    Example:
        >>> from middlewares.encryption.ecdh import ECDHDecryptionMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(ECDHDecryptionMiddleware.dispatch).parameters
        True
    """

    def __init__(self, app: Any, ecdh_utility: ECDHUtility | None = None, *args: Any, **kwargs: Any) -> None:
        """Initialize ECDHDecryptionMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            ecdh_utility (ECDHUtility | None): Ecdh utility.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.ecdh_utility = ecdh_utility or UtilityDependency(Utility.ECDH).resolve()

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch ECDH decryption middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for ECDHDecryptionMiddleware.

        Raises:
            None.
        """
        if not request.headers.get("content-type", "").lower().startswith("application/json"):
            return await call_next(request)
        try:
            envelope = json.loads(await request.body())
        except ValueError:
            return await call_next(request)
        if not isinstance(envelope, dict) or envelope.get("encrypted") is not True:
            return await call_next(request)
        public_key = request.headers.get(MiddlewareHeader.CLIENT_PUBLIC_KEY) or envelope.get(
            "client_public_key"
        )
        try:
            decrypted = self.ecdh_utility.decrypt(envelope, public_key)
        except (
            InvalidTag,
            UnsupportedAlgorithm,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            # Lists nested too deep to read.
            RecursionError,
        ):
            return error_response(
                HTTPStatus.BAD_REQUEST, ExceptionKey.BAD_INPUT, "The encrypted payload could not be read"
            )
        request._body = json.dumps(decrypted).encode()
        return await call_next(request)

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
