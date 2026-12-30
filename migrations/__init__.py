"""Apply numbered, immutable PostgreSQL scripts in a single transaction."""

import re
from hashlib import sha256
from importlib.resources import files

from sqlalchemy import text

from migrations.abstraction import IMigration
from utilities.database.postgres import PostgresDatabaseUtility


def _scripts() -> dict[str, str]:
    scripts = sorted(
        (file for file in files(__package__).iterdir() if file.name.endswith(".sql")),
        key=lambda file: file.name,
    )
    if not scripts:
        raise RuntimeError("No migration scripts were packaged")
    for version, script in enumerate(scripts, start=1):
        if not re.fullmatch(rf"{version:04d}_[a-z0-9_]+\.sql", script.name):
            raise RuntimeError(f"Expected migration {version:04d}, found {script.name}")
    return {script.name: script.read_text(encoding="utf-8") for script in scripts}


def checksums() -> dict[str, str]:
    """The packaged history, in the order and form recorded in public.lattice_migrations."""
    return {name: sha256(sql.encode()).hexdigest() for name, sql in _scripts().items()}


async def migrate(database: PostgresDatabaseUtility) -> list[str]:
    scripts = _scripts()
    checksums = {name: sha256(sql.encode()).hexdigest() for name, sql in scripts.items()}
    async with database.transaction() as connection:
        # Serialize deployment jobs before creating or consulting the history table.
        await connection.exec_driver_sql("SELECT pg_advisory_xact_lock(hashtext('lattice.migrations'))")
        await connection.exec_driver_sql(
            """CREATE TABLE IF NOT EXISTS public.lattice_migrations (
                version TEXT PRIMARY KEY,
                checksum TEXT NOT NULL,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )"""
        )
        result = await connection.exec_driver_sql(
            "SELECT version, checksum FROM public.lattice_migrations ORDER BY version"
        )
        applied = [(name, checksum) for name, checksum in result]
        if applied != list(checksums.items())[: len(applied)]:
            raise RuntimeError(
                "Migration history differs from the packaged SQL. Restore the original scripts."
            )
        pending = list(scripts)[len(applied) :]
        # asyncpg accepts multi-statement scripts without splitting comments or function bodies.
        raw = await connection.get_raw_connection()
        for name in pending:
            await raw.driver_connection.execute(scripts[name])
            await connection.execute(
                text("INSERT INTO public.lattice_migrations(version, checksum) VALUES (:name, :checksum)"),
                {"name": name, "checksum": checksums[name]},
            )
        return pending


__all__ = ["IMigration"]
