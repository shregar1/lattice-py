"""Define the common interface for models.

Extend IModel when adding implementations to models.

Class:
    IModel: Define the shared model contract.

Method:
    None.

Var:
    None.

Example:
    >>> from models.abstraction import IModel
    >>> IModel.__name__
    'IModel'
"""

from abstractions.model import ModelLayer


class IModel(ModelLayer):
    """Define the shared model contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.abstraction import IModel
        >>> IModel.__name__
        'IModel'
    """
