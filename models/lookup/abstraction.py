"""Define the common interface for models.lookup.

Extend ILookupModel when adding implementations to models.lookup.

Class:
    ILookupModel: Define the shared lookup model contract.

Method:
    None.

Var:
    None.

Example:
    >>> from models.lookup.abstraction import ILookupModel
    >>> ILookupModel.__name__
    'ILookupModel'
"""

from models.abstraction import IModel


class ILookupModel(IModel):
    """Define the shared lookup model contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.lookup.abstraction import ILookupModel
        >>> ILookupModel.__name__
        'ILookupModel'
    """
