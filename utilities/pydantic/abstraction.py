import re
from enum import Enum
from typing import Any, ClassVar, Self

from pydantic import Field, ValidationError, WrapValidator
from pydantic.fields import FieldInfo
from pydantic_core import PydanticCustomError, PydanticKnownError

from utilities.abstraction import IUtility


# The base of every field. Written beside the type: email: str = EmailField(description="...").
# A child keeps the rules and the checks of its parent and adds its own.
class IField(IUtility):
    # What pydantic's Field takes, and: allow_empty for "", choices for the only allowed values,
    # max_items for the longest list inside a value that has no type of its own.
    # A pattern describes the whole value.
    RULES: ClassVar[dict[str, Any]] = {}
    # The rules checked here. Every other one goes to pydantic.
    CHECKED: ClassVar[frozenset[str]] = frozenset(
        {"allow_empty", "choices", "pattern", "min_length", "max_length", "max_items"}
        | {"ge", "gt", "le", "lt", "multiple_of"}
    )
    # The null character, and half of a surrogate pair.
    UNSTORABLE: ClassVar[re.Pattern[str]] = re.compile("[\x00\ud800-\udfff]")
    # How the docs name the length of this type: maxLength, maxItems.
    LENGTH_NAME: ClassVar[str] = "Length"
    # The rule, the error pydantic gives for it, and its name in the docs.
    RANGES: ClassVar[tuple[tuple[str, str, str], ...]] = (
        ("ge", "greater_than_equal", "minimum"),
        ("gt", "greater_than", "exclusiveMinimum"),
        ("le", "less_than_equal", "maximum"),
        ("lt", "less_than", "exclusiveMaximum"),
        ("multiple_of", "multiple_of", "multipleOf"),
    )

    rules: dict[str, Any]
    choices: list[Any] | None

    def __new__(cls, default: Any = ..., **options: Any) -> Any:
        return cls.create(options).field(default)

    # For a response or a record: email: str = EmailField.output(description="..."). The same docs,
    # but none of the checks, so a record saved before a rule existed can still be read. A limit
    # given here still holds.
    @classmethod
    def output(cls, default: Any = ..., **options: Any) -> Any:
        rules = cls.merge({})
        told = {name: rules[name] for name in ("description", "examples", "repr") if name in rules}
        extra = {**rules["json_schema_extra"], **options.pop("json_schema_extra", {})}
        if extra:
            told["json_schema_extra"] = extra
        options = {**told, **options}
        return Field(**options) if "default_factory" in options else Field(default, **options)

    @classmethod
    def create(cls, options: dict[str, Any]) -> Self:
        self = super().__new__(cls)
        self.rules = cls.merge(options)
        choices = self.rules.get("choices")
        self.choices = None if choices is None else self.values(choices)
        return self

    # An option given as None drops the rule: MoneyField(ge=None).
    @classmethod
    def merge(cls, options: dict[str, Any]) -> dict[str, Any]:
        merged: dict[str, Any] = {}
        for source in (
            *(vars(parent).get("RULES", {}) for parent in reversed(cls.__mro__)),
            options,
        ):
            extra = {
                **merged.get("json_schema_extra", {}),
                **(source.get("json_schema_extra") or {}),
            }
            merged.update({**source, "json_schema_extra": extra})
        return {name: value for name, value in merged.items() if value is not None}

    def field(self, default: Any) -> FieldInfo:
        options = {name: value for name, value in self.rules.items() if name not in self.CHECKED}
        options["json_schema_extra"] = {**self.documented(), **options["json_schema_extra"]}
        field = Field(**options) if "default_factory" in options else Field(default, **options)
        field.metadata = [*field.metadata, WrapValidator(self.validate)]
        return field

    # The steps, in order. Each gets the value only when the steps before it passed.
    def validate(self, value: Any, check_type: Any) -> Any:
        self.check_text(value)
        if self.check_empty(value, check_type):
            return check_type(value)
        value = check_type(value)
        self.check_size(value)
        self.check_items(value)
        self.check_pattern(value)
        self.check_choices(value)
        return self.check_rule(value)

    # 0. Text that Postgres cannot store, also inside a list or a dict.
    def check_text(self, value: Any) -> None:
        waiting = [value]
        while waiting:
            item = waiting.pop()
            if isinstance(item, dict):
                waiting += [*item.keys(), *item.values()]
            elif isinstance(item, (list, tuple, set, frozenset)):
                waiting += item
            elif isinstance(item, str) and self.UNSTORABLE.search(item):
                raise PydanticCustomError("invalid_text", "Text has a character that is not allowed")

    # 1. Null and empty. True means that the value may be empty, so only its type is left to check.
    def check_empty(self, value: Any, check_type: Any) -> bool:
        if value is None:
            try:
                check_type(None)
            except ValidationError:
                raise PydanticCustomError("null_value", "Value cannot be null") from None
            return True
        if isinstance(value, str) and not value.strip():
            if not self.rules.get("allow_empty", False):
                raise PydanticCustomError("empty_value", "Value cannot be empty")
            return value == ""
        return False

    # 2. The type is checked by pydantic, from the annotation.

    # 3. Length of a text or a list, range of a number.
    def check_size(self, value: Any) -> None:
        low, high = self.rules.get("min_length"), self.rules.get("max_length")
        if low is not None or high is not None:
            is_list = isinstance(value, (list, tuple, set, frozenset, dict))
            size = len(value if is_list else str(value))
            if low is not None and size < low:
                raise self._length_error("too_short", "min_length", low, size, is_list)
            if high is not None and size > high:
                raise self._length_error("too_long", "max_length", high, size, is_list)
        for rule, error, _ in self.RANGES:
            limit = self.rules.get(rule)
            if limit is not None and not self._in_range(rule, value, limit):
                raise PydanticKnownError(error, {rule: limit})

    # Lists inside an open value. An item with a type of its own has checked its lists already.
    def check_items(self, value: Any) -> None:
        limit = self.rules.get("max_items")
        if limit is None:
            return
        # The list of a ListField has its own max_length.
        waiting = [*value] if value and "max_length" in self.rules else [value]
        while waiting:
            item = waiting.pop()
            if isinstance(item, dict):
                waiting += item.values()
            elif isinstance(item, (list, tuple, set, frozenset)):
                if len(item) > limit:
                    raise self._length_error("too_long", "max_length", limit, len(item), True)
                waiting += item

    # 4. Regex.
    def check_pattern(self, value: Any) -> None:
        pattern = self.rules.get("pattern")
        if pattern is not None and not re.fullmatch(pattern, str(value)):
            raise PydanticKnownError("string_pattern_mismatch", {"pattern": pattern})

    # 5. Constant values.
    def check_choices(self, value: Any) -> None:
        plain = value.value if isinstance(value, Enum) else value
        if self.choices is not None and plain not in self.choices:
            expected = ", ".join(map(str, self.choices))
            raise PydanticCustomError("not_a_choice", "Must be one of: {expected}", {"expected": expected})

    # 6. What no rule above can say. Raise ValueError, or return the value to keep.
    def check_rule(self, value: Any) -> Any:
        return value

    # The limits are checked here and not by pydantic, so the docs need them as well.
    def documented(self) -> dict[str, Any]:
        names = {rule: name for rule, _, name in self.RANGES}
        names |= {"min_length": f"min{self.LENGTH_NAME}", "max_length": f"max{self.LENGTH_NAME}"}
        names |= {"pattern": "pattern"}
        found = {name: self.rules[rule] for rule, name in names.items() if rule in self.rules}
        return found if self.choices is None else {**found, "enum": self.choices}

    # An Enum, a constants class, or a list of values.
    @staticmethod
    def values(choices: Any) -> list[Any]:
        if not isinstance(choices, type):
            found = list(choices)
        elif issubclass(choices, Enum):
            found = [choice.value for choice in choices]
        else:
            found = [
                value
                for name, value in vars(choices).items()
                if name.isupper() and isinstance(value, (str, int))
            ]
        if not found:
            raise ValueError(f"{choices!r} has no values")
        return found

    @staticmethod
    def _in_range(rule: str, value: Any, limit: Any) -> bool:
        if rule == "multiple_of":
            return value % limit == 0
        return {
            "ge": value >= limit,
            "gt": value > limit,
            "le": value <= limit,
            "lt": value < limit,
        }[rule]

    @staticmethod
    def _length_error(error: str, rule: str, limit: int, size: int, is_list: bool) -> Exception:
        if is_list:
            return PydanticKnownError(error, {"field_type": "List", rule: limit, "actual_length": size})
        return PydanticKnownError(f"string_{error}", {rule: limit})
