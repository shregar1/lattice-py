"""Define the supported values for payload size.

Import PayloadSize from constants.middleware.payload_size.

Class:
    PayloadSize: Define the supported values for payload size.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.payload_size import PayloadSize
    >>> hasattr(PayloadSize, "KB")
    True
"""

from typing import Final

from constants.api.definition import APIS
from constants.middleware.abstraction import IMiddlewareConstant
from dependencies.dto import dto_type
from dtos.middleware.api import APIDTO
from dtos.middleware.payload import PayloadSizeDTO


class PayloadSize(IMiddlewareConstant):
    """Define the supported values for payload size.

    Attributes:
        KB (Final[int]): Named value for kb.
        MB (Final[int]): Named value for mb.
        GLOBAL (Final[PayloadSizeDTO]): Named value for global.
        RULES (Final[tuple[APIDTO, ...]]): Named value for rules.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.payload_size import PayloadSize
        >>> hasattr(PayloadSize, "KB")
        True
    """

    KB: Final[int] = 1024
    MB: Final[int] = 1024 * KB

    # Any of these can be changed with a PAYLOAD_* setting, such as PAYLOAD_MAX_FILE_BYTES.
    GLOBAL: Final[PayloadSizeDTO] = dto_type(PayloadSizeDTO)(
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

    # Definitions whose size is enforced, such as APIDefinition.DOCUMENT_UPLOAD.
    # Limits a definition leaves out stay global. When several match, the last one wins.
    RULES: Final[tuple[APIDTO, ...]] = APIS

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
        return "PayloadSize"
