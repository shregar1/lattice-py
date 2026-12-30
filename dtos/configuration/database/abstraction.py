"""Define the common interface for dtos.configuration.database.

Extend IDatabaseConfigurationDTO when adding implementations to dtos.configuration.database.

Class:
    IDatabaseConfigurationDTO: Define the shared database configuration DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.configuration.database.abstraction import IDatabaseConfigurationDTO
    >>> IDatabaseConfigurationDTO.__name__
    'IDatabaseConfigurationDTO'
"""

from dtos.configuration.abstraction import IConfigurationDTO


class IDatabaseConfigurationDTO(IConfigurationDTO):
    """Define the shared database configuration DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.configuration.database.abstraction import IDatabaseConfigurationDTO
        >>> IDatabaseConfigurationDTO.__name__
        'IDatabaseConfigurationDTO'
    """
