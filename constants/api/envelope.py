from typing import Final

from constants.api.abstraction import IAPIConstant


class APIResponseField(IAPIConstant):
    TRANSACTION_URN: Final[str] = "transactionUrn"
    REFERENCE_URN: Final[str] = "referenceUrn"
    STATUS: Final[str] = "status"
    RESPONSE_MESSAGE: Final[str] = "responseMessage"
    RESPONSE_KEY: Final[str] = "responseKey"
    DATA: Final[str] = "data"
    ERRORS: Final[str] = "errors"
    TIMESTAMP: Final[str] = "timestamp"

    @property
    def entity(self) -> str:
        return "APIResponseField"
