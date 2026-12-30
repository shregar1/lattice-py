"""Define the supported values for API responses.

Import APIResponses, UPLOAD_KEY from constants.api.definition.responses.

Class:
    APIResponses: Define the supported values for API responses.

Method:
    None.

Var:
    UPLOAD_KEY (str): Named value for upload key.

Example:
    >>> from constants.api.definition.responses import APIResponses
    >>> hasattr(APIResponses, "ERRORS")
    True
"""

from typing import Any, Final

from constants.api.definition.abstraction import IDefinitionAPIConstant
from constants.api.message import APIMessage
from constants.exception import ExceptionMessage
from dtos.response.envelope import Envelope

UPLOAD_KEY = "DOCUMENT_UPLOAD_SUCCESS"


def _response(key: str, message: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return response.

    Args:
        key (str): Lookup key for the requested entry.
        message (str): Message associated with the operation.
        data (dict[str, Any] | None): Input data for this operation.

    Returns:
        dict[str, Any]: Response returned to the caller.

    Raises:
        None.
    """
    example = {
        "transactionUrn": "017266f1-0230-4827-b931-13f1e229dbcf",
        "referenceUrn": "example-request",
        "status": "SUCCESS" if data is not None else "FAILED",
        "responseMessage": message,
        "responseKey": key,
        "data": data or {},
        "errors": [],
        "timestamp": "2026-01-01T00:00:00Z",
    }
    response = {
        "description": message,
        "content": {"application/json": {"example": example}},
    }
    if data is None:
        response["model"] = Envelope[dict[str, Any]]
    return response


class APIResponses(IDefinitionAPIConstant):
    """Define the supported values for API responses.

    Attributes:
        ERRORS (Final[dict[int, dict[str, Any]]]): Named value for errors.
        DOCUMENT_UPLOAD (Final[dict[int, dict[str, Any]]]): Named value for document upload.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.definition.responses import APIResponses
        >>> hasattr(APIResponses, "ERRORS")
        True
    """

    ERRORS: Final[dict[int, dict[str, Any]]] = {
        status: _response(key, getattr(ExceptionMessage, key))
        for status, key in (
            (400, "BAD_INPUT"),
            (401, "UNAUTHORIZED"),
            (403, "FORBIDDEN"),
            (409, "CONFLICT"),
            (413, "PAYLOAD_TOO_LARGE"),
            (422, "VALIDATION_ERROR"),
            (429, "TOO_MANY_REQUESTS"),
            (500, "INTERNAL_SERVER_ERROR"),
            (502, "BAD_GATEWAY"),
            (503, "SERVICE_UNAVAILABLE"),
        )
    }
    DOCUMENT_UPLOAD: Final[dict[int, dict[str, Any]]] = {
        201: _response(
            UPLOAD_KEY,
            APIMessage.DOCUMENT_UPLOADED,
            {
                "urn": "6adcaf71-baa5-4af0-bfd4-8ac4f7928c8b",
                "file_name": "report.pdf",
                "content_type": "application/pdf",
                "size_bytes": 20480,
                "created_at": "2026-01-01T00:00:00Z",
            },
        ),
        **ERRORS,
    }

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
        return "APIResponses"
