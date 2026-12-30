"""Define the common interface for utilities.storage.

Extend IStorageUtility when adding implementations to utilities.storage.

Class:
    IStorageUtility: Define the shared storage utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.storage.abstraction import IStorageUtility
    >>> from inspect import signature
    >>> 'key' in signature(IStorageUtility.upload_bytes).parameters
    True
"""

from abc import abstractmethod
from typing import Any

from utilities.abstraction import IUtility


class IStorageUtility(IUtility):
    """Define the shared storage utility contract.

    Attributes:
        None.

    Methods:
        upload_bytes(key, data, content_type=None, **kwargs) (dict[str, Any]): Upload bytes.
        upload_file(key, file_path, content_type=None, **kwargs) (dict[str, Any]): Upload file.
        download_bytes(key) (bytes): Download bytes.
        download_file(key, file_path) (str): Download file.
        delete_object(key) (bool): Delete object.
        object_exists(key) (bool): Return object exists for IStorageUtility.
        list_objects(prefix='', max_keys=None) (list[dict[str, Any]]): List objects.
        public_url(key) (str | None): Return public url for IStorageUtility.
        generate_presigned_download_url(key, expires_in=None) (str): Generate presigned download url.
        generate_presigned_upload_url(key, content_type=None, expires_in=None) (str): Generate presigned upload url.

    Example:
        >>> from utilities.storage.abstraction import IStorageUtility
        >>> from inspect import signature
        >>> 'key' in signature(IStorageUtility.upload_bytes).parameters
        True
    """

    @abstractmethod
    async def upload_bytes(
        self,
        key: str,
        data: bytes,
        content_type: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Upload bytes.

        Args:
            key (str): Lookup key for the requested entry.
            data (bytes): Input data for this operation.
            content_type (str | None): Media type of the payload.
            kwargs (Any): Additional keyword arguments.

        Returns:
            dict[str, Any]: Upload bytes result for IStorageUtility.

        Raises:
            None.
        """

    @abstractmethod
    async def upload_file(
        self,
        key: str,
        file_path: str,
        content_type: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Upload file.

        Args:
            key (str): Lookup key for the requested entry.
            file_path (str): File path.
            content_type (str | None): Media type of the payload.
            kwargs (Any): Additional keyword arguments.

        Returns:
            dict[str, Any]: Upload file result for IStorageUtility.

        Raises:
            None.
        """

    @abstractmethod
    async def download_bytes(self, key: str) -> bytes:
        """Download bytes.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            bytes: Download bytes result for IStorageUtility.

        Raises:
            None.
        """

    @abstractmethod
    async def download_file(self, key: str, file_path: str) -> str:
        """Download file.

        Args:
            key (str): Lookup key for the requested entry.
            file_path (str): File path.

        Returns:
            str: Download file result for IStorageUtility.

        Raises:
            None.
        """

    @abstractmethod
    async def delete_object(self, key: str) -> bool:
        """Delete object.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            bool: Whether the delete object check succeeds.

        Raises:
            None.
        """

    @abstractmethod
    async def object_exists(self, key: str) -> bool:
        """Return object exists for IStorageUtility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            bool: Whether the object exists check succeeds.

        Raises:
            None.
        """

    @abstractmethod
    async def list_objects(
        self,
        prefix: str = "",
        max_keys: int | None = None,
    ) -> list[dict[str, Any]]:
        """List objects.

        Args:
            prefix (str): Prefix.
            max_keys (int | None): Max keys.

        Returns:
            list[dict[str, Any]]: List objects result for IStorageUtility.

        Raises:
            None.
        """

    @abstractmethod
    def public_url(self, key: str) -> str | None:
        """Return public url for IStorageUtility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str | None: Public url result for IStorageUtility.

        Raises:
            None.
        """

    @abstractmethod
    async def generate_presigned_download_url(
        self,
        key: str,
        expires_in: int | None = None,
    ) -> str:
        """Generate presigned download url.

        Args:
            key (str): Lookup key for the requested entry.
            expires_in (int | None): Lifetime of the credential in seconds.

        Returns:
            str: Presigned download url returned to the caller.

        Raises:
            None.
        """

    @abstractmethod
    async def generate_presigned_upload_url(
        self,
        key: str,
        content_type: str | None = None,
        expires_in: int | None = None,
    ) -> str:
        """Generate presigned upload url.

        Args:
            key (str): Lookup key for the requested entry.
            content_type (str | None): Media type of the payload.
            expires_in (int | None): Lifetime of the credential in seconds.

        Returns:
            str: Presigned upload url returned to the caller.

        Raises:
            None.
        """
