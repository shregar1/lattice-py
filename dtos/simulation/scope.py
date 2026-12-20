from typing import Annotated, Literal

from pydantic import Field

from dtos.middleware.field import HTTPMethodField
from dtos.simulation.abstraction import ISimulationDTO
from dtos.simulation.field import Headers


class ASGIVersionDTO(ISimulationDTO):
    version: str = "3.0"
    spec_version: str = "2.3"

    @property
    def entity(self) -> str:
        return "ASGIVersionDTO"


class ScopeDTO(ISimulationDTO):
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
        return "ScopeDTO"
