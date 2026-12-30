"""Define the common interface for dtos.configuration.auth.

Extend IAuthConfigurationDTO when adding implementations to dtos.configuration.auth.

Class:
    IAuthConfigurationDTO: Define the shared auth configuration DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.configuration.auth.abstraction import IAuthConfigurationDTO
    >>> IAuthConfigurationDTO.__name__
    'IAuthConfigurationDTO'
"""

from dtos.configuration.abstraction import IConfigurationDTO


class IAuthConfigurationDTO(IConfigurationDTO):
    """Define the shared auth configuration DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.configuration.auth.abstraction import IAuthConfigurationDTO
        >>> IAuthConfigurationDTO.__name__
        'IAuthConfigurationDTO'
    """
