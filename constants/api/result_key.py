from constants.api.abstraction import IAPIConstant


class APIResultKey(IAPIConstant):
    # DOCUMENT_UPLOADED: Final[str] = "DOCUMENT_UPLOADED"

    @property
    def entity(self) -> str:
        return "APIResultKey"
