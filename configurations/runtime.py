"""Define settings behavior for IConfiguration.

Import Settings from configurations.runtime.

Class:
    Settings: Define settings behavior for IConfiguration.

Method:
    None.

Var:
    None.

Example:
    >>> from configurations.runtime import Settings
    >>> callable(Settings.from_env)
    True
"""

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

from configurations.abstraction import IConfiguration
from constants.middleware.compression import Compression
from utilities.env import first_env


@dataclass(frozen=True)
class Settings(IConfiguration):
    """Define settings behavior for IConfiguration.

    Attributes:
        environment (str): Environment.
        title (str): Title.
        jwt_secret (str): Jwt secret.
        refresh_secret (str): Refresh secret.
        previous_secret (str): Previous secret.
        previous_refresh_secret (str): Previous refresh secret.
        metrics_token (str): Metrics token.
        scanner_socket (Path | None): Scanner socket.
        document_read (bool): Document read.
        max_concurrent_uploads (int): Max concurrent uploads.
        blacklist_max_stale_seconds (int): Blacklist max stale seconds.
        database_url (str): Database url.
        mongo_url (str): Mongo url.
        redis_url (str): Redis url.
        rate_limit_url (str): Rate limit url.
        bucket (str): Object storage bucket.
        local_directory (Path): Local directory.
        max_in_flight (int): Active HTTP handlers per worker.
        read_timeout_seconds (int): Time to headers for GET and HEAD, zero disables it.
        adaptive_target_ms (int): Read latency target, zero preserves fixed capacity.
        max_connections (int): Accepted sockets per worker.
        http_compression (str): Ordered response encodings, off or identity.
        http_compression_min_bytes (int): Minimum buffered response size.

    Methods:
        from_env() ('Settings'): Load Settings settings from the environment.

    Example:
        >>> from configurations.runtime import Settings
        >>> callable(Settings.from_env)
        True
    """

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
    max_in_flight: int = 64
    max_connections: int = 512
    read_timeout_seconds: int = 30
    adaptive_target_ms: int = 0
    http_compression: str = Compression.DEFAULT
    http_compression_min_bytes: int = Compression.MINIMUM_BYTES

    def __post_init__(self) -> None:
        """Process post init for Settings.

        Args:
            None.

        Returns:
            None.

        Raises:
            ValueError: LATTICE_ENV must be production or development. Invalid upload concurrency or blacklist age limit. CLAMD_SOCKET must be absolute. METRICS_TOKEN must contain at least 32 ASCII characters without spaces. Production requires DATABASE_URL and STORAGE_BUCKET. Production requires JWT_SECRET and JWT_REFRESH_SECRET of at least 32 bytes. Previous signing keys must also contain at least 32 bytes. Use separate signing keys for access and refresh.
        """
        Compression.order(self.http_compression, self.http_compression_min_bytes)
        if self.environment not in ("production", "development"):
            raise ValueError("LATTICE_ENV must be production or development")
        if not 1 <= self.max_concurrent_uploads <= 128 or self.blacklist_max_stale_seconds < 1:
            raise ValueError("Invalid upload concurrency or blacklist age limit")
        if type(self.max_in_flight) is not int or type(self.max_connections) is not int:
            raise ValueError("HTTP admission limits must be integers")
        if not 1 <= self.max_in_flight <= self.max_connections:
            raise ValueError("Expected 1 <= LATTICE_MAX_IN_FLIGHT <= LATTICE_MAX_CONNECTIONS")
        if type(self.read_timeout_seconds) is not int or not 0 <= self.read_timeout_seconds <= 3600:
            raise ValueError("HTTP_READ_TIMEOUT_SECONDS must be 0–3600")
        if type(self.adaptive_target_ms) is not int or not 0 <= self.adaptive_target_ms <= 60000:
            raise ValueError("HTTP_ADAPTIVE_TARGET_MS must be 0–60000")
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
        """Load Settings settings from the environment.

        Args:
            None.

        Returns:
            'Settings': From env result for Settings.

        Raises:
            ValueError: Invalid DOCUMENT_SCAN_POLICY. Scanning requires CLAMD_SOCKET. LATTICE_DOCUMENT_READ must be true or false.
        """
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
            http_compression=os.getenv("HTTP_COMPRESSION", Compression.DEFAULT),
            http_compression_min_bytes=int(
                os.getenv("HTTP_COMPRESSION_MIN_BYTES", str(Compression.MINIMUM_BYTES))
            ),
            read_timeout_seconds=int(os.getenv("HTTP_READ_TIMEOUT_SECONDS", "30")),
            adaptive_target_ms=int(os.getenv("HTTP_ADAPTIVE_TARGET_MS", "0")),
            max_in_flight=int(first_env("LATTICE_MAX_IN_FLIGHT", default="64")),
            max_connections=int(first_env("LATTICE_MAX_CONNECTIONS", default="512")),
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
