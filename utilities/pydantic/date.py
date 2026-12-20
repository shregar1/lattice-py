from utilities.pydantic.abstraction import IField


class DateField(IField):
    RULES = {"description": "Date", "examples": ["2026-01-15"]}
