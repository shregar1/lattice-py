"""Reproducible retry journeys using isolated files and application instances."""

from random import Random
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from application import create_app
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from utilities.hmac import DeviceHMAC


@pytest.mark.parametrize("seed", range(1, 101))
def test_retry_journey(tmp_path, seed):
    rng = Random(seed)
    urn = UUID(int=rng.getrandbits(128), version=4)
    url = APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn)
    key = f"retry-{rng.getrandbits(128):032x}"
    data = rng.randbytes(rng.randint(1, 512)).hex().encode()
    app = create_app(Settings(local_directory=tmp_path))

    def admin(tenant):
        token = app.state.jwt.create_access_token("owner", user_type_code="ADMIN", tenant_urn=tenant)
        return f"Bearer {token}"

    owner, other = admin("first"), admin("second")
    with TestClient(app) as client:

        def send(content=data, name="receipt.txt", auth=owner, retry_key=key):
            return client.post(
                url,
                files={"file": (name, content, "text/plain")},
                headers={
                    "Authorization": auth,
                    "X-Device-Fingerprint": DeviceHMAC.from_env().issue(),
                    "X-Reference-ID": f"ref-{rng.getrandbits(64)}",
                    "Idempotency-Key": retry_key,
                },
            )

        first = send()
        assert first.status_code == 201
        assert first.headers["Idempotency-Replayed"] == "false"
        attempts = [
            {"content": data + b"-changed"},
            {"name": "different.txt"},
            {"auth": other},
            {"retry_key": key + "-new"},
            {},
            {"retry_key": f'"{key}"'},
        ]
        rng.shuffle(attempts)
        for attempt in attempts:
            result = send(**attempt)
            if attempt and attempt.get("retry_key") != f'"{key}"':
                assert result.status_code == 409
                assert "Idempotency-Replayed" not in result.headers
            else:
                assert result.status_code == 201
                assert result.headers["Idempotency-Replayed"] == "true"
                assert result.json()["data"] == first.json()["data"]
                assert result.headers["X-Transaction-URN"] != first.headers["X-Transaction-URN"]
        (stored,) = tmp_path.glob("*.bin")
        assert stored.read_bytes() == data
        assert len(list(tmp_path.glob("*.json"))) == 1
