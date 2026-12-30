from inspect import getmembers

from constants.api.definition.abstraction import IDefinitionAPIConstant
from constants.api.definition.document import DocumentAPI
from dtos.middleware.api import APIDTO
from dtos.middleware.api_definition import APIDefinitionDTO


class APIDefinition(DocumentAPI):
    @property
    def entity(self) -> str:
        return "APIDefinition"


APIS = APIDefinitionDTO(
    apis=tuple(item for _, item in getmembers(APIDefinition) if isinstance(item, APIDTO))
).apis

__all__ = ["APIS", "APIDefinition", "IDefinitionAPIConstant"]
