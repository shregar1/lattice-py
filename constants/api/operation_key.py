from typing import Final

from constants.api.abstraction import IAPIConstant


class APIOperationKey(IAPIConstant):
    # The OpenAPI operation id of each API, under its name in APIDefinition.
    DOCUMENT_UPLOAD: Final[str] = "document_upload"
    DOCUMENT_METADATA: Final[str] = "document_metadata"

    @property
    def entity(self) -> str:
        return "APIOperationKey"
