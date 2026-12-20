from utilities.pydantic.abstraction import IField


class FileField(IField):
    RULES = {"description": "Uploaded file"}
