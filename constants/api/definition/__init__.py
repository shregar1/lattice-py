from constants.api.definition.document import DocumentAPI


# One file for each group of APIs. Add its class here.
class APIDefinition(
    DocumentAPI,
):
    @property
    def entity(self) -> str:
        return "APIDefinition"
