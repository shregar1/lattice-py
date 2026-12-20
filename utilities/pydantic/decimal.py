from utilities.pydantic.abstraction import IField


class DecimalField(IField):
    RULES = {"allow_inf_nan": False}


# Pass ge=None where an amount can be negative, such as a refund.
class MoneyField(DecimalField):
    # Above this a float no longer keeps the cents.
    RULES = {"description": "Amount of money", "examples": [2500.5], "ge": 0, "le": 10**13}


class PercentageField(DecimalField):
    RULES = {"description": "Percentage from 0 to 100", "examples": [12.5], "ge": 0, "le": 100}
