import asyncio
import json
from typing import Any

import boto3
from botocore.config import Config

from utilities.env import first_env
from utilities.queue.abstraction import IQueueUtility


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
        self._client = None

    @property
    def is_configured(self) -> bool:
        return bool(self.queue_url and str(self.queue_url).strip())

    def _get_client(self):
        if self._client is None:
            client_kwargs: dict[str, Any] = {
                "service_name": "sqs",
                "region_name": self.region_name,
                "config": Config(retries={"max_attempts": 3, "mode": "standard"}),
            }
            if self.aws_access_key_id and self.aws_secret_access_key:
                client_kwargs["aws_access_key_id"] = self.aws_access_key_id
                client_kwargs["aws_secret_access_key"] = self.aws_secret_access_key
            if self.endpoint_url:
                client_kwargs["endpoint_url"] = self.endpoint_url
            self._client = boto3.client(**client_kwargs)
        return self._client

    def _send_sync(
        self,
        queue_url: str,
        body: str,
        message_attributes: dict[str, Any] | None = None,
        message_group_id: str | None = None,
        message_deduplication_id: str | None = None,
    ) -> dict[str, Any]:
        client = self._get_client()
        params: dict[str, Any] = {
            "QueueUrl": queue_url,
            "MessageBody": body,
        }
        if message_attributes:
            params["MessageAttributes"] = message_attributes
        if message_group_id:
            params["MessageGroupId"] = message_group_id
        if message_deduplication_id:
            params["MessageDeduplicationId"] = message_deduplication_id

        return client.send_message(**params)

    def _receive_sync(
        self,
        queue_url: str,
        max_number_of_messages: int = 10,
        wait_time_seconds: int = 20,
        visibility_timeout: int | None = None,
    ) -> list[dict[str, Any]]:
        client = self._get_client()
        params: dict[str, Any] = {
            "QueueUrl": queue_url,
            "MaxNumberOfMessages": max_number_of_messages,
            "WaitTimeSeconds": wait_time_seconds,
            "AttributeNames": ["All"],
            "MessageAttributeNames": ["All"],
        }
        if visibility_timeout is not None:
            params["VisibilityTimeout"] = visibility_timeout
        res = client.receive_message(**params)
        return res.get("Messages", [])

    def _delete_sync(self, queue_url: str, receipt_handle: str) -> dict[str, Any]:
        client = self._get_client()
        return client.delete_message(QueueUrl=queue_url, ReceiptHandle=receipt_handle)

    async def send_message(
        self,
        message_body: str | dict[str, Any],
        queue_url: str | None = None,
        message_attributes: dict[str, Any] | None = None,
        message_group_id: str | None = None,
        message_deduplication_id: str | None = None,
    ) -> dict[str, Any] | None:
        target_url = queue_url or self.queue_url
        if not target_url:
            self.logger.debug("SQS queue URL is not configured. Skipping SQS send.")
            return None

        if isinstance(message_body, (dict, list)):
            body_str = json.dumps(message_body, default=str)
        else:
            body_str = str(message_body)

        try:
            response = await asyncio.to_thread(
                self._send_sync,
                target_url,
                body_str,
                message_attributes,
                message_group_id,
                message_deduplication_id,
            )
            msg_id = response.get("MessageId")
            self.logger.info(f"Message sent to SQS queue {target_url} with MessageId {msg_id}")
            return {
                "message_id": msg_id,
                "md5_of_body": response.get("MD5OfMessageBody"),
                "status": "SUCCESS",
            }
        except Exception as exc:
            self.logger.error(f"Failed to send message to SQS queue {target_url}: {exc}")
            return None

    async def receive_messages(
        self,
        queue_url: str | None = None,
        max_number_of_messages: int = 10,
        wait_time_seconds: int = 20,
        visibility_timeout: int | None = None,
    ) -> list[dict[str, Any]]:
        target_url = queue_url or self.queue_url
        if not target_url:
            self.logger.debug("SQS queue URL is not configured. Skipping SQS receive.")
            return []

        try:
            messages = await asyncio.to_thread(
                self._receive_sync,
                target_url,
                max_number_of_messages,
                wait_time_seconds,
                visibility_timeout,
            )
            return messages
        except Exception as exc:
            self.logger.error(f"Failed to receive messages from SQS queue {target_url}: {exc}")
            return []

    async def delete_message(
        self,
        receipt_handle: str,
        queue_url: str | None = None,
    ) -> bool:
        target_url = queue_url or self.queue_url
        if not target_url:
            return False

        try:
            await asyncio.to_thread(self._delete_sync, target_url, receipt_handle)
            return True
        except Exception as exc:
            self.logger.error(f"Failed to delete message from SQS queue {target_url}: {exc}")
            return False

    @property
    def entity(self) -> str:
        return type(self).__name__
