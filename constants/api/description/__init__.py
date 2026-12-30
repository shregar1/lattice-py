"""Expose the public interface of constants.api.description.

Import shared names from constants.api.description and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.api.description.
    document.py: Define the supported values for document description.

Example:
    >>> from constants.api.description import IDescriptionAPIConstant
    >>> IDescriptionAPIConstant is not None
    True
"""

from constants.api.description.abstraction import IDescriptionAPIConstant
from constants.api.description.document import DocumentDescription


class APIDescription(DocumentDescription):
    """Define the supported values for API description.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.description import APIDescription
        >>> APIDescription.__name__
        'APIDescription'
    """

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
        return "APIDescription"


__all__ = ["IDescriptionAPIConstant"]
