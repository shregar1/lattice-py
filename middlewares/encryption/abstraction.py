"""Define the common interface for middlewares.encryption.

Extend IEncryptionMiddleware when adding implementations to middlewares.encryption.

Class:
    IEncryptionMiddleware: Define the shared encryption middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.encryption.abstraction import IEncryptionMiddleware
    >>> IEncryptionMiddleware.__name__
    'IEncryptionMiddleware'
"""

from middlewares.abstraction import IMiddleware


class IEncryptionMiddleware(IMiddleware):
    """Define the shared encryption middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.encryption.abstraction import IEncryptionMiddleware
        >>> IEncryptionMiddleware.__name__
        'IEncryptionMiddleware'
    """
