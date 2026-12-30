"""Provide reusable safe object operations.

Import SafeObjectUtility from utilities.security.safe_object.

Class:
    SafeObjectUtility: Provide reusable safe object operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.safe_object import SafeObjectUtility
    >>> from inspect import signature
    >>> 'data' in signature(SafeObjectUtility.is_safe).parameters
    True
"""

from typing import Any

from utilities.security.abstraction import ISecurityUtility


# Names that reach into the language instead of the data once an object is merged into another:
# "__proto__" in JavaScript, "__class__" in Python.
class SafeObjectUtility(ISecurityUtility):
    """Provide reusable safe object operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        is_safe(data) (bool): Check whether is safe.

    Example:
        >>> from utilities.security.safe_object import SafeObjectUtility
        >>> from inspect import signature
        >>> 'data' in signature(SafeObjectUtility.is_safe).parameters
        True
    """

    @staticmethod
    def is_safe(data: Any) -> bool:
        """Check whether is safe.

        Args:
            data (Any): Input data for this operation.

        Returns:
            bool: Whether the safe condition holds.

        Raises:
            None.
        """
        waiting = [data]
        while waiting:
            value = waiting.pop()
            if isinstance(value, dict):
                for name, item in value.items():
                    if isinstance(name, str) and name.startswith("__") and name.endswith("__"):
                        return False
                    if name == "constructor" and isinstance(item, dict) and "prototype" in item:
                        return False
                    waiting.append(item)
            elif isinstance(value, (list, tuple)):
                waiting.extend(value)
        return True

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "SafeObjectUtility"
