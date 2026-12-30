"""Define upload journey behavior for IJourney.

Import UploadJourney from scripts.simulation.journeys.upload.

Class:
    UploadJourney: Define upload journey behavior for IJourney.

Method:
    None.

Var:
    None.

Example:
    >>> from scripts.simulation.journeys.upload import UploadJourney
    >>> callable(UploadJourney.cases)
    True
"""

from constants.api.definition import APIDefinition
from dependencies.dto import dto_type
from dtos.simulation import CaseDTO
from scripts.simulation.journeys.abstraction import IJourney


class UploadJourney(IJourney):
    """Define upload journey behavior for IJourney.

    Attributes:
        name (str): Name that identifies the requested item.

    Methods:
        cases() (tuple[CaseDTO, ...]): Return cases for UploadJourney.

    Example:
        >>> from scripts.simulation.journeys.upload import UploadJourney
        >>> callable(UploadJourney.cases)
        True
    """

    name = "Upload a document"

    def cases(self) -> tuple[CaseDTO, ...]:
        """Return cases for UploadJourney.

        Args:
            None.

        Returns:
            tuple[CaseDTO, ...]: Cases result for UploadJourney.

        Raises:
            None.
        """
        urn = "c03b1753-25d5-44e0-b4b4-fc17caecc753"
        upload = {
            "api": APIDefinition.DOCUMENT_UPLOAD,
            "path_params": {"urn": urn},
            "files": {"file": ("example.txt", b"hello", "text/plain")},
        }
        headers = {"Authorization": "Bearer {admin_token}"}
        return (
            dto_type(CaseDTO)(name="requires sign-in", status=401, **upload),
            dto_type(CaseDTO)(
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
            dto_type(CaseDTO)(name="refuses duplicates", headers=headers, status=409, **upload),
        )
