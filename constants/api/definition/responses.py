from collections.abc import Callable
from typing import Any, Final

from constants.api.abstraction import IAPIConstant
from constants.api.action import APIAction
from constants.api.content_type import APIContentType
from constants.api.envelope import APIResponseField
from constants.api.message import APIMessage
from constants.api.response_key import APIResponseKey
from constants.api.status import APIStatus
from constants.api.tag import APITag
from constants.exception import ExceptionKey, ExceptionMessage
from constants.http import HTTPStatus
from dtos.response.abstraction import IResponseDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from utilities.faker import FakerUtility


class APIResponses(IAPIConstant):
    # The same examples on every start.
    FAKER: Final[FakerUtility] = FakerUtility(seed="api")

    # The class does not exist yet while its body runs, so the functions below take what they
    # need from it as defaults.

    @staticmethod
    def _answer(
        status: str,
        key: str,
        message: str,
        data: dict[str, Any],
        faker: FakerUtility = FAKER,
    ) -> dict[str, Any]:
        example = {
            APIResponseField.TRANSACTION_URN: faker.uuid(),
            APIResponseField.REFERENCE_URN: None,
            APIResponseField.STATUS: status,
            APIResponseField.RESPONSE_MESSAGE: message,
            APIResponseField.RESPONSE_KEY: key,
            APIResponseField.DATA: data,
            APIResponseField.ERRORS: [],
            APIResponseField.TIMESTAMP: faker.datetime_text(),
        }
        return {
            "description": message,
            "content": {APIContentType.APPLICATION_JSON: {"example": example}},
        }

    @staticmethod
    def _errors(answer: Callable[..., dict[str, Any]] = _answer) -> dict[int, dict[str, Any]]:
        return {
            status_code: answer(status=APIStatus.FAILED, key=key, message=message, data={})
            for status_code, key, message in (
                (HTTPStatus.BAD_REQUEST, ExceptionKey.BAD_INPUT, ExceptionMessage.BAD_INPUT),
                (HTTPStatus.UNAUTHORIZED, ExceptionKey.UNAUTHORIZED, ExceptionMessage.UNAUTHORIZED),
                (HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, ExceptionMessage.FORBIDDEN),
                (
                    HTTPStatus.PAYLOAD_TOO_LARGE,
                    ExceptionKey.PAYLOAD_TOO_LARGE,
                    ExceptionMessage.PAYLOAD_TOO_LARGE,
                ),
                (
                    HTTPStatus.TOO_MANY_REQUESTS,
                    ExceptionKey.TOO_MANY_REQUESTS,
                    ExceptionMessage.TOO_MANY_REQUESTS,
                ),
                (
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    ExceptionKey.INTERNAL_SERVER_ERROR,
                    ExceptionMessage.INTERNAL_SERVER_ERROR,
                ),
            )
        }

    # What any API can answer with, besides success.
    ERRORS: Final[dict[int, dict[str, Any]]] = _errors()

    @staticmethod
    def _responses(
        model: type[IResponseDTO],
        entity: str,
        action_type: str,
        response_message: str,
        status_code: int,
        is_public: bool = False,
        faker: FakerUtility = FAKER,
        errors: dict[int, dict[str, Any]] = ERRORS,
        answer: Callable[..., dict[str, Any]] = _answer,
    ) -> dict[int, dict[str, Any]]:
        key = APIResponseKey.ENTITY_ACTION.format(
            entity=entity,
            action_type=action_type.upper(),
            api_status=APIStatus.SUCCESS,
        )
        data = faker.populate(model=model).model_dump(by_alias=True, mode="json")
        # A public API never looks at who is calling.
        left_out = (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN) if is_public else ()
        return {
            status_code: answer(status=APIStatus.SUCCESS, key=key, message=response_message, data=data),
            **{status: error for status, error in errors.items() if status not in left_out},
        }

    # Every answer of each API by status, under its name in APIDefinition.

    # document
    DOCUMENT_UPLOAD: Final[dict[int, dict[str, Any]]] = _responses(
        model=UploadDocumentResponseDTO,
        entity=APITag.DOCUMENT,
        action_type=APIAction.UPLOAD,
        response_message=APIMessage.DOCUMENT_UPLOADED,
        status_code=HTTPStatus.CREATED,
    )

    @property
    def entity(self) -> str:
        return "APIResponses"
