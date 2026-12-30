"""Create fresh exceptions for each failure.

Import ExceptionFactory, E from factories.exception. Resolve registered implementations through the corresponding dependency.

Class:
    ExceptionFactory: Create fresh exceptions for each failure.

Method:
    None.

Var:
    E (TypeVar): Named value for e.

Example:
    >>> from factories.exception import ExceptionFactory
    >>> callable(ExceptionFactory.registry)
    True
"""

from typing import Any, TypeVar

from abstractions.exception import ExceptionLayer
from constants.layer.exception import HTTPException
from exceptions import app as domain
from exceptions.http.errors import (
    BadGatewayException,
    BadInputException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    PayloadTooLargeException,
    ServiceUnavailableException,
    TooManyRequestsException,
    UnauthorizedException,
    UnprocessableEntityException,
)
from factories.abstraction import IFactory


E = TypeVar("E", bound=ExceptionLayer)


class ExceptionFactory(IFactory[ExceptionLayer]):
    """Create fresh exceptions for each failure.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to exception implementations.
        create(error, *args, **kwargs) (E): Create exception factory.
        translate(error) (ExceptionLayer): Translate exception factory.

    Example:
        >>> from factories.exception import ExceptionFactory
        >>> callable(ExceptionFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to exception implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            HTTPException.SERVICE_UNAVAILABLE: ServiceUnavailableException,
            HTTPException.BAD_GATEWAY: BadGatewayException,
            HTTPException.BAD_INPUT: BadInputException,
            HTTPException.CONFLICT: ConflictException,
            HTTPException.FORBIDDEN: ForbiddenException,
            HTTPException.NOT_FOUND: NotFoundException,
            HTTPException.PAYLOAD_TOO_LARGE: PayloadTooLargeException,
            HTTPException.TOO_MANY_REQUESTS: TooManyRequestsException,
            HTTPException.UNAUTHORIZED: UnauthorizedException,
            HTTPException.UNPROCESSABLE_ENTITY: UnprocessableEntityException,
        }

    @staticmethod
    def create(error: type[E], *args: Any, **kwargs: Any) -> E:
        """Create exception factory.

        Args:
            error (type[E]): Failure to report or translate.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            E: Create result for ExceptionFactory.

        Raises:
            TypeError: Expected an application or HTTP exception.
        """
        if not issubclass(error, ExceptionLayer):
            raise TypeError("Expected an application or HTTP exception")
        return error(*args, **kwargs)

    def translate(self, error: domain.ApplicationError) -> ExceptionLayer:
        """Translate exception factory.

        Args:
            error (domain.ApplicationError): Failure to report or translate.

        Returns:
            ExceptionLayer: Translate result for ExceptionFactory.

        Raises:
            None.
        """
        mapping = {
            domain.BadInputException: HTTPException.BAD_INPUT,
            domain.UnauthorizedException: HTTPException.UNAUTHORIZED,
            domain.ForbiddenException: HTTPException.FORBIDDEN,
            domain.NotFoundException: HTTPException.NOT_FOUND,
            domain.ConflictException: HTTPException.CONFLICT,
            domain.PayloadTooLargeException: HTTPException.PAYLOAD_TOO_LARGE,
            domain.UnprocessableEntityException: HTTPException.UNPROCESSABLE_ENTITY,
            domain.TooManyRequestsException: HTTPException.TOO_MANY_REQUESTS,
            domain.ServiceUnavailableException: HTTPException.SERVICE_UNAVAILABLE,
            domain.BadGatewayException: HTTPException.BAD_GATEWAY,
        }
        for kind, key in mapping.items():
            if isinstance(error, kind):
                result = self.get_instance(key, error.message)
                result.key = result.code = error.key
                return result
        from exceptions.http.errors import HTTPException as InternalError

        return self.create(InternalError, "Internal server error")
