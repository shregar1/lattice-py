"""Declare middleware log models values.

Import metadata, urn, transaction_log from models.middleware_log.

Class:
    None.

Method:
    None.

Var:
    metadata (MetaData): Additional properties stored with the record.
    urn (Any): Stable resource or transaction identifier.
    transaction_log (Table): Transaction log.
    staff_access_log (Table): Staff access log.

Example:
    >>> from models.middleware_log import metadata
"""

from sqlalchemy import Column, DateTime, Float, Integer, MetaData, Table, Text, Uuid, func

metadata = MetaData(schema="public")
urn = Uuid(as_uuid=False).with_variant(Text(), "sqlite")

transaction_log = Table(
    "transaction_log",
    metadata,
    Column("transaction_urn", urn, primary_key=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("method", Text, nullable=False),
    Column("route", Text, nullable=False),
    Column("status", Integer, nullable=False),
    Column("elapsed_ms", Float, nullable=False),
    Column("user_urn", Text),
    Column("tenant_urn", Text),
)

staff_access_log = Table(
    "staff_access_log",
    metadata,
    Column("transaction_urn", urn, primary_key=True),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("api_name", Text, nullable=False),
    Column("data_kind", Text, nullable=False),
    Column("record_urn", urn, nullable=False),
    Column("user_urn", Text, nullable=False),
    Column("tenant_urn", Text),
    Column("ip_address", Text, nullable=False),
)
