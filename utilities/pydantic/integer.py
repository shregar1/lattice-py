from utilities.pydantic.abstraction import IField


class IntegerField(IField):
    # What a bigint column holds.
    RULES = {"ge": -(2**63), "le": 2**63 - 1}


class IDField(IntegerField):
    RULES = {"description": "Internal identifier of the record", "examples": [1042], "ge": 1}


class CountField(IntegerField):
    RULES = {"description": "How many there are", "examples": [12], "ge": 0}


class SequenceField(IntegerField):
    RULES = {"description": "Position in the list", "examples": [1], "ge": 0}
