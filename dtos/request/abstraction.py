"""Define the common interface for dtos.request.

Extend IRequestDTO when adding implementations to dtos.request.

Class:
    IRequestDTO: Define the shared request DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.request.abstraction import IRequestDTO
    >>> hasattr(IRequestDTO, "ORDER")
    True
"""

from datetime import UTC, datetime
from typing import Any, ClassVar, Self

from pydantic import model_validator

from dtos.abstraction import IDTO
from utilities.security.safe_object import SafeObjectUtility


class IRequestDTO(IDTO):
    # Pairs of fields where the second may not be below the first, such as a start and an end.
    """Define the shared request DTO contract.

    Attributes:
        ORDER (ClassVar[tuple[tuple[str, str], ...]]): Named value for order.

    Methods:
        validate_names(data) (Any): Validate names.
        validate_order() (Self): Validate order.

    Example:
        >>> from dtos.request.abstraction import IRequestDTO
        >>> hasattr(IRequestDTO, "ORDER")
        True
    """

    ORDER: ClassVar[tuple[tuple[str, str], ...]] = ()

    @model_validator(mode="before")
    @classmethod
    def validate_names(cls, data: Any) -> Any:
        """Validate names.

        Args:
            data (Any): Input data for this operation.

        Returns:
            Any: Validated names value.

        Raises:
            ValueError: A field name is not accepted.
        """
        if not SafeObjectUtility.is_safe(data):
            raise ValueError("A field name is not accepted")
        return data

    @model_validator(mode="after")
    def validate_order(self) -> Self:
        """Validate order.

        Args:
            None.

        Returns:
            Self: Validated order value.

        Raises:
            ValueError: Last cannot be below first.
        """
        for first, last in self.ORDER:
            low, high = getattr(self, first), getattr(self, last)
            if low is None or high is None:
                continue
            if isinstance(low, datetime):
                low, high = self._with_timezone(low), self._with_timezone(high)
            if high < low:
                raise ValueError(f"{last} cannot be below {first}")
        return self

    # One of the two may come without a time zone, and then Python refuses to compare them.
    @staticmethod
    def _with_timezone(value: datetime) -> datetime:
        """Return with timezone for IRequestDTO.

        Args:
            value (datetime): Value to process.

        Returns:
            datetime: With timezone result for IRequestDTO.

        Raises:
            None.
        """
        return value if value.tzinfo else value.replace(tzinfo=UTC)
