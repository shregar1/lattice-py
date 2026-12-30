import asyncio
import json
from threading import Lock
from typing import Any, Literal, TypedDict

from exceptions.http import BadGatewayException
from utilities.env import first_env
from utilities.queue.abstraction import IQueueUtility


class QueueError(BadGatewayException):
    key = "QUEUE_FAILED"


class QueueConfigurationError(QueueError):
    key = "QUEUE_NOT_CONFIGURED"


class SendReceipt(TypedDict):
    message_id: str
    md5_of_body: str | None
    status: Literal["SUCCESS"]


class SQSUtility(IQueueUtility):
    def __init__(
        self,
        queue_url: str | None = None,
        region_name: str | None = None,
        aws_access_key_id: str | None = None,
        aws_secret_access_key: str | None = None,
        endpoint_url: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.queue_url = queue_url or first_env("SQS_QUEUE_URL")
        self.region_name = region_name or first_env("AWS_REGION", "AWS_DEFAULT_REGION")
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
        self.endpoint_url = endpoint_url or first_env("AWS_ENDPOINT_URL")
        self._client: Any = None
        self._client_lock = Lock()

    @property
    def is_configured(self) -> bool:
        return bool(self.queue_url and self.queue_url.strip())

    def _get_client(self) -> Any:
        with self._client_lock:
            if self._client is not None:
                return self._client
            try:
                import boto3

                from botocore.config import Config
            except ImportError as exc:
                raise QueueConfigurationError("SQS requires boto3") from exc
            client_kwargs: dict[str, Any] = {
                "service_name": "sqs",
                "region_name": self.region_name,
                "config": Config(retries={"max_attempts": 3, "mode": "standard"}),
            }
            if bool(self.aws_access_key_id) != bool(self.aws_secret_access_key):
                raise QueueConfigurationError("Supply both AWS keys or neither")
            if self.aws_access_key_id and self.aws_secret_access_key:
                client_kwargs["aws_access_key_id"] = self.aws_access_key_id
                client_kwargs["aws_secret_access_key"] = self.aws_secret_access_key
            if self.endpoint_url:
                client_kwargs["endpoint_url"] = self.endpoint_url
            self._client = boto3.client(**client_kwargs)
            return self._client

    async def close(self) -> None:
        def _close() -> None:
            with self._client_lock:
                client, self._client = self._client, None
            if client is not None:
                client.close()

        await asyncio.to_thread(_close)

    async def _call(
        self,
        operation: Literal["send_message", "receive_message", "delete_message"],
        queue_url: str | None,
        **params: Any,
    ) -> dict[str, Any]:
        target = queue_url or self.queue_url
        if not target or not target.strip():
            raise QueueConfigurationError("Set SQS_QUEUE_URL or pass queue_url")

        def _request() -> dict[str, Any]:
            method = getattr(self._get_client(), operation)
            return method(QueueUrl=target, **params)

        try:
            response = await asyncio.to_thread(_request)
        except QueueError:
            raise
        except Exception as exc:
            raise QueueError(f"SQS {operation} failed") from exc
        if not isinstance(response, dict) or "Error" in response:
            raise QueueError(f"Unexpected SQS {operation} response")
        metadata = response.get("ResponseMetadata", {})
        if not isinstance(metadata, dict) or metadata.get("HTTPStatusCode", 200) != 200:
            raise QueueError(f"SQS {operation} was not acknowledged")
        return response

    async def send_message(
        self,
        message_body: str | dict[str, Any] | list[Any],
        queue_url: str | None = None,
        message_attributes: dict[str, Any] | None = None,
        message_group_id: str | None = None,
        message_deduplication_id: str | None = None,
    ) -> SendReceipt:
        params: dict[str, Any] = {
            "MessageBody": message_body
            if isinstance(message_body, str)
            else json.dumps(message_body, default=str)
        }
        if message_attributes:
            params["MessageAttributes"] = message_attributes
        if message_group_id:
            params["MessageGroupId"] = message_group_id
        if message_deduplication_id:
            params["MessageDeduplicationId"] = message_deduplication_id
        response = await self._call("send_message", queue_url, **params)
        message_id = response.get("MessageId")
        if not isinstance(message_id, str) or not message_id.strip():
            raise QueueError("SQS returned no message ID")
        return {
            "message_id": message_id,
            "md5_of_body": response.get("MD5OfMessageBody"),
            "status": "SUCCESS",
        }

    async def receive_messages(
        self,
        queue_url: str | None = None,
        max_number_of_messages: int = 10,
        wait_time_seconds: int = 20,
        visibility_timeout: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return [] only for a successful empty poll. Configuration and transport errors raise QueueError."""
        params: dict[str, Any] = {
            "MaxNumberOfMessages": max_number_of_messages,
            "WaitTimeSeconds": wait_time_seconds,
            "AttributeNames": ["All"],
            "MessageAttributeNames": ["All"],
        }
        if visibility_timeout is not None:
            params["VisibilityTimeout"] = visibility_timeout
        response = await self._call("receive_message", queue_url, **params)
        messages = response.get("Messages", [])
        if not isinstance(messages, list) or not all(isinstance(item, dict) for item in messages):
            raise QueueError("Unexpected SQS message list")
        return messages

    async def delete_message(
        self,
        receipt_handle: str,
        queue_url: str | None = None,
    ) -> bool:
        await self._call("delete_message", queue_url, ReceiptHandle=receipt_handle)
        return True

    @property
    def entity(self) -> str:
        return type(self).__name__
