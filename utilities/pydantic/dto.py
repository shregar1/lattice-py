from utilities.pydantic.abstraction import IField


class DTOField(IField):
    RULES = {"description": "Nested object"}
