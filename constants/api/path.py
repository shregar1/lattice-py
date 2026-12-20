from typing import Final

from constants.api.abstraction import IAPIConstant
from constants.api.action import APIAction
from constants.api.base_url import APIBaseURL
from constants.api.resource import APIResource
from constants.api.user import APIUser
from constants.api.version import APIVersion
from dtos.middleware.path import APIPathDTO


class APIPath(IAPIConstant):
    # One path for each API, grouped by its first part.

    # admin
    # "/api/v1/admin/document/{urn}/upload"
    ADMIN_DOCUMENT_UPLOAD: Final[APIPathDTO] = APIPathDTO(
        base_url=APIBaseURL.API,
        version=APIVersion.V1,
        user=APIUser.ADMIN,
        resource=APIResource.DOCUMENT,
        parts=("{urn}",),
        action=APIAction.UPLOAD,
    )

    @property
    def entity(self) -> str:
        return "APIPath"
