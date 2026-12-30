from constants.api.description.abstraction import IDescriptionAPIConstant
from constants.api.description.document import DocumentDescription


class APIDescription(DocumentDescription):
    @property
    def entity(self) -> str:
        return "APIDescription"


__all__ = ["IDescriptionAPIConstant"]
