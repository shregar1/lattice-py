"""Deployment checks. Only the explicit staging commands create document records.

Run python -m scripts.verify_release from the repository root.

Class:
    None.

Method:
    add_reference(request) (None): Add reference.
    production_settings() (Settings): Return production settings.
    production_app() (Any): ASGI factory for serving releases. Recheck deployment policy on every boot.
    storage_roundtrip(storage) (None): Process storage roundtrip.
    preflight(settings) (None): Process preflight.
    expect(response, status) (None): Process expect.
    bearer(token) (dict[str, str]): Return bearer.
    ingress_url() (str): Return ingress url.
    staging_url() (str): Return staging url.
    verify_identity(client, settings) (None): Verify identity.
    running(settings) (None): Verify the actual listener and the single-host ingress after a restart.
    staging(settings, *, load=0, concurrency=2, file_mib=1, max_p95_seconds=None, min_verified_per_second=None) (None): Process staging.
    main() (None): Run the verify release command using the supplied command-line options.

Var:
    None.

Example:
    >>> from scripts.verify_release import add_reference
    >>> from inspect import signature
    >>> 'request' in signature(add_reference).parameters
    True
"""

import argparse
import asyncio
import hashlib
import httpx
import math
import os
import secrets
import time
from dataclasses import replace
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from dotenv import dotenv_values, load_dotenv
from sqlalchemy import select

from app import Application
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.api.size import DOCUMENT_MAX_BYTES
from constants.layer.utility import Utility
from constants.middleware import MiddlewareHeader
from dependencies.utility import UtilityDependency
from models.document import Document
from scripts.release_identity import ReleaseIdentity, installed_digest
from utilities.database.target import postgres_url
from utilities.hmac import DeviceHMAC
from utilities.storage.s3 import S3StorageUtility


async def add_reference(request: httpx.Request) -> None:
    """Add reference.

    Args:
        request (httpx.Request): Incoming request and its scoped state.

    Returns:
        None.

    Raises:
        None.
    """
    request.headers.setdefault("X-Reference-ID", str(uuid4()))
    request.headers.setdefault("X-Device-Fingerprint", DeviceHMAC.from_env().issue())


def production_settings() -> Settings:
    """Return production settings.

    Args:
        None.

    Returns:
        Settings: Production settings result.

    Raises:
        RuntimeError: Release requires LATTICE_ENV=production and METRICS_TOKEN. Set shared REDIS_URL or RATE_LIMIT_REDIS_URL for the release. Set DOCUMENT_SCAN_POLICY to required or private-only. Scanning requires CLAMD_SOCKET. Use a private bucket for documents. Set LATTICE_STAGE to staging or production.
    """
    settings = Settings.from_env()
    if settings.environment != "production" or not settings.metrics_token:
        raise RuntimeError("Release requires LATTICE_ENV=production and METRICS_TOKEN")
    if not settings.rate_limit_url:
        raise RuntimeError("Set shared REDIS_URL or RATE_LIMIT_REDIS_URL for the release")
    if os.getenv("DOCUMENT_SCAN_POLICY") not in {"required", "private-only"}:
        raise RuntimeError("Set DOCUMENT_SCAN_POLICY to required or private-only")
    if os.getenv("DOCUMENT_SCAN_POLICY") == "required" and not settings.scanner_socket:
        raise RuntimeError("Scanning requires CLAMD_SOCKET")
    if os.getenv("STORAGE_PUBLIC_BASE_URL") or os.getenv("R2_PUBLIC_BASE_URL"):
        raise RuntimeError("Use a private bucket for documents")
    if os.getenv("LATTICE_STAGE") not in {"staging", "production"}:
        raise RuntimeError("Set LATTICE_STAGE to staging or production")
    DeviceHMAC.from_env(production=True)
    return replace(settings, database_url=postgres_url(settings.database_url))


def production_app():
    """ASGI factory for serving releases. Recheck deployment policy on every boot.

    Args:
        None.

    Returns:
        Any: App returned to the caller.

    Raises:
        None.
    """
    # A missing setting ends here, with a list of what to fix.
    UtilityDependency(Utility.FEATURE).resolve(production_settings).start_or_stop()
    settings = production_settings()
    app = Application(settings)
    digest = installed_digest()
    if digest:
        app.add_middleware(
            ReleaseIdentity, stage=os.environ["LATTICE_STAGE"], digest=digest, token=settings.metrics_token
        )
    return app


