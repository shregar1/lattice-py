from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


class FileField(IField):
    RULES: ClassVar[dict[str, Any]] = {"description": "Uploaded file"}
