"""Define the common interface for configurations.auth.

Extend IAuthConfiguration when adding implementations to configurations.auth.

Class:
    IAuthConfiguration: Define the shared auth configuration contract.

Method:
    None.

Var:
    None.

Example:
    >>> from configurations.auth.abstraction import IAuthConfiguration
    >>> IAuthConfiguration.__name__
    'IAuthConfiguration'
"""

from configurations.abstraction import IStoredConfiguration


class IAuthConfiguration(IStoredConfiguration):
    """Define the shared auth configuration contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from configurations.auth.abstraction import IAuthConfiguration
        >>> IAuthConfiguration.__name__
        'IAuthConfiguration'
    """
