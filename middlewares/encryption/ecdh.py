import json
from typing import Any

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from constants.middleware import MiddlewareHeader
from middlewares.encryption.abstraction import IEncryptionMiddleware
from utilities.crypto.ecdh import ECDHUtility
from utilities.request.response import error_response


class ECDHDecryptionMiddleware(IEncryptionMiddleware):
    def __init__(self, app: Any, ecdh_utility: ECDHUtility | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(app, *args, **kwargs)
        self.ecdh_utility = ecdh_utility or ECDHUtility()

    async def dispatch(self, request: Any, call_next: Any) -> Any:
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
        return type(self).__name__