async def storage_roundtrip(storage: S3StorageUtility) -> None:
    """Process storage roundtrip.

    Args:
        storage (S3StorageUtility): Backend responsible for reading and writing data.

    Returns:
        None.

    Raises:
        RuntimeError: Storage read-back mismatch. Storage cleanup failed.
    """
    key = f"_lattice_checks/{uuid4()}"
    content = secrets.token_bytes(32)
    try:
        await storage.upload_bytes(key, content, "application/octet-stream")
        if await storage.download_bytes(key) != content:
            raise RuntimeError("Storage read-back mismatch")
    finally:
        if not await storage.delete_object(key):
            raise RuntimeError("Storage cleanup failed")


async def preflight(settings: Settings) -> None:
    """Process preflight.

    Args:
        settings (Settings): Runtime configuration for this component.

    Returns:
        None.

    Raises:
        RuntimeError: Unexpected production backend or exposed API schema.
    """
    from scripts.check_quotas import verify_quotas

    app = Application(settings)
    if app.openapi_url is not None or not isinstance(app.state.storage, S3StorageUtility):
        raise RuntimeError("Unexpected production backend or exposed API schema")
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            event_hooks={"request": [add_reference]},
            transport=httpx.ASGITransport(app=app),
            base_url="http://release",
        ) as client:
            expect(await client.get("/ready"), 200)
            expect(await client.get("/health"), 200)
            expect(await client.get("/metrics", headers=bearer(settings.metrics_token)), 200)
        await verify_quotas(settings)
        await storage_roundtrip(app.state.storage)


def expect(response: httpx.Response, status: int) -> None:
    """Process expect.

    Args:
        response (httpx.Response): Response sent to the caller.
        status (int): Outcome or current state of the operation.

    Returns:
        None.

    Raises:
        RuntimeError: Expected status, received response.status code, transaction response.headers.get('x-transaction-urn', 'unknown').
    """
    if response.status_code != status:
        raise RuntimeError(
            f"Expected {status}, received {response.status_code}, transaction {response.headers.get('x-transaction-urn', 'unknown')}"
        )


def bearer(token: str) -> dict[str, str]:
    """Return bearer.

    Args:
        token (str): Token associated with the operation.

    Returns:
        dict[str, str]: Bearer result.

    Raises:
        None.
    """
    return {"Authorization": f"Bearer {token}"}


def ingress_url() -> str:
    """Return ingress url.

    Args:
        None.

    Returns:
        str: Ingress url result.

    Raises:
        RuntimeError: Use a trusted HTTPS LATTICE_INGRESS_URL or loopback.
    """
    url = os.getenv("LATTICE_INGRESS_URL", "")
    target = urlsplit(url)
    if (
        not target.hostname
        or target.username is not None
        or target.password is not None
        or any(char.isspace() for char in url)
        or "\\" in url
        or target.query
        or target.fragment
        or (
            target.scheme != "https"
            and not (target.scheme == "http" and target.hostname in {"localhost", "127.0.0.1", "::1"})
        )
    ):
        raise RuntimeError("Use a trusted HTTPS LATTICE_INGRESS_URL or loopback")
    return url.rstrip("/")


def staging_url() -> str:
    """Return staging url.

    Args:
        None.

    Returns:
        str: Url returned to the caller.

    Raises:
        RuntimeError: Write tests require a staging deployment. Staging URL does not match the configured ingress.
    """
    if os.getenv("LATTICE_STAGE") != "staging":
        raise RuntimeError("Write tests require a staging deployment")
    url = ingress_url()
    if os.getenv("STAGING_BASE_URL", url).rstrip("/") != url:
        raise RuntimeError("Staging URL does not match the configured ingress")
    return url


async def verify_identity(client: httpx.AsyncClient, settings: Settings) -> None:
    """Verify identity.

    Args:
        client (httpx.AsyncClient): Client used to communicate with the underlying service.
        settings (Settings): Runtime configuration for this component.

    Returns:
        None.

    Raises:
        RuntimeError: A managed installation is required to verify running code. Running stage or bundle digest does not match the selected release. Authenticated readiness requires Cache-Control: no-store. HTTPS ingress must serve the configured HSTS policy.
    """
    digest = installed_digest()
    if not digest:
        raise RuntimeError("A managed installation is required to verify running code")
    response = await client.get(
        "/ready", headers={**bearer(settings.metrics_token), "Cache-Control": "no-cache"}
    )
    expect(response, 200)
    if (
        response.headers.get("x-lattice-stage") != os.environ["LATTICE_STAGE"]
        or response.headers.get("x-lattice-release") != digest
    ):
        raise RuntimeError("Running stage or bundle digest does not match the selected release")
    directives = response.headers.get("cache-control", "").lower().split(",")
    if "no-store" not in {part.strip() for part in directives}:
        raise RuntimeError("Authenticated readiness requires Cache-Control: no-store")
    name, policy = MiddlewareHeader.STRICT_TRANSPORT_SECURITY
    if response.url.scheme == "https" and response.headers.get(name, "").lower() != policy.lower():
        raise RuntimeError("HTTPS ingress must serve the configured HSTS policy")


