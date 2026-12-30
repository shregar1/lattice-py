from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


# For a measurement or a score. An amount of money goes in a MoneyField.
class FloatField(IField):
    RULES: ClassVar[dict[str, Any]] = {
        "description": "Number with decimals",
        "examples": [12.5],
        "allow_inf_nan": False,
    }
