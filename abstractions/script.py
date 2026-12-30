"""Shared context for scripts.

Import ScriptLayer from abstractions.script.

Class:
    ScriptLayer: Shared context for scripts.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.script import ScriptLayer
    >>> ScriptLayer.__name__
    'ScriptLayer'
"""

from abstractions.abstraction import ILayer


class ScriptLayer(ILayer):
    """Shared context for scripts.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.script import ScriptLayer
        >>> ScriptLayer.__name__
        'ScriptLayer'
    """
