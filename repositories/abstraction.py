"""Define the common interface for repositories.

Extend IRepository when adding implementations to repositories.

Class:
    IRepository: Common interface for repositories.
    ISQLRepository: Define the shared SQL repository contract.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.abstraction import IRepository
    >>> IRepository.__name__
    'IRepository'
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Any
from uuid import UUID

from fastapi import Depends
from sqlalchemy import (
    ColumnElement,
    Executable,
    Select,
    TextClause,
    Uuid,
    and_,
    func,
    literal,
    not_,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.sql import visitors

from abstractions.repository import RepositoryLayer, SQLRepositoryLayer
from constants.exception import ExceptionMessage
from constants.layer.utility import Utility
from dependencies.exception import ExceptionDependency
from dependencies.utility import UtilityDependency
from dtos.abstraction import IDTO
from exceptions.app import ForbiddenException
from models.abstraction import IModel
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.request.context import get_request_context

_POSTGRES = Depends(UtilityDependency(key=Utility.POSTGRES_DATABASE))


# For a table in Postgres. Pass the table's own model as model, and any others it joins by name.
class IRepository(RepositoryLayer):
    """Common interface for repositories.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from repositories.abstraction import IRepository
        >>> IRepository.__name__
        'IRepository'
    """


class ISQLRepository(SQLRepositoryLayer, IRepository):
    """Define the shared SQL repository contract.

    Attributes:
        model (type[IModel]): Model type used to represent stored records.
        postgres_database (PostgresDatabaseUtility): Injected postgres database utility.

    Methods:
        run_query(query, output=None) (list[Any]): Run query.
        find_by_id(entity_id) (Any | None): Find by id.
        find_by_urn(urn) (Any | None): Find by urn.
        lock(entity_id) (Any | None): Lock ISQL repository.
        patch(entity_id, values) (Any | None): Return patch for ISQLRepository.
        save_for_owner(owner, owner_id, values) (Any): Save for owner.
        owned_page(user_id, tenant_id, limit, offset, where=..., **filters) (tuple[list[Any], int]): Return owned page for ISQLRepository.

    Example:
        >>> from repositories.abstraction import ISQLRepository
        >>> from inspect import signature
        >>> 'query' in signature(ISQLRepository.run_query).parameters
        True
    """

    def __init__(
        self,
        model: type[IModel],
        *args: Any,
        postgres_database: PostgresDatabaseUtility = _POSTGRES,
        **kwargs: Any,
    ) -> None:
        """Initialize ISQLRepository.

        Args:
            model (type[IModel]): Model type used to represent stored records.
            args (Any): Additional positional arguments.
            postgres_database (PostgresDatabaseUtility): Injected postgres database utility.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            TypeError: Model. name needs a __tablename__.
        """
        super().__init__(*args, **kwargs)
        if model.__table__ is None:
            raise TypeError(f"{model.__name__} needs a __tablename__")
        self.model = model
        self.postgres_database = postgres_database

    # Says whose a row is, for tables that hold personal records. None: the table is not personal.
    # A read passes the columns of the table, and a write the values about to be saved.
    def _belongs_to(self, row: Mapping[str, Any], user_urn: str) -> ColumnElement[bool] | None:
        """Return belongs to for ISQLRepository.

        Args:
            row (Mapping[str, Any]): Row.
            user_urn (str): Stable identifier of the authenticated user.

        Returns:
            ColumnElement[bool] | None: Belongs to result for ISQLRepository.

        Raises:
            None.
        """
        return None

    # Who may change a row. Some tables can be read by more people than may change them.
    def _editable_by(self, row: Mapping[str, Any], user_urn: str) -> ColumnElement[bool] | None:
        """Return editable by for ISQLRepository.

        Args:
            row (Mapping[str, Any]): Row.
            user_urn (str): Stable identifier of the authenticated user.

        Returns:
            ColumnElement[bool] | None: Editable by result for ISQLRepository.

        Raises:
            None.
        """
        return self._belongs_to(row, user_urn)

    # Nobody is signed in while signing in or registering, nor in a worker, so no rule applies.
    def _rule(
        self,
        allows: Callable[..., ColumnElement[bool] | None],
        row: Mapping[str, Any] | None = None,
    ) -> list[ColumnElement[bool]]:
        """Return rule for ISQLRepository.

        Args:
            allows (Callable[..., ColumnElement[bool] | None]): Allows.
            row (Mapping[str, Any] | None): Row.

        Returns:
            list[ColumnElement[bool]]: Rule result for ISQLRepository.

        Raises:
            None.
        """
        user_urn = get_request_context("user_urn")
        if not user_urn:
            return []
        rule = allows(self.model.__table__.c if row is None else row, str(user_urn))
        return [] if rule is None else [rule]

    # Stops a row being saved for somebody else.
    async def _assert_editable(self, values: Mapping[str, Any]) -> None:
        """Assert editable.

        Args:
            values (Mapping[str, Any]): Values.

        Returns:
            None.

        Raises:
            ForbiddenException: When not allowed evaluates to true.
        """
        row = {
            column.name: literal(values.get(column.name), column.type.kind)
            for column in self.model.__table__.c
        }
        rule = self._rule(self._editable_by, row)
        if not rule:
            return
        async with self.postgres_database.transaction() as connection:
            allowed = (await connection.execute(select(and_(*rule)))).scalar_one()
        if not allowed:
            raise ExceptionDependency.create(ForbiddenException, ExceptionMessage.FORBIDDEN)

    # Rows come back as the model, or as output when the query picks other columns.
    async def run_query(self, query: Executable, output: type[IDTO] | None = None) -> list[Any]:
        """Run query.

        Args:
            query (Executable): Query.
            output (type[IDTO] | None): Output.

        Returns:
            list[Any]: Run query result for ISQLRepository.

        Raises:
            ValueError: Self.model. name needs every column; pass output to use a DTO. Missing: ', '.join(sorted(missing)).
        """
        self._refuse_text(query)
        # Built before the transaction ends, so a result we cannot use also undoes the write.
        async with self.postgres_database.transaction() as connection:
            result = await connection.execute(query)
            if output is None:
                missing = {column.name for column in self.model.__table__.c} - set(result.keys())
                if missing:
                    # A missing column would get its default, which looks like real data.
                    raise ValueError(
                        f"{self.model.__name__} needs every column; pass output to use a DTO. "
                        f"Missing: {', '.join(sorted(missing))}"
                    )
            return [(output or self.model).model_validate(dict(row)) for row in result.mappings()]

    async def find_by_id(self, entity_id: int) -> Any | None:
        """Find by id.

        Args:
            entity_id (int): Identifier for the entity.

        Returns:
            Any | None: By id returned to the caller.

        Raises:
            None.
        """
        return await self._find("id", entity_id)

    async def find_by_urn(self, urn: str) -> Any | None:
        """Find by urn.

        Args:
            urn (str): Stable resource or transaction identifier.

        Returns:
            Any | None: By urn returned to the caller.

        Raises:
            None.
        """
        value: Any = urn
        if isinstance(self.model.__table__.c.urn.type.kind, Uuid):
            try:
                value = UUID(str(urn))
            except ValueError:
                return None
        return await self._find("urn", value)

    async def _find(self, column: str, value: Any) -> Any | None:
        """Find ISQL repository.

        Args:
            column (str): Column.
            value (Any): Value to process.

        Returns:
            Any | None: Find result for ISQLRepository.

        Raises:
            None.
        """
        table = self.model.__table__
        conditions = [table.c[column] == value, *self._rule(self._belongs_to)]
        query = select(table).where(*conditions).limit(1)
        rows = await self.run_query(
            query=query,
        )
        return rows[0] if rows else None

    # Reads the latest row and keeps others from changing it until the open transaction ends.
    async def lock(self, entity_id: int) -> Any | None:
        """Lock ISQL repository.

        Args:
            entity_id (int): Identifier for the entity.

        Returns:
            Any | None: Lock result for ISQLRepository.

        Raises:
            RuntimeError: Use lock() inside async with postgres_database.transaction().
        """
        if self.postgres_database.current_connection is None:
            raise RuntimeError("Use lock() inside async with postgres_database.transaction()")
        table = self.model.__table__
        conditions = [table.c.id == entity_id, *self._rule(self._belongs_to)]
        query = select(table).where(*conditions).with_for_update()
        rows = await self.run_query(
            query=query,
        )
        return rows[0] if rows else None

    # Writes only these fields, so a None clears one. Returns None when the row is gone.
    async def patch(self, entity_id: int, values: dict[str, Any]) -> Any | None:
        """Return patch for ISQLRepository.

        Args:
            entity_id (int): Identifier for the entity.
            values (dict[str, Any]): Values.

        Returns:
            Any | None: Patch result for ISQLRepository.

        Raises:
            None.
        """
        table = self.model.__table__
        conditions = [table.c.id == entity_id, *self._rule(self._editable_by)]
        if "is_deleted" in table.c:
            conditions.append(not_(table.c.is_deleted))
        query = update(table).where(*conditions).values(values).returning(*table.c)
        rows = await self.run_query(
            query=query,
        )
        return rows[0] if rows else None

    # For a table with one row per owner. Only the given fields change, and a deleted row comes back.
    async def save_for_owner(self, owner: str, owner_id: int, values: dict[str, Any]) -> Any:
        """Save for owner.

        Args:
            owner (str): Principal or squad responsible for this resource.
            owner_id (int): Identifier for the owner.
            values (dict[str, Any]): Values.

        Returns:
            Any: Save for owner result for ISQLRepository.

        Raises:
            ValueError: Pass the owner only through owner_id.
        """
        table = self.model.__table__
        if owner in values:
            raise ValueError("Pass the owner only through owner_id")
        row = {owner: owner_id, **values}
        statement = insert(table).values(row)
        changes: dict[str, Any] = {name: statement.excluded[name] for name in values}
        if "is_deleted" in table.c:
            changes["is_deleted"] = False
        if "updated_at" in table.c:
            changes["updated_at"] = func.now()
        query = statement.on_conflict_do_update(
            index_elements=[table.c[owner]],
            set_=changes,
        ).returning(*table.c)
        async with self.postgres_database.transaction():
            await self._assert_editable(values=row)
            rows = await self.run_query(query=query)
        return rows[0]

    # For check_ownership: true when the query finds a row.
    async def _is_owned(self, query: Select[Any]) -> bool:
        """Return is owned for ISQLRepository.

        Args:
            query (Select[Any]): Query.

        Returns:
            bool: Whether the is owned check succeeds.

        Raises:
            None.
        """
        self._refuse_text(query)
        async with self.postgres_database.transaction() as connection:
            return bool((await connection.execute(select(query.exists()))).scalar_one())

    # The ids of every row this account owns. owned_page needs it.
    def _owned(self, user_id: int, tenant_id: int) -> Select[Any]:
        """Return owned for ISQLRepository.

        Args:
            user_id (int): Internal account identifier.
            tenant_id (int): Identifier for the tenant.

        Returns:
            Select[Any]: Owned result for ISQLRepository.

        Raises:
            NotImplementedError: Self.entity does not say who owns a row.
        """
        raise NotImplementedError(f"{self.entity} does not say who owns a row")

    # The ids of every row this account may read. Override it when some accounts read more than they own.
    def _readable(self, user_id: int, tenant_id: int) -> Select[Any]:
        """Return readable for ISQLRepository.

        Args:
            user_id (int): Internal account identifier.
            tenant_id (int): Identifier for the tenant.

        Returns:
            Select[Any]: Readable result for ISQLRepository.

        Raises:
            None.
        """
        return self._owned(user_id, tenant_id)

    # The order of owned_page: newest first. End an override with the id, so no row is on two pages.
    def _page_order(self) -> tuple[ColumnElement[Any], ...]:
        """Return page order for ISQLRepository.

        Args:
            None.

        Returns:
            tuple[ColumnElement[Any], ...]: Page order result for ISQLRepository.

        Raises:
            None.
        """
        return (self.model.__table__.c.id.desc(),)

    # One page of the rows the account may read, and how many there are in all.
    async def owned_page(
        self,
        user_id: int,
        tenant_id: int,
        limit: int,
        offset: int,
        where: Sequence[ColumnElement[bool]] = (),
        **filters: Any,
    ) -> tuple[list[Any], int]:
        """Return owned page for ISQLRepository.

        Args:
            user_id (int): Internal account identifier.
            tenant_id (int): Identifier for the tenant.
            limit (int): Upper bound enforced by the operation.
            offset (int): Starting position for the requested range.
            where (Sequence[ColumnElement[bool]]): Where.
            filters (Any): Filters.

        Returns:
            tuple[list[Any], int]: Owned page result for ISQLRepository.

        Raises:
            None.
        """
        table = self.model.__table__
        conditions = [
            table.c.id.in_(self._readable(user_id, tenant_id).correlate(None)),
            *where,
            *(table.c[name] == value for name, value in filters.items()),
        ]
        if "is_deleted" in table.c:
            conditions.append(not_(table.c.is_deleted))
        count = select(func.count()).select_from(table).where(*conditions)
        page = select(table).where(*conditions).order_by(*self._page_order()).limit(limit).offset(offset)
        self._refuse_text(count)
        async with self.postgres_database.transaction() as connection:
            total = (await connection.execute(count)).scalar_one()
            return await self.run_query(query=page), int(total)

    # SQLAlchemy turns every value into a parameter; only hand-written SQL can let one through.
    @staticmethod
    def _refuse_text(query: Executable) -> None:
        """Refuse text.

        Args:
            query (Executable): Query.

        Returns:
            None.

        Raises:
            ValueError: Query may not contain text(); build it with SQLAlchemy.
        """
        if any(isinstance(part, TextClause) for part in visitors.iterate(query)):
            raise ValueError("query may not contain text(); build it with SQLAlchemy")
