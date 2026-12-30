"""Define s3 storage utilities types.

Import StorageListingError, S3StorageUtility from utilities.storage.s3.

Class:
    StorageListingError: Report a storage listing failure.
    S3StorageUtility: Provide reusable S3 storage operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.storage.s3 import StorageListingError
    >>> StorageListingError.__name__
    'StorageListingError'
"""

import asyncio
import hashlib
import mimetypes
from contextlib import closing
from pathlib import Path
from threading import Lock
from typing import Any

from dependencies.exception import ExceptionDependency
from exceptions.app import BadGatewayException
from utilities.blocking_io import run_blocking
from utilities.env import first_env
from utilities.metrics import increment
from utilities.storage.abstraction import IStorageUtility


class StorageListingError(BadGatewayException):
    """Report a storage listing failure.

    Attributes:
        key (str): Lookup key for the requested entry.

    Methods:
        None.

    Example:
        >>> from utilities.storage.s3 import StorageListingError
        >>> StorageListingError.__name__
        'StorageListingError'
    """

    key = "STORAGE_LIST_FAILED"


class S3StorageUtility(IStorageUtility):
    """Provide reusable S3 storage operations.

    Attributes:
        provider (str): Provider.
        endpoint_url (bool): Endpoint url.
        access_key_id (bool): Identifier for the access key.
        secret_access_key (bool): Secret access key.
        bucket (bool): Object storage bucket.
        region (bool): Region.
        public_base_url (bool): Public base url.
        default_expires_in (int): Default expires in.
        entity (str): Name used to identify the component within its layer.

    Methods:
        is_configured() (bool): Check whether is configured.
        ready() (bool): Return ready for S3StorageUtility.
        close() (None): Close S3 storage utility.
        upload_bytes(key, data, content_type=None, bucket=None, extra_args=None, **kwargs) (dict[str, Any]): Upload bytes.
        upload_file(key, file_path, content_type=None, bucket=None, extra_args=None, **kwargs) (dict[str, Any]): Upload file.
        upload_fileobj(key, fileobj, content_type=None, bucket=None, extra_args=None, **kwargs) (dict[str, Any]): Upload fileobj.
        download_bytes(key, bucket=None) (bytes): Download bytes.
        object_sha256(key) (str): Stream the stored bytes without buffering another entire document in memory.
        download_file(key, file_path, bucket=None) (str): Download file.
        delete_object(key, bucket=None) (bool): Delete object.
        object_exists(key, bucket=None) (bool): Return object exists for S3StorageUtility.
        list_objects(prefix='', max_keys=None, bucket=None) (list[dict[str, Any]]): List all pages, or at most max_keys objects across the whole listing.
        public_url(key, bucket=None) (str | None): Return public url for S3StorageUtility.
        generate_presigned_download_url(key, expires_in=None, bucket=None) (str): Generate presigned download url.
        generate_presigned_upload_url(key, content_type=None, expires_in=None, bucket=None) (str): Generate presigned upload url.
        generate_presigned_post(key, content_type=None, expires_in=None, bucket=None, max_file_size=None) (dict[str, Any]): Generate presigned post.
        build_key(*parts) (str): Build key.

    Example:
        >>> from utilities.storage.s3 import S3StorageUtility
        >>> callable(S3StorageUtility.is_configured)
        True
    """

    provider: str = "s3"

    def __init__(
        self,
        endpoint_url: str | None = None,
        access_key_id: str | None = None,
        secret_access_key: str | None = None,
        bucket: str | None = None,
        region: str | None = None,
        public_base_url: str | None = None,
        default_expires_in: int | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize S3StorageUtility.

        Args:
            endpoint_url (str | None): Endpoint url.
            access_key_id (str | None): Identifier for the access key.
            secret_access_key (str | None): Secret access key.
            bucket (str | None): Object storage bucket.
            region (str | None): Region.
            public_base_url (str | None): Public base url.
            default_expires_in (int | None): Default expires in.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.endpoint_url = endpoint_url or first_env("STORAGE_ENDPOINT_URL", "R2_ENDPOINT_URL")
        self.access_key_id = access_key_id or first_env("STORAGE_ACCESS_KEY_ID", "R2_ACCESS_KEY_ID")
        self.secret_access_key = secret_access_key or first_env(
            "STORAGE_SECRET_ACCESS_KEY", "R2_SECRET_ACCESS_KEY"
        )
        self.bucket = bucket or first_env("STORAGE_BUCKET", "R2_BUCKET")
        self.region = region or first_env(
            "STORAGE_REGION",
            "R2_REGION",
            "AWS_REGION",
            "AWS_DEFAULT_REGION",
            default="auto" if self.endpoint_url else None,
        )
        self.public_base_url = public_base_url or first_env("STORAGE_PUBLIC_BASE_URL", "R2_PUBLIC_BASE_URL")
        self.default_expires_in = int(
            default_expires_in or first_env("STORAGE_DEFAULT_EXPIRES_IN", default="3600")
        )
        self._client: Any = None
        self._client_lock = Lock()
        self._probe: asyncio.Task[bool] | None = None

    def is_configured(self) -> bool:
        # With no explicit keys, boto3 can use the AWS credential chain, including an IAM role.
        """Check whether is configured.

        Args:
            None.

        Returns:
            bool: Whether the configured condition holds.

        Raises:
            None.
        """
        return bool(self.bucket and self.bucket.strip()) and bool(self.access_key_id) == bool(
            self.secret_access_key
        )

    def _require_configured(self) -> None:
        """Require configured.

        Args:
            None.

        Returns:
            None.

        Raises:
            RuntimeError: Set STORAGE_BUCKET and either both storage keys or neither.
        """
        if not self.is_configured():
            raise RuntimeError("Set STORAGE_BUCKET and either both storage keys or neither")

    def _get_client(self) -> Any:
        """Get client.

        Args:
            None.

        Returns:
            Any: Get client result for S3StorageUtility.

        Raises:
            RuntimeError: Boto3 is required for S3StorageUtility; add it with `pip install boto3`.
        """
        with self._client_lock:
            if self._client is not None:
                return self._client
            self._require_configured()
            try:
                import boto3

                from botocore.config import Config
            except ImportError as exc:
                raise RuntimeError(
                    "boto3 is required for S3StorageUtility; add it with `pip install boto3`"
                ) from exc
            options: dict[str, Any] = {
                "config": Config(
                    connect_timeout=1,
                    read_timeout=10,
                    retries={"mode": "standard", "total_max_attempts": 2},
                    # Keep the validated storage identity independent of SDK endpoint overrides.
                    ignore_configured_endpoint_urls=True,
                )
            }
            if self.endpoint_url:
                options["endpoint_url"] = self.endpoint_url
            if self.region:
                options["region_name"] = self.region
            if self.access_key_id:
                options.update(
                    aws_access_key_id=self.access_key_id, aws_secret_access_key=self.secret_access_key
                )
            self._client = boto3.client("s3", **options)
            return self._client

    async def ready(self) -> bool:
        """Return ready for S3StorageUtility.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        if not self.is_configured():
            return False
        # Probe callers have short deadlines. Keep one underlying SDK call even
        # after a waiter times out, otherwise orphaned worker threads accumulate.
        if self._probe is None or self._probe.done():
            self._probe = asyncio.create_task(self._head_bucket())
        return await asyncio.shield(self._probe)

    async def _head_bucket(self) -> bool:
        """Return head bucket for S3StorageUtility.

        Args:
            None.

        Returns:
            bool: Whether the head bucket check succeeds.

        Raises:
            None.
        """
        try:
            await run_blocking(lambda: self._get_client().head_bucket(Bucket=self.bucket))
        except Exception as exc:  # noqa: BLE001 - an unexpected probe error is also unavailable
            increment("storage_probe_failures")
            self.logger.warning(f"Storage readiness check failed: {type(exc).__name__}")
            return False
        return True

    async def close(self) -> None:
        """Close S3 storage utility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self._probe is not None:
            await asyncio.shield(self._probe)
            self._probe = None

        def _close() -> None:
            """Close s3.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            with self._client_lock:
                client, self._client = self._client, None
            if client is not None:
                client.close()

        await run_blocking(_close)

    def _resolve_bucket(self, bucket: str | None) -> str:
        """Resolve bucket.

        Args:
            bucket (str | None): Object storage bucket.

        Returns:
            str: Resolved returned to the caller.

        Raises:
            ValueError: No bucket provided and STORAGE_BUCKET is not set.
        """
        resolved = bucket or self.bucket
        if not resolved:
            raise ValueError("No bucket provided and STORAGE_BUCKET is not set")
        return resolved

    @staticmethod
    def _normalize_key(key: str) -> str:
        """Normalize key.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str: Normalize key result for S3StorageUtility.

        Raises:
            ValueError: Object key must be a non-empty string.
        """
        if not key or not key.lstrip("/").strip():
            raise ValueError("Object key must be a non-empty string")
        return key.lstrip("/")

    @staticmethod
    def _guess_content_type(key: str, file_path: str | None = None) -> str:
        """Return guess content type for S3StorageUtility.

        Args:
            key (str): Lookup key for the requested entry.
            file_path (str | None): File path.

        Returns:
            str: Guess content type result for S3StorageUtility.

        Raises:
            None.
        """
        for candidate in (file_path, key):
            if candidate:
                guessed, _ = mimetypes.guess_type(candidate)
                if guessed:
                    return guessed
        return "application/octet-stream"

    async def upload_bytes(
        self,
        key: str,
        data: bytes,
        content_type: str | None = None,
        bucket: str | None = None,
        extra_args: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Upload bytes.

        Args:
            key (str): Lookup key for the requested entry.
            data (bytes): Input data for this operation.
            content_type (str | None): Media type of the payload.
            bucket (str | None): Object storage bucket.
            extra_args (dict[str, Any] | None): Extra args.
            kwargs (Any): Additional keyword arguments.

        Returns:
            dict[str, Any]: Upload bytes result for S3StorageUtility.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        payload: dict[str, Any] = {
            "ContentType": content_type or self._guess_content_type(norm_key),
            **(extra_args or {}),
        }

        def _put() -> dict[str, Any]:
            """Return put.

            Args:
                None.

            Returns:
                dict[str, Any]: Put result.

            Raises:
                None.
            """
            return self._get_client().put_object(Bucket=resolved_bucket, Key=norm_key, Body=data, **payload)

        try:
            response = await run_blocking(_put)
            return {
                "key": norm_key,
                "bucket": resolved_bucket,
                "etag": (response.get("ETag") or "").strip('"'),
                "public_url": self.public_url(norm_key, bucket=resolved_bucket),
            }
        except Exception as exc:
            self.logger.error("Storage upload failed", key=norm_key, error=type(exc).__name__)
            raise

    async def upload_file(
        self,
        key: str,
        file_path: str,
        content_type: str | None = None,
        bucket: str | None = None,
        extra_args: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Upload file.

        Args:
            key (str): Lookup key for the requested entry.
            file_path (str): File path.
            content_type (str | None): Media type of the payload.
            bucket (str | None): Object storage bucket.
            extra_args (dict[str, Any] | None): Extra args.
            kwargs (Any): Additional keyword arguments.

        Returns:
            dict[str, Any]: Upload file result for S3StorageUtility.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        payload: dict[str, Any] = {
            "ContentType": content_type or self._guess_content_type(norm_key, file_path),
            **(extra_args or {}),
        }

        def _upload() -> None:
            """Upload s3.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            self._get_client().upload_file(
                Filename=file_path,
                Bucket=resolved_bucket,
                Key=norm_key,
                ExtraArgs=payload,
            )

        try:
            await run_blocking(_upload)
            return {
                "key": norm_key,
                "bucket": resolved_bucket,
                "public_url": self.public_url(norm_key, bucket=resolved_bucket),
            }
        except Exception as exc:
            self.logger.error(
                "Storage file upload failed", key=norm_key, file_path=file_path, error=type(exc).__name__
            )
            raise

    async def upload_fileobj(
        self,
        key: str,
        fileobj: Any,
        content_type: str | None = None,
        bucket: str | None = None,
        extra_args: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Upload fileobj.

        Args:
            key (str): Lookup key for the requested entry.
            fileobj (Any): Fileobj.
            content_type (str | None): Media type of the payload.
            bucket (str | None): Object storage bucket.
            extra_args (dict[str, Any] | None): Extra args.
            kwargs (Any): Additional keyword arguments.

        Returns:
            dict[str, Any]: Upload fileobj result for S3StorageUtility.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        payload: dict[str, Any] = {
            "ContentType": content_type or self._guess_content_type(norm_key),
            **(extra_args or {}),
        }

        def _upload() -> None:
            """Upload s3.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            self._get_client().upload_fileobj(
                Fileobj=fileobj,
                Bucket=resolved_bucket,
                Key=norm_key,
                ExtraArgs=payload,
            )

        try:
            await run_blocking(_upload)
            return {
                "key": norm_key,
                "bucket": resolved_bucket,
                "public_url": self.public_url(norm_key, bucket=resolved_bucket),
            }
        except Exception as exc:
            self.logger.error("Storage fileobj upload failed", key=norm_key, error=type(exc).__name__)
            raise

    async def download_bytes(
        self,
        key: str,
        bucket: str | None = None,
    ) -> bytes:
        """Download bytes.

        Args:
            key (str): Lookup key for the requested entry.
            bucket (str | None): Object storage bucket.

        Returns:
            bytes: Download bytes result for S3StorageUtility.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)

        def _get() -> bytes:
            """Get s3.

            Args:
                None.

            Returns:
                bytes: Get result.

            Raises:
                None.
            """
            response = self._get_client().get_object(Bucket=resolved_bucket, Key=norm_key)
            body = response["Body"]
            try:
                return body.read()
            finally:
                body.close()

        try:
            return await run_blocking(_get)
        except Exception as exc:
            self.logger.error("Storage download failed", key=norm_key, error=type(exc).__name__)
            raise

    async def object_sha256(self, key: str) -> str:
        """Stream the stored bytes without buffering another entire document in memory.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str: Object sha256 result for S3StorageUtility.

        Raises:
            None.
        """
        bucket = self._resolve_bucket(None)
        key = self._normalize_key(key)

        def checksum() -> str:
            """Return checksum.

            Args:
                None.

            Returns:
                str: Checksum result.

            Raises:
                None.
            """
            response = self._get_client().get_object(Bucket=bucket, Key=key)
            with closing(response["Body"]) as body:
                digest = hashlib.sha256()
                while chunk := body.read(1024 * 1024):
                    digest.update(chunk)
                return digest.hexdigest()

        return await run_blocking(checksum)

    async def download_file(
        self,
        key: str,
        file_path: str,
        bucket: str | None = None,
    ) -> str:
        """Download file.

        Args:
            key (str): Lookup key for the requested entry.
            file_path (str): File path.
            bucket (str | None): Object storage bucket.

        Returns:
            str: File path returned to the caller.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        def _download() -> None:
            """Download s3.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            self._get_client().download_file(Bucket=resolved_bucket, Key=norm_key, Filename=file_path)

        try:
            await run_blocking(_download)
            return file_path
        except Exception as exc:
            self.logger.error(
                "Storage file download failed", key=norm_key, file_path=file_path, error=type(exc).__name__
            )
            raise

    async def delete_object(
        self,
        key: str,
        bucket: str | None = None,
    ) -> bool:
        """Delete object.

        Args:
            key (str): Lookup key for the requested entry.
            bucket (str | None): Object storage bucket.

        Returns:
            bool: Whether the delete object check succeeds.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)

        def _delete() -> dict[str, Any]:
            """Delete s3.

            Args:
                None.

            Returns:
                dict[str, Any]: Delete result.

            Raises:
                None.
            """
            return self._get_client().delete_object(Bucket=resolved_bucket, Key=norm_key)

        try:
            await run_blocking(_delete)
            return True
        except Exception as exc:
            self.logger.error("Storage delete failed", key=norm_key, error=type(exc).__name__)
            raise

    async def object_exists(
        self,
        key: str,
        bucket: str | None = None,
    ) -> bool:
        """Return object exists for S3StorageUtility.

        Args:
            key (str): Lookup key for the requested entry.
            bucket (str | None): Object storage bucket.

        Returns:
            bool: Whether the object exists check succeeds.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)

        def _head() -> bool:
            """Return head.

            Args:
                None.

            Returns:
                bool: Whether the head check succeeds.

            Raises:
                None.
            """
            client = self._get_client()
            from botocore.exceptions import ClientError

            try:
                client.head_object(Bucket=resolved_bucket, Key=norm_key)
                return True
            except ClientError as exc:
                status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
                if status == 404 or exc.response.get("Error", {}).get("Code") == "404":
                    return False
                raise

        return await run_blocking(_head)

    async def list_objects(
        self,
        prefix: str = "",
        max_keys: int | None = None,
        bucket: str | None = None,
    ) -> list[dict[str, Any]]:
        """List all pages, or at most max_keys objects across the whole listing.

        Args:
            prefix (str): Prefix.
            max_keys (int | None): Max keys.
            bucket (str | None): Object storage bucket.

        Returns:
            list[dict[str, Any]]: List objects result for S3StorageUtility.

        Raises:
            ValueError: Max_keys cannot be negative.
            StorageListingError: Storage listing failed.
        """
        resolved_bucket = self._resolve_bucket(bucket)
        if max_keys is not None and max_keys < 0:
            raise ValueError("max_keys cannot be negative")

        def _list() -> list[dict[str, Any]]:
            """List s3.

            Args:
                None.

            Returns:
                list[dict[str, Any]]: List result.

            Raises:
                StorageListingError: Invalid S3 object listing. Invalid S3 continuation token.
            """
            items: list[dict[str, Any]] = []
            seen: set[str] = set()
            params: dict[str, Any] = {"Bucket": resolved_bucket, "Prefix": prefix}
            while max_keys is None or len(items) < max_keys:
                params["MaxKeys"] = 1000 if max_keys is None else min(1000, max_keys - len(items))
                page = self._get_client().list_objects_v2(**params)
                if (
                    not isinstance(page, dict)
                    or "Error" in page
                    or not isinstance(page.get("Contents", []), list)
                ):
                    raise ExceptionDependency.create(StorageListingError, "Invalid S3 object listing")
                for item in page.get("Contents", []):
                    items.append(
                        {
                            "key": item["Key"],
                            "size": item.get("Size", 0),
                            "last_modified": item.get("LastModified"),
                            "etag": (item.get("ETag") or "").strip('"'),
                        }
                    )
                    if len(items) == max_keys:
                        return items
                if not page.get("IsTruncated"):
                    break
                token = page.get("NextContinuationToken")
                if not isinstance(token, str) or not token or token in seen:
                    raise ExceptionDependency.create(StorageListingError, "Invalid S3 continuation token")
                seen.add(token)
                params["ContinuationToken"] = token
            return items

        try:
            return await run_blocking(_list)
        except StorageListingError:
            raise
        except Exception as exc:
            raise ExceptionDependency.create(StorageListingError, "Storage listing failed") from exc

    def public_url(self, key: str, bucket: str | None = None) -> str | None:
        """Return public url for S3StorageUtility.

        Args:
            key (str): Lookup key for the requested entry.
            bucket (str | None): Object storage bucket.

        Returns:
            str | None: Public url result for S3StorageUtility.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        if self.public_base_url:
            return f"{self.public_base_url.rstrip('/')}/{norm_key}"
        resolved_bucket = self._resolve_bucket(bucket)
        if not self.endpoint_url:
            return None
        return f"{self.endpoint_url.rstrip('/')}/{resolved_bucket}/{norm_key}"

    async def generate_presigned_download_url(
        self,
        key: str,
        expires_in: int | None = None,
        bucket: str | None = None,
    ) -> str:
        """Generate presigned download url.

        Args:
            key (str): Lookup key for the requested entry.
            expires_in (int | None): Lifetime of the credential in seconds.
            bucket (str | None): Object storage bucket.

        Returns:
            str: Presigned download url returned to the caller.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        ttl = expires_in or self.default_expires_in

        def _sign() -> str:
            """Sign s3.

            Args:
                None.

            Returns:
                str: Sign result.

            Raises:
                None.
            """
            return self._get_client().generate_presigned_url(
                "get_object",
                Params={"Bucket": resolved_bucket, "Key": norm_key},
                ExpiresIn=ttl,
            )

        return await run_blocking(_sign)

    async def generate_presigned_upload_url(
        self,
        key: str,
        content_type: str | None = None,
        expires_in: int | None = None,
        bucket: str | None = None,
    ) -> str:
        """Generate presigned upload url.

        Args:
            key (str): Lookup key for the requested entry.
            content_type (str | None): Media type of the payload.
            expires_in (int | None): Lifetime of the credential in seconds.
            bucket (str | None): Object storage bucket.

        Returns:
            str: Presigned upload url returned to the caller.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        ttl = expires_in or self.default_expires_in

        def _sign() -> str:
            """Sign s3.

            Args:
                None.

            Returns:
                str: Sign result.

            Raises:
                None.
            """
            params: dict[str, Any] = {"Bucket": resolved_bucket, "Key": norm_key}
            if content_type:
                params["ContentType"] = content_type
            return self._get_client().generate_presigned_url("put_object", Params=params, ExpiresIn=ttl)

        return await run_blocking(_sign)

    async def generate_presigned_post(
        self,
        key: str,
        content_type: str | None = None,
        expires_in: int | None = None,
        bucket: str | None = None,
        max_file_size: int | None = None,
    ) -> dict[str, Any]:
        """Generate presigned post.

        Args:
            key (str): Lookup key for the requested entry.
            content_type (str | None): Media type of the payload.
            expires_in (int | None): Lifetime of the credential in seconds.
            bucket (str | None): Object storage bucket.
            max_file_size (int | None): Max file size.

        Returns:
            dict[str, Any]: Presigned post returned to the caller.

        Raises:
            None.
        """
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        ttl = expires_in or self.default_expires_in
        fields: dict[str, Any] = {}
        conditions: list[Any] = []
        if content_type:
            fields["Content-Type"] = content_type
            conditions.append({"Content-Type": content_type})
        if max_file_size:
            conditions.append(["content-length-range", 1, max_file_size])

        def _sign() -> dict[str, Any]:
            """Sign s3.

            Args:
                None.

            Returns:
                dict[str, Any]: Sign result.

            Raises:
                None.
            """
            return self._get_client().generate_presigned_post(
                Bucket=resolved_bucket,
                Key=norm_key,
                Fields=fields or None,
                Conditions=conditions or None,
                ExpiresIn=ttl,
            )

        return await run_blocking(_sign)

    def build_key(self, *parts: str | int) -> str:
        """Build key.

        Args:
            parts (str | int): Parts.

        Returns:
            str: Build key result for S3StorageUtility.

        Raises:
            ValueError: At least one non-empty key part is required.
        """
        cleaned = [str(p).strip("/") for p in parts if str(p).strip("/")]
        if not cleaned:
            raise ValueError("At least one non-empty key part is required")
        return "/".join(cleaned)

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
