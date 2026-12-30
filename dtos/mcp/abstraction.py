"""Define the common interface for dtos.mcp.

Extend IMCPDTO when adding implementations to dtos.mcp.

Class:
    IMCPDTO: Define the shared MCPDTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.mcp.abstraction import IMCPDTO
    >>> IMCPDTO.__name__
    'IMCPDTO'
"""

from dtos.abstraction import IDTO


class IMCPDTO(IDTO):
    """Define the shared MCPDTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.mcp.abstraction import IMCPDTO
        >>> IMCPDTO.__name__
        'IMCPDTO'
    """
