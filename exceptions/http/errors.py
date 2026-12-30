"""Define errors http exceptions types.

Import HTTPException, BadInputException, UnauthorizedException from exceptions.http.errors.

Class:
    HTTPException: Report a HTTP failure.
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
    >>> from exceptions.http.errors import HTTPException
    >>> from inspect import signature
    >>> 'message' in signature(HTTPException).parameters
    True
"""

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from exceptions.http.abstraction import IHTTPException


class HTTPException(IHTTPException):
    """Report a HTTP failure.

    Attributes:
        key (str): Lookup key for the requested entry.
        http_status (int): Http status.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import HTTPException
        >>> from inspect import signature
        >>> 'message' in signature(HTTPException).parameters
        True
    """

    key: str = ExceptionKey.INTERNAL_SERVER_ERROR
    http_status: int = HTTPStatus.INTERNAL_SERVER_ERROR

    def __init__(self, message: str) -> None:
        """Initialize HTTPException with message.

        Args:
            message (str): Message associated with the operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(message, key=self.key, code=self.key, status_code=self.http_status)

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


class BadInputException(HTTPException):
    """Report a bad input failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import BadInputException
        >>> BadInputException.__name__
        'BadInputException'
    """

    key = ExceptionKey.BAD_INPUT
    http_status = HTTPStatus.BAD_REQUEST


class UnauthorizedException(HTTPException):
    """Report a unauthorized failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import UnauthorizedException
        >>> UnauthorizedException.__name__
        'UnauthorizedException'
    """

    key = ExceptionKey.UNAUTHORIZED
    http_status = HTTPStatus.UNAUTHORIZED


class ForbiddenException(HTTPException):
    """Report a forbidden failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import ForbiddenException
        >>> ForbiddenException.__name__
        'ForbiddenException'
    """

    key = ExceptionKey.FORBIDDEN
    http_status = HTTPStatus.FORBIDDEN


class NotFoundException(HTTPException):
    """Report a not found failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import NotFoundException
        >>> NotFoundException.__name__
        'NotFoundException'
    """

    key = ExceptionKey.NOT_FOUND
    http_status = HTTPStatus.NOT_FOUND


class ConflictException(HTTPException):
    """Report a conflict failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import ConflictException
        >>> ConflictException.__name__
        'ConflictException'
    """

    key = ExceptionKey.CONFLICT
    http_status = HTTPStatus.CONFLICT


class PayloadTooLargeException(HTTPException):
    """Report a payload too large failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import PayloadTooLargeException
        >>> PayloadTooLargeException.__name__
        'PayloadTooLargeException'
    """

    key = ExceptionKey.PAYLOAD_TOO_LARGE
    http_status = HTTPStatus.PAYLOAD_TOO_LARGE


class UnprocessableEntityException(HTTPException):
    """Report a unprocessable entity failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import UnprocessableEntityException
        >>> UnprocessableEntityException.__name__
        'UnprocessableEntityException'
    """

    key = ExceptionKey.UNPROCESSABLE_ENTITY
    http_status = HTTPStatus.UNPROCESSABLE_ENTITY


class TooManyRequestsException(HTTPException):
    """Report a too many requests failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import TooManyRequestsException
        >>> TooManyRequestsException.__name__
        'TooManyRequestsException'
    """

    key = ExceptionKey.TOO_MANY_REQUESTS
    http_status = HTTPStatus.TOO_MANY_REQUESTS


class ServiceUnavailableException(HTTPException):
    """Report a service unavailable failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import ServiceUnavailableException
        >>> ServiceUnavailableException.__name__
        'ServiceUnavailableException'
    """

    key = ExceptionKey.SERVICE_UNAVAILABLE
    http_status = HTTPStatus.SERVICE_UNAVAILABLE


class BadGatewayException(HTTPException):
    """Report a bad gateway failure.

    Attributes:
        key (Any): Lookup key for the requested entry.
        http_status (Any): Http status.

    Methods:
        None.

    Example:
        >>> from exceptions.http.errors import BadGatewayException
        >>> BadGatewayException.__name__
        'BadGatewayException'
    """

    key = ExceptionKey.BAD_GATEWAY
    http_status = HTTPStatus.BAD_GATEWAY
