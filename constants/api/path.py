"""Define the supported values for API path.

Import APIPath from constants.api.path.

Class:
    APIPath: Define the supported values for API path.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.path import APIPath
    >>> hasattr(APIPath, "ADMIN_DOCUMENT_UPLOAD")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant
from constants.api.action import APIAction
from constants.api.base_url import APIBaseURL
from constants.api.resource import APIResource
from constants.api.user import APIUser
from constants.api.version import APIVersion
from dependencies.dto import dto_type
from dtos.middleware.path import APIPathDTO


class APIPath(IAPIConstant):
    # One path for each API, grouped by its first part.

    # admin
    # "/api/v1/admin/document/{urn}/upload"
    """Define the supported values for API path.

    Attributes:
        ADMIN_DOCUMENT_UPLOAD (Final[APIPathDTO]): Named value for admin document upload.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.path import APIPath
        >>> hasattr(APIPath, "ADMIN_DOCUMENT_UPLOAD")
        True
    """

    ADMIN_DOCUMENT_UPLOAD: Final[APIPathDTO] = dto_type(APIPathDTO)(
        base_url=APIBaseURL.API,
        version=APIVersion.V1,
        user=APIUser.ADMIN,
        resource=APIResource.DOCUMENT,
        parts=("{urn}",),
        action=APIAction.UPLOAD,
    )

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
        return "APIPath"
