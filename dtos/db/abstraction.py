"""Define the common interface for dtos.db.

Extend IDBDTO when adding implementations to dtos.db.

Class:
    IDBDTO: Define the shared DBDTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.db.abstraction import IDBDTO
    >>> IDBDTO.__name__
    'IDBDTO'
"""

from dtos.abstraction import IDTO


class IDBDTO(IDTO):
    """Define the shared DBDTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.db.abstraction import IDBDTO
        >>> IDBDTO.__name__
        'IDBDTO'
    """
