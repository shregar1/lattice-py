from constants.api.description.document import DocumentDescription


class APIDescription(DocumentDescription):
    @property
    def entity(self) -> str:
        return "APIDescription"
