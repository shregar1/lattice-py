from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


# Takes an Enum, a constants class such as UserType, or a list of values.
class EnumField(IField):
    RULES: ClassVar[dict[str, Any]] = {"description": "One of a fixed set of values"}

    def __new__(cls, choices: Any, default: Any = ..., **options: Any) -> Any:
        return super().__new__(
            cls, default, **{"examples": cls.values(choices)[:1], **options, "choices": choices}
        )
