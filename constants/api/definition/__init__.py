from inspect import getmembers

from constants.api.definition.document import DocumentAPI
from dtos.middleware.api import APIDTO


class APIDefinition(DocumentAPI):
    @property
    def entity(self) -> str:
        return "APIDefinition"


APIS = tuple(item for _, item in getmembers(APIDefinition) if isinstance(item, APIDTO))
if len({api.operation_id for api in APIS}) != len(APIS):
    raise ValueError("API operation IDs must be unique")
