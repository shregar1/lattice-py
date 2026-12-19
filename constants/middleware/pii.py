from typing import Final

from constants.abstraction import IConstant


class PIIRedaction(IConstant):
    REPLACEMENT: Final[str] = "[REDACTED_PII]"

    @property
    def entity(self) -> str:
        return "PIIRedaction"
