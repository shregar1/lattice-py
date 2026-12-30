"""Define the common interface for dtos.utility.

Extend IUtilityDTO when adding implementations to dtos.utility.

Class:
    IUtilityDTO: Define the shared utility DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.utility.abstraction import IUtilityDTO
    >>> IUtilityDTO.__name__
    'IUtilityDTO'
"""

from dtos.abstraction import IDTO


class IUtilityDTO(IDTO):
    """Define the shared utility DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.utility.abstraction import IUtilityDTO
        >>> IUtilityDTO.__name__
        'IUtilityDTO'
    """
