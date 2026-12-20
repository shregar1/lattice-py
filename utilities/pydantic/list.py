from utilities.pydantic.abstraction import IField


class ListField(IField):
    RULES = {"description": "List of items"}
    LENGTH_NAME = "Items"
