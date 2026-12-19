from typing import Final

from constants.api.abstraction import IAPIConstant


class APIEndpoint(IAPIConstant):
    API: Final[str] = "/api"
    V1: Final[str] = f"{API}/v1"

    # Full paths, such as:
    # DOCUMENT_UPLOAD: Final[str] = f"{V1}/document/{{urn}}/upload"

    @property
    def entity(self) -> str:
        return "APIEndpoint"
