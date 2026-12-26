"""Restrict deployment and recovery to one unambiguous PostgreSQL destination."""

import re
from dataclasses import dataclass
from ipaddress import IPv6Address
from pathlib import PurePosixPath
from urllib.parse import parse_qsl, urlsplit

from sqlalchemy import make_url
from sqlalchemy.exc import ArgumentError


@dataclass(frozen=True)
class PostgresTarget:
    host: str
    port: int
    database: str


def _target(url: str) -> PostgresTarget:
    if not url or not url.isprintable() or "#" in url:
        raise ValueError
    parsed = urlsplit(url)
    if parsed.scheme not in {"postgres", "postgresql", "postgresql+asyncpg"}:
        raise ValueError
    if parsed.netloc.count("@") > 1 or not re.fullmatch(r"/[A-Za-z0-9_-]+", parsed.path):
        raise ValueError
    options = parse_qsl(parsed.query, keep_blank_values=True, strict_parsing=True)
    query = dict(options)
    if len(query) != len(options) or set(query) - {"host", "port", "ssl", "sslmode"}:
        raise ValueError
    if "ssl" in query and "sslmode" in query:
        raise ValueError
    if query.get("sslmode", query.get("ssl", "prefer")) not in {
        "disable",
        "allow",
        "prefer",
        "require",
        "verify-ca",
        "verify-full",
    }:
        raise ValueError

    address = make_url(url)
    if address.database != parsed.path[1:] or dict(address.query) != query:
        raise ValueError
    authority = parsed.netloc.rpartition("@")[2]
    if "host" in query:
        host = query["host"]
        if (
            authority
            or address.host
            or address.port is not None
            or "port" not in query
            or not host.startswith("/")
            or host.startswith("//")
            or "," in host
            or not host.isprintable()
            or ".." in PurePosixPath(host).parts
        ):
            raise ValueError
        port = query["port"]
    else:
        if not parsed.hostname or "port" in query or authority.endswith(":"):
            raise ValueError
        host = parsed.hostname
        if not address.host or host != address.host.lower() or parsed.port != address.port:
            raise ValueError
        if ":" in host:
            if "%" in host:
                raise ValueError
            host = IPv6Address(host).compressed
        elif not re.fullmatch(r"[a-z0-9._-]+", host):
            raise ValueError
        port = str(parsed.port if parsed.port is not None else 5432)
    if not re.fullmatch("[0-9]{1,5}", port) or not 1 <= int(port) <= 65535:
        raise ValueError
    return PostgresTarget(host, int(port), address.database)


def postgres_target(url: str) -> PostgresTarget:
    """Compare host, port and database while allowing distinct runtime and migration roles."""
    try:
        return _target(url)
    except (ArgumentError, TypeError, ValueError, UnicodeError):
        # URL parser failures can contain the full credential-bearing input.
        raise ValueError("Specify one explicit PostgreSQL host and database, or a socket with port") from None


def postgres_url(url: str) -> str:
    """Explicitly pin TCP's default port so neither asyncpg nor libpq can inherit PGPORT."""
    target = postgres_target(url)
    parsed = make_url(url)
    if parsed.host and parsed.port is None:
        return parsed.set(port=target.port).render_as_string(hide_password=False)
    return url
