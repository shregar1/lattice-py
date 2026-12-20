from utilities.pydantic.abstraction import IField


class DateTimeField(IField):
    RULES = {"description": "Date and time", "examples": ["2026-01-15T09:00:00Z"]}


class CreatedAtField(DateTimeField):
    RULES = {"description": "When the record was created"}


class ExpiresAtField(DateTimeField):
    RULES = {"description": "When it stops being valid"}