async def running(settings: Settings) -> None:
    """Verify the actual listener and the single-host ingress after a restart.

    Args:
        settings (Settings): Runtime configuration for this component.

    Returns:
        None.

    Raises:
        RuntimeError: Running release failed loopback or ingress verification.
    """
    targets = ("http://127.0.0.1:8000", ingress_url())
    deadline = time.monotonic() + 60
    while True:
        try:
            for url in targets:
                async with httpx.AsyncClient(
                    event_hooks={"request": [add_reference]},
                    base_url=url,
                    timeout=4,
                    trust_env=False,
                    follow_redirects=False,
                ) as client:
                    await verify_identity(client, settings)
            return
        except (httpx.HTTPError, RuntimeError) as exc:
            if time.monotonic() >= deadline:
                raise RuntimeError("Running release failed loopback or ingress verification") from exc
            await asyncio.sleep(1)


async def staging(
    settings: Settings,
    *,
    load: int = 0,
    concurrency: int = 2,
    file_mib: int = 1,
    max_p95_seconds: float | None = None,
    min_verified_per_second: float | None = None,
) -> None:
    """Process staging.

    Args:
        settings (Settings): Runtime configuration for this component.
        load (int): Load.
        concurrency (int): Concurrency.
        file_mib (int): File mib.
        max_p95_seconds (float | None): Max p95 seconds.
        min_verified_per_second (float | None): Min verified per second.

    Returns:
        None.

    Raises:
        ValueError: Performance thresholds require load testing and a finite positive value. Use at most 80 uploads within the worker slot count and document size limit.
        RuntimeError: Upload latency exceeded the configured p95 target. Verified uploads fell below the configured throughput target.
    """
    url = staging_url()
    for threshold in (max_p95_seconds, min_verified_per_second):
        if threshold is not None and (not load or not math.isfinite(threshold) or threshold <= 0):
            raise ValueError("Performance thresholds require load testing and a finite positive value")
    if load and not (
        1 <= load <= 80
        and 1 <= concurrency <= min(load, settings.max_concurrent_uploads)
        and 1 <= file_mib <= DOCUMENT_MAX_BYTES // (1024 * 1024)
    ):
        raise ValueError("Use at most 80 uploads within the worker slot count and document size limit")
    admin = bearer(os.environ["STAGING_ADMIN_TOKEN"])
    user = bearer(os.environ["STAGING_USER_TOKEN"])
    app = Application(settings)
    duration = []
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            event_hooks={"request": [add_reference]},
            base_url=url,
            timeout=60,
            trust_env=False,
            follow_redirects=False,
        ) as client,
    ):
        await verify_identity(client, settings)
        expect(await client.get("/health"), 200)

        def path(urn):
            """Return path.

            Args:
                urn (str): Stable resource or transaction identifier.

            Returns:
                Any: Path result.

            Raises:
                None.
            """
            return APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn)

        async def upload(urn, data, headers, status):
            """Upload verify release.

            Args:
                urn (str): Stable resource or transaction identifier.
                data (Any): Input data for this operation.
                headers (Mapping): Header values for the exchange.
                status (Any): Outcome or current state of the operation.

            Returns:
                Any: Metadata returned to the caller.

            Raises:
                RuntimeError: Uploaded URN mismatch.
            """
            result = await client.post(
                path(urn), headers=headers, files={"file": ("staging.txt", data, "text/plain")}
            )
            expect(result, status)
            if status == 201:
                metadata = result.json()["data"]
                if metadata["urn"] != str(urn):
                    raise RuntimeError("Uploaded URN mismatch")
                return metadata

        async def one(size):
            """Process one.

            Args:
                size (int): Number of units to process.

            Returns:
                None.

            Raises:
                RuntimeError: Document metadata read does not match the upload. Stored object or metadata mismatch.
            """
            urn = uuid4()
            data = b"a" * size
            start = time.monotonic()
            metadata = await upload(urn, data, admin, 201)
            duration.append(time.monotonic() - start)
            print(f"staging-document {urn}")
            if not load:
                await upload(urn, b"duplicate", admin, 409)
                if settings.document_read:
                    read_url = DOCUMENT_METADATA.url.format(urn=urn)
                    expect(await client.get(read_url), 401)
                    expect(await client.get(read_url, headers=user), 403)
                    result = await client.get(read_url, headers=admin)
                    expect(result, 200)
                    if result.json()["data"] != metadata:
                        raise RuntimeError("Document metadata read does not match the upload")
            table = Document.__table__
            records = await app.state.database.fetch(
                select(table.c.storage_key, table.c.sha256).where(table.c.urn == urn)
            )
            if (
                len(records) != 1
                or records[0]["sha256"] != hashlib.sha256(data).hexdigest()
                or await app.state.storage.download_bytes(records[0]["storage_key"]) != data
            ):
                raise RuntimeError("Stored object or metadata mismatch")

        if not load:
            await upload(uuid4(), b"sample", {}, 401)
            await upload(uuid4(), b"sample", user, 403)
            await upload(uuid4(), b"a" * (DOCUMENT_MAX_BYTES + 1), admin, 413)
            await one(DOCUMENT_MAX_BYTES)
        else:
            slots = asyncio.Semaphore(concurrency)

            async def worker():
                """Process worker.

                Args:
                    None.

                Returns:
                    None.

                Raises:
                    None.
                """
                async with slots:
                    await one(file_mib * 1024 * 1024)

            started = time.monotonic()
            async with asyncio.TaskGroup() as group:
                for _ in range(load):
                    group.create_task(worker())
            throughput = load / max(time.monotonic() - started, 1e-9)
            duration.sort()
            p95 = duration[(95 * load - 1) // 100]
            print(
                f"count={load} p50={duration[(load - 1) // 2]:.3f}s p95={p95:.3f}s "
                f"max={max(duration):.3f}s verified_per_second={throughput:.3f}"
            )
            if max_p95_seconds is not None and p95 > max_p95_seconds:
                raise RuntimeError("Upload latency exceeded the configured p95 target")
            if min_verified_per_second is not None and throughput < min_verified_per_second:
                raise RuntimeError("Verified uploads fell below the configured throughput target")


async def main() -> None:
    """Run the verify release command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("action", choices=["config", "preflight", "running", "smoke", "load"])
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--stage", choices=["staging", "production"])
    parser.add_argument("--staging-file", type=Path)
    parser.add_argument("--requests", type=int, default=12)
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--file-mib", type=int, default=1)
    parser.add_argument("--max-p95-seconds", type=float)
    parser.add_argument("--min-verified-per-second", type=float)
    args = parser.parse_args()
    if args.action != "load" and (
        args.max_p95_seconds is not None or args.min_verified_per_second is not None
    ):
        parser.error("Performance thresholds apply only to load checks")
    if args.env_file:
        if not args.env_file.is_file():
            parser.error("Environment file missing")
        runtime = dotenv_values(args.env_file, interpolate=False)
        if args.stage and runtime.get("LATTICE_STAGE") != args.stage:
            parser.error("Deployment stage does not match configured host file")
        if not runtime.get("LATTICE_INGRESS_URL"):
            parser.error("Missing LATTICE_INGRESS_URL")
        load_dotenv(args.env_file, override=True, interpolate=False)
    if args.stage and os.getenv("LATTICE_STAGE") != args.stage:
        parser.error("Deployment stage does not match configured host")
    if args.staging_file:
        if args.action not in {"smoke", "load"}:
            parser.error("Smoke credentials are for staging checks only")
        credentials = dotenv_values(args.staging_file, interpolate=False)
        if "STAGING_BASE_URL" in credentials:
            os.environ["STAGING_BASE_URL"] = credentials["STAGING_BASE_URL"] or ""
        for name in ("STAGING_ADMIN_TOKEN", "STAGING_USER_TOKEN"):
            if not credentials.get(name):
                parser.error(f"Missing {name}")
            os.environ[name] = credentials[name]
    settings = production_settings()
    ingress_url()
    if not installed_digest():
        parser.error("Use the installed release to verify deployment")
    if args.action == "preflight":
        await preflight(settings)
    elif args.action == "running":
        await running(settings)
    elif args.action in {"smoke", "load"}:
        if args.action == "load" and args.requests < 1:
            parser.error("Use a positive request count")
        await staging(
            settings,
            load=args.requests if args.action == "load" else 0,
            concurrency=args.concurrency,
            file_mib=args.file_mib,
            max_p95_seconds=args.max_p95_seconds,
            min_verified_per_second=args.min_verified_per_second,
        )
    print(f"{args.action} passed")


if __name__ == "__main__":
    asyncio.run(main())
