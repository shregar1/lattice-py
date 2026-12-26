import os
import sys
from types import SimpleNamespace
from unittest.mock import ANY, Mock

import pytest

from utilities.queue import QueueConfigurationError, QueueError, SQSUtility
from utilities.storage import S3StorageUtility, StorageListingError


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    for name in os.environ.copy():
        if name.startswith(("STORAGE_", "R2_", "AWS_", "SQS_")):
            monkeypatch.delenv(name)


@pytest.mark.asyncio
async def test_sqs_empty_poll_is_distinct_from_missing_configuration_and_outage():
    queue = SQSUtility()
    with pytest.raises(QueueConfigurationError):
        await queue.receive_messages()
    queue._client = Mock()
    queue._client.receive_message.side_effect = [
        {},
        {"Messages": None},
        {"ResponseMetadata": {"HTTPStatusCode": 503}},
        TimeoutError("offline"),
    ]
    assert await queue.receive_messages("queue") == []
    with pytest.raises(QueueError, match="message list"):
        await queue.receive_messages("queue")
    with pytest.raises(QueueError, match="acknowledged"):
        await queue.receive_messages("queue")
    with pytest.raises(QueueError, match="receive_message") as error:
        await queue.receive_messages("queue")
    assert isinstance(error.value.__cause__, TimeoutError)


@pytest.mark.asyncio
async def test_sqs_success_and_failure_are_observable():
    queue = SQSUtility("queue")
    client = queue._client = Mock()
    client.send_message.side_effect = [{"MessageId": "id"}, {}, TimeoutError("offline")]
    receipt = await queue.send_message({"message": "ok"}, message_group_id="group")
    assert receipt["message_id"] == "id"
    assert client.send_message.call_args.kwargs["MessageGroupId"] == "group"
    for _ in range(2):
        with pytest.raises(QueueError):
            await queue.send_message("message")
    client.receive_message.return_value = {"Messages": [{"MessageId": "id"}]}
    assert await queue.receive_messages() == [{"MessageId": "id"}]
    client.delete_message.side_effect = [{}, TimeoutError("offline")]
    assert await queue.delete_message("receipt")
    with pytest.raises(QueueError):
        await queue.delete_message("receipt")
    await queue.close()
    await queue.close()
    client.close.assert_called_once()


@pytest.mark.asyncio
async def test_s3_uses_iam_credentials_and_reuses_owned_client(monkeypatch):
    pytest.importorskip("botocore.config")
    client = Mock()
    client.put_object.return_value = {"ETag": '"value"'}
    build = Mock(return_value=client)
    monkeypatch.setitem(sys.modules, "boto3", SimpleNamespace(client=build))
    storage = S3StorageUtility(bucket="bucket")
    assert storage.is_configured()
    assert await storage.ready()
    client.head_bucket.assert_called_once_with(Bucket="bucket")
    result = await storage.upload_bytes("folder/file", b"hello")
    assert result == {"bucket": "bucket", "key": "folder/file", "etag": "value", "public_url": None}
    build.assert_called_once_with("s3", config=ANY)
    config = build.call_args.kwargs["config"]
    assert config.connect_timeout == 1 and config.read_timeout == 10
    assert config.retries["total_max_attempts"] == 2
    client.head_bucket.side_effect = TimeoutError("offline")
    assert not await storage.ready()
    await storage.close()
    await storage.close()
    client.close.assert_called_once()


@pytest.mark.asyncio
async def test_s3_rejects_partial_credentials_and_accepts_custom_endpoint(monkeypatch):
    pytest.importorskip("botocore.config")
    build = Mock()
    monkeypatch.setitem(sys.modules, "boto3", SimpleNamespace(client=build))
    assert not await S3StorageUtility(bucket="bucket", access_key_id="key").ready()
    assert not await S3StorageUtility().ready()
    build.assert_not_called()
    storage = S3StorageUtility(
        endpoint_url="https://store.test", bucket="bucket", access_key_id="key", secret_access_key="value"
    )
    assert await storage.ready()
    build.assert_called_once_with(
        "s3",
        config=ANY,
        endpoint_url="https://store.test",
        region_name="auto",
        aws_access_key_id="key",
        aws_secret_access_key="value",
    )


@pytest.mark.asyncio
async def test_aws_extras_are_optional_until_configured(monkeypatch):
    monkeypatch.setitem(sys.modules, "boto3", None)
    assert not await S3StorageUtility(bucket="bucket").ready()
    with pytest.raises(QueueConfigurationError, match="boto3"):
        await SQSUtility("queue").receive_messages()


@pytest.mark.asyncio
@pytest.mark.parametrize("limit,expected", [(None, ["a", "b", "c"]), (2, ["a", "b"]), (1, ["a"]), (0, [])])
async def test_s3_follows_continuation_while_respecting_total_limit(limit, expected):
    storage = S3StorageUtility(bucket="bucket")
    client = storage._client = Mock()
    client.list_objects_v2.side_effect = [
        {"Contents": [{"Key": "a"}], "IsTruncated": True, "NextContinuationToken": "next"},
        {"Contents": [{"Key": "b"}, {"Key": "c"}], "IsTruncated": False},
    ]
    items = await storage.list_objects(prefix="folder/", max_keys=limit)
    assert [item["key"] for item in items] == expected
    if len(expected) > 1:
        client.list_objects_v2.assert_called_with(
            Bucket="bucket",
            Prefix="folder/",
            ContinuationToken="next",
            MaxKeys=1000 if limit is None else limit - 1,
        )
    else:
        assert client.list_objects_v2.call_count == len(expected)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "bad_page",
    [
        {"IsTruncated": True},
        {"IsTruncated": True, "NextContinuationToken": "next"},
        {"Error": {"Code": "Unavailable"}},
        TimeoutError("offline"),
    ],
)
async def test_s3_rejects_broken_page_chain_instead_of_returning_partial_data(bad_page):
    storage = S3StorageUtility(bucket="bucket")
    client = storage._client = Mock()
    client.list_objects_v2.side_effect = [
        {"Contents": [{"Key": "a"}], "IsTruncated": True, "NextContinuationToken": "next"},
        bad_page,
    ]
    with pytest.raises(StorageListingError):
        await storage.list_objects()
