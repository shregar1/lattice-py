"""Expose the public interface of constants.api.definition.

Import shared names from constants.api.definition and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.api.definition.
    document.py: Define the supported values for document API.
    metadata.py: Optional read contract shared by the API and MCP server.
    responses.py: Define the supported values for API responses.

Example:
    >>> from constants.api.definition import APIS
    >>> APIS is not None
    True
"""

from inspect import getmembers

from constants.api.definition.abstraction import IDefinitionAPIConstant
from constants.api.definition.document import DocumentAPI
from dependencies.dto import dto_type
from dtos.middleware.api import APIDTO
from dtos.middleware.api_definition import APIDefinitionDTO


class APIDefinition(DocumentAPI):
    """Declare the operations available to API controllers.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.definition import APIDefinition
        >>> APIDefinition.__name__
        'APIDefinition'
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
        return "APIDefinition"


APIS = dto_type(APIDefinitionDTO)(
    apis=tuple(item for _, item in getmembers(APIDefinition) if isinstance(item, APIDTO))
).apis

__all__ = ["APIS", "APIDefinition", "IDefinitionAPIConstant"]
