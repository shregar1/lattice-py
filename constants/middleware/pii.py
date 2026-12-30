from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class PIIRedaction(IMiddlewareConstant):
    REPLACEMENT: Final[str] = "[REDACTED_PII]"

    @property
    def entity(self) -> str:
        return "PIIRedaction"
