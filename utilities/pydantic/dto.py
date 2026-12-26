from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


class DTOField(IField):
    RULES: ClassVar[dict[str, Any]] = {"description": "Nested object"}
