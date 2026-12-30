"""Define errors app exceptions types.

Import ApplicationError, BadInputException, UnauthorizedException from exceptions.app.errors.

Class:
    ApplicationError: Report a application failure.
    BadInputException: Report a bad input failure.
    UnauthorizedException: Report a unauthorized failure.
    ForbiddenException: Report a forbidden failure.
    NotFoundException: Report a not found failure.
    ConflictException: Report a conflict failure.
    PayloadTooLargeException: Report a payload too large failure.
    UnprocessableEntityException: Report a unprocessable entity failure.
    TooManyRequestsException: Report a too many requests failure.
    ServiceUnavailableException: Report a service unavailable failure.
    BadGatewayException: Report a bad gateway failure.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.app.errors import ApplicationError
    >>> from inspect import signature
    >>> 'message' in signature(ApplicationError).parameters
    True
"""

from constants.exception import ExceptionKey
from exceptions.app.abstraction import IAppException


class ApplicationError(IAppException):
    """Report a application failure.

    Attributes:
        key (str): Lookup key for the requested entry.
        message (str): Message associated with the operation.
        code (Any): Machine-readable code.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import ApplicationError
        >>> from inspect import signature
        >>> 'message' in signature(ApplicationError).parameters
        True
    """

    key: str = ExceptionKey.INTERNAL_SERVER_ERROR

    def __init__(self, message: str) -> None:
        """Initialize ApplicationError with message.

        Args:
            message (str): Message associated with the operation.

        Returns:
            None.

        Raises:
            None.
        """
        Exception.__init__(self, message)
        self.message = message
        self.code = self.key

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
        return type(self).__name__


class BadInputException(ApplicationError):
    """Report a bad input failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import BadInputException
        >>> BadInputException.__name__
        'BadInputException'
    """

    key = ExceptionKey.BAD_INPUT


class UnauthorizedException(ApplicationError):
    """Report a unauthorized failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import UnauthorizedException
        >>> UnauthorizedException.__name__
        'UnauthorizedException'
    """

    key = ExceptionKey.UNAUTHORIZED


class ForbiddenException(ApplicationError):
    """Report a forbidden failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import ForbiddenException
        >>> ForbiddenException.__name__
        'ForbiddenException'
    """

    key = ExceptionKey.FORBIDDEN


class NotFoundException(ApplicationError):
    """Report a not found failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import NotFoundException
        >>> NotFoundException.__name__
        'NotFoundException'
    """

    key = ExceptionKey.NOT_FOUND


class ConflictException(ApplicationError):
    """Report a conflict failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import ConflictException
        >>> ConflictException.__name__
        'ConflictException'
    """

    key = ExceptionKey.CONFLICT


class PayloadTooLargeException(ApplicationError):
    """Report a payload too large failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import PayloadTooLargeException
        >>> PayloadTooLargeException.__name__
        'PayloadTooLargeException'
    """

    key = ExceptionKey.PAYLOAD_TOO_LARGE


class UnprocessableEntityException(ApplicationError):
    """Report a unprocessable entity failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import UnprocessableEntityException
        >>> UnprocessableEntityException.__name__
        'UnprocessableEntityException'
    """

    key = ExceptionKey.UNPROCESSABLE_ENTITY


class TooManyRequestsException(ApplicationError):
    """Report a too many requests failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import TooManyRequestsException
        >>> TooManyRequestsException.__name__
        'TooManyRequestsException'
    """

    key = ExceptionKey.TOO_MANY_REQUESTS


class ServiceUnavailableException(ApplicationError):
    """Report a service unavailable failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import ServiceUnavailableException
        >>> ServiceUnavailableException.__name__
        'ServiceUnavailableException'
    """

    key = ExceptionKey.SERVICE_UNAVAILABLE


class BadGatewayException(ApplicationError):
    """Report a bad gateway failure.

    Attributes:
        key (Any): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from exceptions.app.errors import BadGatewayException
        >>> BadGatewayException.__name__
        'BadGatewayException'
    """

    key = ExceptionKey.BAD_GATEWAY
