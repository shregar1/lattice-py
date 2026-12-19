from typing import Any

from constants.regex import Regex
from middlewares.validation.abstraction import IValidationMiddleware

_PATTERNS = Regex.compile_patterns([Regex.XSS, Regex.SQL_INJECTION])


class InjectionValidationMiddleware(IValidationMiddleware):
    async def validate_request(self, request: Any) -> str | None:
        for key, value in request.query_params.multi_items():
            if self._is_malicious(value):
                return f"Script or SQL injection detected in query parameter '{key}'"
        field = self._find(await self.json_body(request))
        return None if field is None else f"Script or SQL injection detected in field '{field}'"

    def _find(self, data: Any, path: str = "") -> str | None:
        if isinstance(data, str):
            return path if self._is_malicious(data) else None
        if isinstance(data, dict):
            children = ((f"{path}.{key}" if path else key, value) for key, value in data.items())
        elif isinstance(data, list):
            children = ((f"{path}[{index}]", value) for index, value in enumerate(data))
        else:
            return None
        return next(
            (found for name, value in children if (found := self._find(value, name)) is not None), None
        )

    @staticmethod
    def _is_malicious(text: str) -> bool:
        return any(pattern.search(text) for pattern in _PATTERNS)
