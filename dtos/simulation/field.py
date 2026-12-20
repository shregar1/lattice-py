from typing import Annotated

from pydantic import AfterValidator

# ASGI wants every header name in lower case.
HeaderName = Annotated[bytes, AfterValidator(bytes.lower)]
Headers = list[tuple[HeaderName, bytes]]
