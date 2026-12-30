"""Test request context behavior.

Run these cases with python -m pytest tests/test_request_context.py.

Class:
    ProbeService: Implement probe business operations.

Method:
    assert_headers(response, ref) (None): Assert headers.
    test_required_reference_and_error_headers(tmp_path) (None): Verify that required reference and error headers.
    test_concurrent_state_and_log_context(tmp_path) (None): Verify that concurrent state and log context.

Var:
    None.

Example:
    None.
"""

import asyncio
import httpx
import pytest

from fastapi import Request
from fastapi.testclient import TestClient

from abstractions.service import ServiceLayer
from app import Application
from configurations.runtime import Settings
from startup import logger
from utilities.hmac import DeviceHMAC
from utilities.log_identity import log_identity
from utilities.request.context import get_request_context


def assert_headers(response, ref):
    """Assert headers.

    Args:
        response (Response): Response sent to the caller.
        ref (Any): Ref.

    Returns:
        None.

    Raises:
        None.
    """
    assert response.headers["x-reference-id"] == response.headers["x-reference-urn"] == ref
    assert response.headers["x-transaction-id"] == response.headers["x-transaction-urn"]
    assert response.headers["x-transaction-id"] and response.headers["x-transaction-id"] != ref


def test_required_reference_and_error_headers(tmp_path):
    """Verify that required reference and error headers.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path))
    with TestClient(app) as client:
        for headers in (
            {},
            {"X-Reference-URN": "ignored"},
            {"X-Request-ID": "ignored"},
            {"X-Reference-ID": ""},
            {"X-Reference-ID": "a b"},
            {"X-Reference-ID": "a" * 129},
            [("X-Reference-ID", "ok"), ("x-reference-id", "other")],
        ):
            response = client.get("/health", headers=headers)
            assert response.status_code == 400
            assert response.json()["referenceUrn"] is None
            assert_headers(response, "")
            assert response.headers["x-frame-options"] == "DENY"
        for field in ("Idempotency-Key", "X-Device-Fingerprint"):
            response = client.get(
                "/health", headers=[("X-Reference-ID", "ref"), (field, "one"), (field, "two")]
            )
            assert response.status_code == 400
            assert_headers(response, "ref")
        response = client.get(
            "/private",
            headers={"X-Reference-ID": "ref", "X-Device-Fingerprint": DeviceHMAC.from_env().issue()},
        )
        assert response.status_code == 401
        assert_headers(response, "ref")


class ProbeService(ServiceLayer):
    """Implement probe business operations.

    Attributes:
        None.

    Methods:
        run(request) (list): Run the probe operation.

    Example:
        None.
    """

    async def run(self, request):
        """Run the probe operation.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            list: Outcome of the probe service operation.

        Raises:
            None.
        """
        await asyncio.sleep(0)
        self.logger.info("probe service")
        return [
            request.state.reference_id,
            request.state.reference_urn,
            request.state.idempotency_key,
            request.state.device_fingerprint,
            self.reference_id,
            self.idempotency_key,
            self.device_fingerprint,
            request.state.transaction_id,
            get_request_context("transaction_urn"),
        ]


@pytest.mark.asyncio
async def test_concurrent_state_and_log_context(tmp_path):
    """Verify that concurrent state and log context.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path))
    service = ProbeService()
    proofs = [DeviceHMAC.from_env().issue() for _ in range(2)]

    @app.get("/context-probe")
    async def probe(request: Request):
        """Probe test request context.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Any: Probe result.

        Raises:
            None.
        """
        return await service.run(request)

    jwt = app.state.jwt.create_access_token("user", user_type_code="ADMIN")
    records = []
    sink = logger.add(
        lambda msg: records.append(msg.record) if msg.record["message"] == "probe service" else None
    )
    try:
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app),
                base_url="http://test",
                headers={"Authorization": f"Bearer {jwt}"},
            ) as client,
        ):
            results = await asyncio.gather(
                client.get(
                    "/context-probe",
                    headers={
                        "X-Reference-ID": "ref-0",
                        "X-Device-Fingerprint": proofs[0],
                        "X-Idempotency-Key": "ignored",
                    },
                ),
                client.get(
                    "/context-probe",
                    headers={
                        "X-Reference-ID": "ref-1",
                        "Idempotency-Key": "retry",
                        "X-Device-Fingerprint": proofs[1],
                    },
                ),
            )
        for i, response in enumerate(results):
            ref = f"ref-{i}"
            assert response.status_code == 200
            assert_headers(response, ref)
            urn = response.headers["x-transaction-id"]
            key, device = "retry" if i else None, proofs[i].split(".")[1]
            assert response.json() == [ref, ref, key, device, ref, key, device, urn, urn]
            (fields,) = [r["extra"] for r in records if r["extra"]["urn"] == urn]
            assert fields["reference_urn"] == ref
            assert fields["tenant_urn"] == "-"
            assert fields["user_type_code"] == "ADMIN"
            assert not any(key.endswith("_id") for key in fields)
            assert fields["idempotency_key"] == log_identity("idempotency_key", key)
            assert fields["device_fingerprint"] == log_identity("device_fingerprint", device)
        assert service.reference_id is None
    finally:
        logger.remove(sink)
