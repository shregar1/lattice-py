from typing import Final

from constants.api.abstraction import IAPIConstant


class APIResponseKey(IAPIConstant):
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
        return "APIResponseKey"


class APIStatus(IAPIConstant):
    SUCCESS: Final[str] = "SUCCESS"
    FAILED: Final[str] = "FAILED"

    @property
    def entity(self) -> str:
        return "APIStatus"
