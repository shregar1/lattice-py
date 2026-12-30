"""Declare field simulation dtos values.

Import HeaderName, Headers from dtos.simulation.field.

Class:
    None.

Method:
    None.

Var:
    HeaderName (Any): Header name.
    Headers (Any): Headers.

Example:
    >>> from dtos.simulation.field import HeaderName
"""

from typing import Annotated

from pydantic import AfterValidator

# ASGI wants every header name in lower case.
HeaderName = Annotated[bytes, AfterValidator(bytes.lower)]
Headers = list[tuple[HeaderName, bytes]]
