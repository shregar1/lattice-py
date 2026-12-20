from typing import Any

from abstractions.exception import ExceptionLayer
from constants.layer.exception import HTTPException
from exceptions.http.errors import (
    BadGatewayException,
    BadInputException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    PayloadTooLargeException,
    TooManyRequestsException,
    UnauthorizedException,
    UnprocessableEntityException,
)
from factories.abstraction import IFactory


class ExceptionFactory(IFactory[ExceptionLayer]):
    def registry(self) -> dict[str, type[Any]]:
        return {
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
