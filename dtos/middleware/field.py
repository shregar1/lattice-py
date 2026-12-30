"""Provide field middleware dtos operations.

Import one_of, HTTPMethodField from dtos.middleware.field.

Class:
    None.

Method:
    one_of(constant) (AfterValidator): Return one of.

Var:
    HTTPMethodField (Any): HTTP method field.

Example:
    >>> from dtos.middleware.field import one_of
    >>> from inspect import signature
    >>> 'constant' in signature(one_of).parameters
    True
"""

from typing import Annotated, Any

from pydantic import AfterValidator

from constants.http.method import HTTPMethod


def one_of(constant: Any) -> AfterValidator:
    """Return one of.

    Args:
        constant (Any): Constant.

    Returns:
        AfterValidator: One of result.

    Raises:
        None.
    """
    values = frozenset(
        value for name, value in vars(constant).items() if name.isupper() and isinstance(value, (str, int))
    )

    def check(value: Any) -> Any:
        """Check field.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value returned to the caller.

        Raises:
            ValueError: Value is not in constant. name.
        """
        if value not in values:
            raise ValueError(f"{value!r} is not in {constant.__name__}")
        return value

    return AfterValidator(check)


HTTPMethodField = Annotated[str, one_of(HTTPMethod)]
