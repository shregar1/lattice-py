import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

from configurations.abstraction import IConfiguration
from utilities.env import first_env


@dataclass(frozen=True)
class Settings(IConfiguration):
    environment: str = "development"
    title: str = "lattice-py"
    jwt_secret: str = field(default="", repr=False)
    refresh_secret: str = field(default="", repr=False)
    previous_secret: str = field(default="", repr=False)
    previous_refresh_secret: str = field(default="", repr=False)
    metrics_token: str = field(default="", repr=False)
    scanner_socket: Path | None = None
    document_read: bool = False
    max_concurrent_uploads: int = 4
    blacklist_max_stale_seconds: int = 300
    database_url: str = field(default="", repr=False)
    mongo_url: str = field(default="", repr=False)
    redis_url: str = field(default="", repr=False)
    rate_limit_url: str = field(default="", repr=False)
    bucket: str = ""
    local_directory: Path = Path(".local/documents")

    def __post_init__(self) -> None:
        if self.environment not in ("production", "development"):
            raise ValueError("LATTICE_ENV must be production or development")
        if not 1 <= self.max_concurrent_uploads <= 128 or self.blacklist_max_stale_seconds < 1:
            raise ValueError("Invalid upload concurrency or blacklist age limit")
        if self.scanner_socket and not self.scanner_socket.is_absolute():
            raise ValueError("CLAMD_SOCKET must be absolute")
        if self.metrics_token and (
            len(self.metrics_token) < 32
            or not self.metrics_token.isascii()
            or any(c.isspace() for c in self.metrics_token)
        ):
            raise ValueError("METRICS_TOKEN must contain at least 32 ASCII characters without spaces")
        if self.environment == "production":
            if not (self.database_url.strip() and self.bucket.strip()):
                raise ValueError("Production requires DATABASE_URL and STORAGE_BUCKET")
            if min(len(self.jwt_secret.strip().encode()), len(self.refresh_secret.strip().encode())) < 32:
                raise ValueError("Production requires JWT_SECRET and JWT_REFRESH_SECRET of at least 32 bytes")
            keys = [
                k
                for k in (
                    self.jwt_secret,
                    self.refresh_secret,
                    self.previous_secret,
                    self.previous_refresh_secret,
                    self.metrics_token,
                )
                if k
            ]
            if any(len(k.strip().encode()) < 32 for k in keys):
                raise ValueError("Previous signing keys must also contain at least 32 bytes")
            if len(set(keys)) != len(keys):
                raise ValueError("Use separate signing keys for access and refresh")
        for key in ("jwt_secret", "refresh_secret"):
            if not getattr(self, key):
                object.__setattr__(self, key, secrets.token_urlsafe(48))

    @classmethod
    def from_env(cls) -> "Settings":
        policy = os.getenv("DOCUMENT_SCAN_POLICY", "")
        if policy and policy not in ("required", "private-only"):
            raise ValueError("Invalid DOCUMENT_SCAN_POLICY")
        if policy == "required" and not os.getenv("CLAMD_SOCKET"):
            raise ValueError("Scanning requires CLAMD_SOCKET")
        read = first_env("LATTICE_DOCUMENT_READ", default="false").lower()
        if read not in ("true", "false"):
            raise ValueError("LATTICE_DOCUMENT_READ must be true or false")
        return cls(
            previous_secret=os.getenv("JWT_PREVIOUS_SECRET", ""),
            previous_refresh_secret=os.getenv("JWT_PREVIOUS_REFRESH_SECRET", ""),
            metrics_token=os.getenv("METRICS_TOKEN", ""),
            scanner_socket=Path(os.environ["CLAMD_SOCKET"]) if os.getenv("CLAMD_SOCKET") else None,
            document_read=read == "true",
            max_concurrent_uploads=int(first_env("MAX_CONCURRENT_UPLOADS", default="4")),
            blacklist_max_stale_seconds=int(first_env("BLACKLIST_MAX_STALE_SECONDS", default="300")),
            environment=os.getenv("LATTICE_ENV", "development"),
            title=first_env("PROJECT_NAME", default="lattice-py"),
            jwt_secret=os.getenv("JWT_SECRET", ""),
            refresh_secret=os.getenv("JWT_REFRESH_SECRET", ""),
            database_url=os.getenv("DATABASE_URL", ""),
            mongo_url=os.getenv("MONGO_URL", ""),
            redis_url=os.getenv("REDIS_URL", ""),
            rate_limit_url=first_env("RATE_LIMIT_REDIS_URL", "REDIS_URL", default=""),
            bucket=os.getenv("STORAGE_BUCKET", ""),
            local_directory=Path(first_env("LOCAL_DOCUMENT_DIR", default=".local/documents")),
        )
