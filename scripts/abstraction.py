"""Define the common interface for scripts.

Extend IScript when adding implementations to scripts.

Class:
    IScript: Define the shared script contract.

Method:
    None.

Var:
    None.

Example:
    >>> from scripts.abstraction import IScript
    >>> IScript.__name__
    'IScript'
"""

from abstractions.script import ScriptLayer


class IScript(ScriptLayer):
    """Define the shared script contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from scripts.abstraction import IScript
        >>> IScript.__name__
        'IScript'
    """
