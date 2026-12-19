from typing import Annotated, Any

from pydantic import AfterValidator

from constants.http.method import HTTPMethod


def one_of(constant: Any) -> AfterValidator:
    values = frozenset(
        value for name, value in vars(constant).items() if name.isupper() and isinstance(value, (str, int))
    )

    def check(value: Any) -> Any:
        if value not in values:
            raise ValueError(f"{value!r} is not in {constant.__name__}")
        return value

    return AfterValidator(check)


HTTPMethodField = Annotated[str, one_of(HTTPMethod)]
