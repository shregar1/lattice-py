"""Define the common interface for configurations.database.

Extend IDatabaseConfiguration when adding implementations to configurations.database.

Class:
    IDatabaseConfiguration: Define the shared database configuration contract.

Method:
    None.

Var:
    None.

Example:
    >>> from configurations.database.abstraction import IDatabaseConfiguration
    >>> IDatabaseConfiguration.__name__
    'IDatabaseConfiguration'
"""

from configurations.abstraction import IStoredConfiguration


class IDatabaseConfiguration(IStoredConfiguration):
    """Define the shared database configuration contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from configurations.database.abstraction import IDatabaseConfiguration
        >>> IDatabaseConfiguration.__name__
        'IDatabaseConfiguration'
    """
