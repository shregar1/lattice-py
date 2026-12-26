from abc import abstractmethod
from typing import Any

from utilities.abstraction import IUtility


class IStorageUtility(IUtility):
    @abstractmethod
    async def upload_bytes(
        self,
        key: str,
        data: bytes,
        content_type: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        pass

    @abstractmethod
    async def upload_file(
        self,
        key: str,
        file_path: str,
        content_type: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        pass

    @abstractmethod
    async def download_bytes(self, key: str) -> bytes:
        pass

    @abstractmethod
    async def download_file(self, key: str, file_path: str) -> str:
        pass

    @abstractmethod
    async def delete_object(self, key: str) -> bool:
        pass

    @abstractmethod
    async def object_exists(self, key: str) -> bool:
        pass

    @abstractmethod
    async def list_objects(
        self,
        prefix: str = "",
        max_keys: int | None = None,
    ) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    def public_url(self, key: str) -> str | None:
        pass

    @abstractmethod
    async def generate_presigned_download_url(
        self,
        key: str,
        expires_in: int | None = None,
    ) -> str:
        pass

    @abstractmethod
    async def generate_presigned_upload_url(
        self,
        key: str,
        content_type: str | None = None,
        expires_in: int | None = None,
    ) -> str:
        pass
