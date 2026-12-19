from constants.api.abstraction import IAPIConstant


class APISize(IAPIConstant):
    # DOCUMENT_UPLOAD: Final[PayloadSizeDTO] = PayloadSizeDTO(max_file_bytes=25 * 1024 * 1024)

    @property
    def entity(self) -> str:
        return "APISize"
