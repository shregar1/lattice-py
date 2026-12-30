from constants.api.definition import APIDefinition
from dtos.simulation import CaseDTO
from scripts.simulation.journeys.abstraction import IJourney


class UploadJourney(IJourney):
    name = "Upload a document"

    def cases(self) -> tuple[CaseDTO, ...]:
        urn = "c03b1753-25d5-44e0-b4b4-fc17caecc753"
        upload = {
            "api": APIDefinition.DOCUMENT_UPLOAD,
            "path_params": {"urn": urn},
            "files": {"file": ("example.txt", b"hello", "text/plain")},
        }
        headers = {"Authorization": "Bearer {admin_token}"}
        return (
            CaseDTO(name="requires sign-in", status=401, **upload),
            CaseDTO(
                name="saves metadata",
                headers=headers,
                expect={
                    "status": "SUCCESS",
                    "data.urn": urn,
                    "data.file_name": "example.txt",
                    "data.size_bytes": 5,
                },
                **upload,
            ),
            CaseDTO(name="refuses duplicates", headers=headers, status=409, **upload),
        )
