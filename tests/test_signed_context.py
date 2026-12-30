from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from fastapi import Request
from fastapi.testclient import TestClient

from app import Application
from configurations.runtime import Settings
from dtos.middleware.request_context import PostRequestContext, PreRequestContext
from startup import logger
from tests.abstraction import ITest
from utilities.hmac import DeviceHMAC
from utilities.log_identity import log_identity
from utilities.request.context import get_request_context


class SignedContextTests(ITest, TestCase):
    def setUp(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        self.device = DeviceHMAC.from_env().issue()
        self.headers = {"X-Reference-ID": "integration", "X-Device-Fingerprint": self.device}
        self.app = Application(Settings(local_directory=folder))

    def test_rejection_precedes_authentication(self):
        forged = self.device[:-1] + ("a" if self.device[-1] != "a" else "b")
        with TestClient(self.app) as client:
            for value in (None, "random", forged, log_identity("device_fingerprint", self.device)):
                headers = {"X-Reference-ID": "test"}
                if value:
                    headers["X-Device-Fingerprint"] = value
                response = client.get("/private", headers=headers)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.headers["x-reference-id"], "test")
                if value:
                    self.assertNotIn(value, response.text)
            duplicate = client.get(
                "/private", headers=[*self.headers.items(), ("X-Device-Fingerprint", self.device)]
            )
            self.assertEqual(duplicate.status_code, 400)
            self.assertEqual(client.get("/private", headers=self.headers).status_code, 401)

    def test_authenticated_context(self):
        captured = []
        records = []
        sink = logger.add(lambda msg: records.append(msg.record))
        self.addCleanup(logger.remove, sink)

        @self.app.get("/context-check")
        async def inspect(request: Request):
            logger.info("authenticated probe")
            captured.append(
                (
                    request.state.pre_context,
                    request.state.post_context,
                    get_request_context("request_context"),
                )
            )
            return {"ok": True}

        token = self.app.state.jwt.create_access_token(
            "subject", user_id=9, user_type_id=2, user_type_code="ADMIN", tenant_urn="tenant"
        )
        with TestClient(self.app, headers=self.headers) as client:
            response = client.get(
                "/context-check", headers={"Authorization": "Bearer " + token, "Idempotency-Key": "my-retry"}
            )
        self.assertIsNone(get_request_context("request_context"))
        self.assertEqual(response.status_code, 200, response.text)
        ((pre, post, current),) = captured
        self.assertIs(type(pre), PreRequestContext)
        self.assertIs(type(post), PostRequestContext)
        self.assertEqual(post, current)
        self.assertEqual(post.request_id, response.headers["x-transaction-urn"])
        self.assertEqual(post.reference_id, "integration")
        self.assertEqual(post.idempotency_key, log_identity("idempotency_key", "my-retry"))
        self.assertEqual(
            post.device_fingerprint, log_identity("device_fingerprint", self.device.split(".")[1])
        )
        self.assertNotIn(self.device, post.model_dump_json())
        self.assertTrue(post.user_urn)
        self.assertTrue(post.user_id)
        self.assertEqual(post.user_type_id, 2)
        related = [r for r in records if r["extra"]["urn"] == post.urn]
        self.assertTrue(any(r["message"].startswith("transaction ") for r in related))
        self.assertTrue(any(r["message"] == "authenticated probe" for r in related))
        for record in related:
            fields = record["extra"]
            self.assertFalse(any(name.endswith("_id") for name in fields))
            self.assertEqual(fields["reference_urn"], "integration")
            if record["message"].startswith(("transaction ", "authenticated probe")):
                self.assertEqual(fields["user_type_code"], "ADMIN")
                self.assertEqual(fields["tenant_urn"], "tenant")
                self.assertEqual(fields["user_urn"], "subject")
