"""Define the common interface for dtos.

Extend IDTO when adding implementations to dtos.

Class:
    IDTO: Define the shared DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.abstraction import IDTO
    >>> IDTO.__name__
    'IDTO'
"""

from abstractions.dto import DTOLayer


class IDTO(DTOLayer):
    """Define the shared DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.abstraction import IDTO
        >>> IDTO.__name__
        'IDTO'
    """
