from typing import Final

from constants.abstraction import IConstant
from dtos.middleware.payload.size import PayloadSizeDTO


class PayloadSize(IConstant):
    KB: Final[int] = 1024
    MB: Final[int] = 1024 * KB

    # Any of these can be changed with a PAYLOAD_* setting, such as PAYLOAD_MAX_FILE_BYTES.
    GLOBAL: Final[PayloadSizeDTO] = PayloadSizeDTO(
        min_body_bytes=0,
        max_body_bytes=1 * MB,
        min_file_bytes=0,
        max_file_bytes=10 * MB,
        min_files=0,
        max_files=10,
        min_upload_bytes=0,
        max_upload_bytes=50 * MB,
        max_field_bytes=1 * MB,
        max_header_bytes=16 * KB,
        max_url_bytes=8 * KB,
    )

    # Limits for single APIs, by path or by method and path. Anything left out stays global.
    # When several rules match, the last one wins.
    # "POST /api/v1/documents*": PayloadSizeDTO(max_file_bytes=25 * MB, min_files=1),
    # "/api/v1/notes": PayloadSizeDTO(min_body_bytes=10),
    RULES: Final[dict[str, PayloadSizeDTO]] = {}

    @property
    def entity(self) -> str:
        return "PayloadSize"
