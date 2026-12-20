from utilities.pydantic.abstraction import IField


class BooleanField(IField):
    RULES = {"examples": [True]}
