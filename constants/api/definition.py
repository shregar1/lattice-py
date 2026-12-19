from constants.api.abstraction import IAPIConstant


class APIDefinition(IAPIConstant):
    # One entry for each API. Use it on a controller with @api(APIDefinition.DOCUMENT_UPLOAD).
    # DOCUMENT_UPLOAD: Final[APIDTO] = APIDTO(
    #     method=HTTPMethod.POST,
    #     path=APIEndpoint.DOCUMENT_UPLOAD,
    #     summary=APISummary.DOCUMENT_UPLOAD,
    #     tags=[APITag.DOCUMENT],
    #     response_model=UploadDocumentResponseDTO,
    #     status_code=HTTPStatus.CREATED,
    #     deprecated=False,
    #     responses=APIResponses.ERRORS,
    #     response_class=JSONResponse,
    #     operation_id="document_upload",
    #     openapi_extra={},
    #     user_types=[UserType.ADMIN],
    #     size=APISize.DOCUMENT_UPLOAD,
    #     whitelist=WhitelistConditionDTO(tenant_ids=["tenant-urn"], ips=["10.0.0.0/8"]),
    # )

    @property
    def entity(self) -> str:
        return "APIDefinition"
