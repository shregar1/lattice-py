"""Exercise layer behavior.

Import TestLayer from abstractions.test.

Class:
    TestLayer: Exercise layer behavior.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.test import TestLayer
    >>> TestLayer.__name__
    'TestLayer'
"""

from abc import ABC, abstractmethod


class TestLayer(ABC):
    # No constructor here: pytest does not collect test classes that have one.
    """Exercise layer behavior.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from abstractions.test import TestLayer
        >>> TestLayer.__name__
        'TestLayer'
    """

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
