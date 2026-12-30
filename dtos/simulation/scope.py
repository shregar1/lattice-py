"""Define scope simulation dtos types.

Import ASGIVersionDTO, ScopeDTO from dtos.simulation.scope.

Class:
    ASGIVersionDTO: Represent ASGI version data exchanged between layers.
    ScopeDTO: Represent scope data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.simulation.scope import ASGIVersionDTO
    >>> 'version' in ASGIVersionDTO.model_fields
    True
"""

from typing import Annotated, Literal

from pydantic import Field

from dtos.middleware.field import HTTPMethodField
from dtos.simulation.abstraction import ISimulationDTO
from dtos.simulation.field import Headers


class ASGIVersionDTO(ISimulationDTO):
    """Represent ASGI version data exchanged between layers.

    Attributes:
        version (str): Version.
        spec_version (str): Spec version.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.scope import ASGIVersionDTO
        >>> 'version' in ASGIVersionDTO.model_fields
        True
    """

    version: str = "3.0"
    spec_version: str = "2.3"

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
        return "ASGIVersionDTO"


class ScopeDTO(ISimulationDTO):
    """Represent scope data exchanged between layers.

    Attributes:
        type (Literal['http']): Type.
        asgi (ASGIVersionDTO): Asgi.
        http_version (str): Http version.
        method (HTTPMethodField): HTTP verb for the operation.
        scheme (Literal['http', 'https']): Scheme.
        path (Annotated[str, Field(pattern='^/[^?]*$')]): Location of the target resource.
        raw_path (bytes | None): Raw path.
        query_string (bytes): Query string.
        root_path (str): Root path.
        headers (Headers): Header values for the exchange.
        client (tuple[str, int] | None): Client used to communicate with the underlying service.
        server (tuple[str, int | None] | None): Server.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.simulation.scope import ScopeDTO
        >>> 'type' in ScopeDTO.model_fields
        True
    """

    type: Literal["http"] = "http"
    asgi: ASGIVersionDTO = Field(default_factory=ASGIVersionDTO)
    http_version: str = "1.1"
    method: HTTPMethodField
    scheme: Literal["http", "https"] = "http"
    # Without the query string.
    path: Annotated[str, Field(pattern=r"^/[^?]*$")]
    # The path as sent, still percent-encoded.
    raw_path: bytes | None = None
    # Percent-encoded and without the "?".
    query_string: bytes = b""
    root_path: str = ""
    headers: Headers = Field(default_factory=list)
    # The caller's IP address and port.
    client: tuple[str, int] | None = None
    # The host and port that were called.
    server: tuple[str, int | None] | None = None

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
        return "ScopeDTO"
