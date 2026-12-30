"""Define the common interface for dtos.configuration.

Extend IConfigurationDTO when adding implementations to dtos.configuration.

Class:
    IConfigurationDTO: Define the shared configuration DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.configuration.abstraction import IConfigurationDTO
    >>> IConfigurationDTO.__name__
    'IConfigurationDTO'
"""

from dtos.abstraction import IDTO


class IConfigurationDTO(IDTO):
    """Define the shared configuration DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.configuration.abstraction import IConfigurationDTO
        >>> IConfigurationDTO.__name__
        'IConfigurationDTO'
    """
