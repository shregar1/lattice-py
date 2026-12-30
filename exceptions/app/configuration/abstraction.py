"""Define the common interface for exceptions.app.configuration.

Extend IConfigurationException when adding implementations to exceptions.app.configuration.

Class:
    IConfigurationException: Define the shared configuration exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.app.configuration.abstraction import IConfigurationException
    >>> IConfigurationException.__name__
    'IConfigurationException'
"""

from exceptions.app.abstraction import IAppException


class IConfigurationException(IAppException):
    """Define the shared configuration exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.app.configuration.abstraction import IConfigurationException
        >>> IConfigurationException.__name__
        'IConfigurationException'
    """
