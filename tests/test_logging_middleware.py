import json
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from application import create_app
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.layer.middleware import Middleware
from factories.middleware import MiddlewareFactory
from middlewares import StaffAccessLogMiddleware, TransactionLogMiddleware
from startup import logger


@pytest.fixture
def document(tmp_path):
    app = create_app(Settings(local_directory=tmp_path, document_read=True))
    urn = str(uuid4())
    token = app.state.jwt.create_access_token("owner", user_type_code="ADMIN", tenant_urn="tenant")
    with TestClient(app) as client:
        yield client, urn, {"authorization": f"Bearer {token}"}


def test_transaction_and_staff_events(document):
    registry = MiddlewareFactory().registry()
    assert registry[Middleware.STAFF_ACCESS_LOG] is StaffAccessLogMiddleware
    assert registry[Middleware.TRANSACTION_LOG] is TransactionLogMiddleware
    client, urn, headers = document
    messages = []
    sink = logger.add(lambda message: messages.append(message.record["message"]))
    try:
        url = DOCUMENT_METADATA.url.format(urn=urn)
        denied = client.get(url)
        missing = client.get(url, headers=headers)
        upload = client.post(
            APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn),
            headers=headers,
            files={"file": ("confidential.txt", b"private contents")},
        )
        read = client.get(url + "?secret=private-query", headers=headers)
    finally:
        logger.remove(sink)

    responses = [denied, missing, upload, read]
    assert [r.status_code for r in responses] == [401, 404, 201, 200]
    transactions = [m for m in messages if m.startswith("transaction ")]
    assert len(transactions) == len(responses)
    for response, event in zip(responses, transactions, strict=True):
        assert response.headers["x-transaction-urn"] in event
        assert f"status={response.status_code}" in event
        assert urn not in event
    assert DOCUMENT_METADATA.url in transactions[-1]
    audits = [json.loads(m.removeprefix("staff_access ")) for m in messages if m.startswith("staff_access ")]
    assert audits == [
        {
            "transaction_urn": read.headers["x-transaction-urn"],
            "api_name": DOCUMENT_METADATA.operation_id,
            "data_kind": "DOCUMENT_METADATA",
            "record_urn": urn,
            "user_urn": "owner",
            "tenant_urn": "tenant",
            "ip_address": "unknown",
        }
    ]
    for value in (
        headers["authorization"].split()[1],
        "confidential.txt",
        "private contents",
        "private-query",
    ):
        assert value not in "".join(messages)


def test_audit_failure_withholds_private_response(document):
    client, urn, headers = document
    upload = client.post(
        APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn),
        headers=headers,
        files={"file": ("confidential.txt", b"private contents")},
    )
    assert upload.status_code == 201

    def fail_write(message):
        raise OSError("audit unavailable")

    sink = logger.add(fail_write, filter=lambda record: record["extra"].get("staff_access"), catch=False)
    try:
        response = client.get(DOCUMENT_METADATA.url.format(urn=urn), headers=headers)
    finally:
        logger.remove(sink)
    assert response.status_code == 500
    assert "confidential.txt" not in response.text
    assert "audit unavailable" not in response.text
    assert response.headers["x-transaction-urn"] == response.json()["transactionUrn"]
