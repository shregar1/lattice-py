"""Test postgres target behavior.

Run these cases with python -m pytest tests/test_postgres_target.py.

Class:
    None.

Method:
    test_role_changes_preserve_canonical_destination(monkeypatch, tmp_path) (None): Verify that role changes preserve canonical destination.
    test_invalid_or_ambiguous_urls_are_rejected_without_credentials(url) (None): Verify that invalid or ambiguous urls are rejected without credentials.

Var:
    None.

Example:
    None.
"""

import pytest

from migrations.__main__ import migration_url
from utilities.database.target import PostgresTarget, postgres_target, postgres_url


def test_role_changes_preserve_canonical_destination(monkeypatch, tmp_path):
    """Verify that role changes preserve canonical destination.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("PGPORT", "5555")
    url = "postgresql://app:pass%40word@DB.test/documents?sslmode=require"
    assert postgres_target(url) == PostgresTarget("db.test", 5432, "documents")
    assert postgres_target(postgres_url(url)) == postgres_target(url)
    assert "5432" in postgres_url(url)
    assert postgres_target("postgresql://[::1]/docs").host == "::1"
    socket = "postgresql://admin@/test?host=%2Fprivate%2Ftmp%2Fpg&port=5434"
    assert postgres_target(socket) == PostgresTarget("/private/tmp/pg", 5434, "test")
    assert postgres_url(socket) == socket
    runtime = tmp_path / "runtime.env"
    runtime.write_text(f"LATTICE_STAGE=staging\nDATABASE_URL={url}")
    migration = tmp_path / "migration.env"
    url = "postgresql://migrator@db.test:5432/documents"
    migration.write_text(f"LATTICE_STAGE=staging\nDATABASE_URL={url}")
    assert migration_url(migration, runtime, "staging") == url
    with pytest.raises(ValueError, match="stage"):
        migration_url(migration, runtime, "production")
    for url in (
        "postgresql://other/documents",
        "postgresql://db.test:5433/documents",
        "postgresql://db.test/other",
    ):
        migration.write_text(f"LATTICE_STAGE=staging\nDATABASE_URL={url}")
        with pytest.raises(ValueError, match="targets"):
            migration_url(migration, runtime, "staging")


@pytest.mark.parametrize(
    "url",
    [
        "",
        "mysql://host/db",
        "postgresql:///db",
        "postgresql://db",
        "postgresql://a,b/test",
        "postgresql://host:0/db",
        "postgresql://host:99999/db",
        "postgresql://host:/db",
        "postgresql://host/db?host=/tmp&port=5432",
        "postgresql://host:5432/db?port=1234",
        "postgresql://host/db?database=other",
        "postgresql://host/db?dbname=other",
        "postgresql://host/db?server_settings=other",
        "postgresql://host/db?user=other",
        "postgresql://host/db?ssl=require&sslmode=require",
        "postgresql://host/db?hostaddr=1.2.3.4",
        "postgresql:///db?host=/tmp",
        "postgresql:///db?host=local&port=5432",
        "postgresql:///db?host=/tmp&host=/var&port=5432",
        "postgresql:///db?host=/tmp&port=5555&port=5432",
        "postgresql:///db?host=/tmp,/var&port=5432",
        "postgresql://user:secret-value@bad:port/db",
    ],
)
def test_invalid_or_ambiguous_urls_are_rejected_without_credentials(url):
    """Verify that invalid or ambiguous urls are rejected without credentials.

    Args:
        url (str): Destination or resource address.

    Returns:
        None.

    Raises:
        None.
    """
    with pytest.raises(ValueError) as caught:
        postgres_target(url)
    assert "secret-value" not in str(caught.value)
