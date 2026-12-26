from typing import Final

from constants.api.abstraction import IAPIConstant
from dtos.middleware.payload import PayloadSizeDTO

DOCUMENT_MAX_BYTES = 25 * 1024 * 1024


class APISize(IAPIConstant):
    DOCUMENT_UPLOAD: Final[PayloadSizeDTO] = PayloadSizeDTO(
        max_file_bytes=DOCUMENT_MAX_BYTES, min_files=1, max_files=1
    )

    @property
    def entity(self) -> str:
        return "APISize"
