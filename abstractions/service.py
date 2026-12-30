"""Define service abstractions types.

Import ServiceLayer, RequestServiceLayer from abstractions.service.

Class:
    ServiceLayer: Common context shared by all services.
    RequestServiceLayer: Provide common behavior for the request service layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.service import ServiceLayer
    >>> ServiceLayer.__name__
    'ServiceLayer'
"""

from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer
from abstractions.dto import DTOLayer


class ServiceLayer(ILayer):
    """Common context shared by all services.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.service import ServiceLayer
        >>> ServiceLayer.__name__
        'ServiceLayer'
    """


class RequestServiceLayer(ServiceLayer, ABC):
    """Provide common behavior for the request service layer.

    Attributes:
        None.

    Methods:
        run(request) (DTOLayer): Run the request service layer operation.

    Example:
        >>> from abstractions.service import RequestServiceLayer
        >>> from inspect import signature
        >>> 'request' in signature(RequestServiceLayer.run).parameters
        True
    """

    @abstractmethod
    async def run(self, request: DTOLayer) -> DTOLayer:
        """Run the request service layer operation.

        Args:
            request (DTOLayer): Incoming request and its scoped state.

        Returns:
            DTOLayer: Outcome of the request service layer operation.

        Raises:
            None.
        """
