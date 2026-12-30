"""Represent rate limit data exchanged between layers.

Import RateLimitDTO from dtos.middleware.rate_limit.limit.

Class:
    RateLimitDTO: Represent rate limit data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.rate_limit.limit import RateLimitDTO
    >>> 'requests' in RateLimitDTO.model_fields
    True
"""

from pydantic import ConfigDict

from dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTO
from utilities.pydantic import CountField, FloatField


class RateLimitDTO(IRateLimitMiddlewareDTO):
    """Represent rate limit data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        requests (int): Most requests in one window.
        window_seconds (float): Length of the window, in seconds.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.middleware.rate_limit.limit import RateLimitDTO
        >>> 'requests' in RateLimitDTO.model_fields
        True
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={"description": "How many requests are allowed in how much time."},
    )

    requests: int = CountField.output(ge=0, description="Most requests in one window")
    window_seconds: float = FloatField.output(
        gt=0, description="Length of the window, in seconds", examples=[60]
    )

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "RateLimitDTO"
