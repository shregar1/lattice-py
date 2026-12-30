import asyncio
import hashlib
import mimetypes
from contextlib import closing
from pathlib import Path
from threading import Lock
from typing import Any

from exceptions.http import BadGatewayException
from utilities.blocking_io import run_blocking
from utilities.env import first_env
from utilities.metrics import increment
from utilities.storage.abstraction import IStorageUtility


class StorageListingError(BadGatewayException):
    key = "STORAGE_LIST_FAILED"


class S3StorageUtility(IStorageUtility):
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
        return bool(self.bucket and self.bucket.strip()) and bool(self.access_key_id) == bool(
            self.secret_access_key
        )

    def _require_configured(self) -> None:
        if not self.is_configured():
            raise RuntimeError("Set STORAGE_BUCKET and either both storage keys or neither")

    def _get_client(self) -> Any:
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
        if not self.is_configured():
            return False
        # Probe callers have short deadlines. Keep one underlying SDK call even
        # after a waiter times out, otherwise orphaned worker threads accumulate.
        if self._probe is None or self._probe.done():
            self._probe = asyncio.create_task(self._head_bucket())
        return await asyncio.shield(self._probe)

    async def _head_bucket(self) -> bool:
        try:
            await run_blocking(lambda: self._get_client().head_bucket(Bucket=self.bucket))
        except Exception as exc:  # noqa: BLE001 - an unexpected probe error is also unavailable
            increment("storage_probe_failures")
            self.logger.warning(f"Storage readiness check failed: {type(exc).__name__}")
            return False
        return True

    async def close(self) -> None:
        if self._probe is not None:
            await asyncio.shield(self._probe)
            self._probe = None

        def _close() -> None:
            with self._client_lock:
                client, self._client = self._client, None
            if client is not None:
                client.close()

        await run_blocking(_close)

    def _resolve_bucket(self, bucket: str | None) -> str:
        resolved = bucket or self.bucket
        if not resolved:
            raise ValueError("No bucket provided and STORAGE_BUCKET is not set")
        return resolved

    @staticmethod
    def _normalize_key(key: str) -> str:
        if not key or not key.lstrip("/").strip():
            raise ValueError("Object key must be a non-empty string")
        return key.lstrip("/")

    @staticmethod
    def _guess_content_type(key: str, file_path: str | None = None) -> str:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        payload: dict[str, Any] = {
            "ContentType": content_type or self._guess_content_type(norm_key),
            **(extra_args or {}),
        }

        def _put() -> dict[str, Any]:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        payload: dict[str, Any] = {
            "ContentType": content_type or self._guess_content_type(norm_key, file_path),
            **(extra_args or {}),
        }

        def _upload() -> None:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        payload: dict[str, Any] = {
            "ContentType": content_type or self._guess_content_type(norm_key),
            **(extra_args or {}),
        }

        def _upload() -> None:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)

        def _get() -> bytes:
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
        """Stream the stored bytes without buffering another entire document in memory."""
        bucket = self._resolve_bucket(None)
        key = self._normalize_key(key)

        def checksum() -> str:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        def _download() -> None:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)

        def _delete() -> dict[str, Any]:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)

        def _head() -> bool:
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
        """List all pages, or at most max_keys objects across the whole listing."""
        resolved_bucket = self._resolve_bucket(bucket)
        if max_keys is not None and max_keys < 0:
            raise ValueError("max_keys cannot be negative")

        def _list() -> list[dict[str, Any]]:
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
                    raise StorageListingError("Invalid S3 object listing")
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
                    raise StorageListingError("Invalid S3 continuation token")
                seen.add(token)
                params["ContinuationToken"] = token
            return items

        try:
            return await run_blocking(_list)
        except StorageListingError:
            raise
        except Exception as exc:
            raise StorageListingError("Storage listing failed") from exc

    def public_url(self, key: str, bucket: str | None = None) -> str | None:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        ttl = expires_in or self.default_expires_in

        def _sign() -> str:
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
        norm_key = self._normalize_key(key)
        resolved_bucket = self._resolve_bucket(bucket)
        ttl = expires_in or self.default_expires_in

        def _sign() -> str:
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
            return self._get_client().generate_presigned_post(
                Bucket=resolved_bucket,
                Key=norm_key,
                Fields=fields or None,
                Conditions=conditions or None,
                ExpiresIn=ttl,
            )

        return await run_blocking(_sign)

    def build_key(self, *parts: str | int) -> str:
        cleaned = [str(p).strip("/") for p in parts if str(p).strip("/")]
        if not cleaned:
            raise ValueError("At least one non-empty key part is required")
        return "/".join(cleaned)

    @property
    def entity(self) -> str:
        return type(self).__name__
