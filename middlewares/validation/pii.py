import re
from typing import Any

from constants.middleware import PIIRedaction
from constants.regex import Regex
from middlewares.validation.abstraction import IValidationMiddleware


class PIIRedactionMiddleware(IValidationMiddleware):
    def sanitize_response(self, body: Any) -> tuple[Any, list[str]]:
        fields: list[str] = []
        return self._redact(body, fields), fields

    def _redact(self, data: Any, fields: list[str], path: str = "") -> Any:
        if isinstance(data, dict):
            return {
                key: self._redact(value, fields, f"{path}.{key}" if path else key)
                for key, value in data.items()
            }
        if isinstance(data, list):
            return [self._redact(item, fields, path) for item in data]
        if isinstance(data, str) and self._is_pii(data):
            fields.append(path)
            return PIIRedaction.REPLACEMENT
        return data

    @staticmethod
    def _is_pii(value: str) -> bool:
        return bool(
            re.match(Regex.SSN, value) or re.match(Regex.CARD, value.replace("-", "").replace(" ", ""))
        )
