import re
from collections.abc import Sequence
from typing import Any

from constants.regex import Regex
from middlewares.validation.abstraction import IValidationMiddleware


class SecretLeakMiddleware(IValidationMiddleware):
    def __init__(
        self,
        app: Any,
        extra_names: Sequence[str | re.Pattern[str]] = (),
        extra_values: Sequence[str | re.Pattern[str]] = (),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.names = Regex.compile_patterns([*Regex.SECRET_NAMES, *extra_names])
        self.values = Regex.compile_patterns([*Regex.SECRET_VALUES, *extra_values])

    def sanitize_response(self, body: Any) -> tuple[Any, list[str]]:
        fields: list[str] = []
        return self._strip(body, fields), fields

    def _strip(self, data: Any, fields: list[str], path: str = "") -> Any:
        if isinstance(data, list):
            return [self._strip(item, fields, path) for item in data]
        if not isinstance(data, dict):
            return data
        cleaned = {}
        for key, value in data.items():
            field = f"{path}.{key}" if path else key
            if self._is_secret(key, value):
                fields.append(field)
            else:
                cleaned[key] = self._strip(value, fields, field)
        return cleaned

    def _is_secret(self, key: str, value: Any) -> bool:
        if not isinstance(value, str) or not value:
            return False
        return any(name.search(key) for name in self.names) or any(
            pattern.search(value) for pattern in self.values
        )
