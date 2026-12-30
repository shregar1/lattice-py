"""Define repository abstractions types.

Import RepositoryLayer, SQLRepositoryLayer from abstractions.repository.

Class:
    RepositoryLayer: Common context shared by all repositories.
    SQLRepositoryLayer: Provide common behavior for the SQL repository layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.repository import RepositoryLayer
    >>> RepositoryLayer.__name__
    'RepositoryLayer'
"""

from abc import ABC, abstractmethod
from typing import Any

from abstractions.abstraction import ILayer
from abstractions.model import ModelLayer


class RepositoryLayer(ILayer):
    """Common context shared by all repositories.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.repository import RepositoryLayer
        >>> RepositoryLayer.__name__
        'RepositoryLayer'
    """


class SQLRepositoryLayer(RepositoryLayer, ABC):
    """Provide common behavior for the SQL repository layer.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        find_by_id(entity_id) (Any | None): Find by id.
        find_by_urn(urn) (Any | None): Find by urn.
        check_ownership(entity_id, user_id, tenant_id) (bool): Check ownership.
        fetch(pk_value, *, check_ownership=False, user_id=None, tenant_id=None) (Any | None): Fetch SQL repository layer.

    Example:
        >>> from abstractions.repository import SQLRepositoryLayer
        >>> from inspect import signature
        >>> 'entity_id' in signature(SQLRepositoryLayer.find_by_id).parameters
        True
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize SQLRepositoryLayer with args, kwargs.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        # Any number of models can be passed by name: order=Order becomes self.order.
        for name, value in kwargs.items():
            if isinstance(value, type) and issubclass(value, ModelLayer):
                setattr(self, name, value)

    @abstractmethod
    async def find_by_id(self, entity_id: int) -> Any | None:
        """Find by id.

        Args:
            entity_id (int): Identifier for the entity.

        Returns:
            Any | None: By id returned to the caller.

        Raises:
            None.
        """

    @abstractmethod
    async def find_by_urn(self, urn: str) -> Any | None:
        """Find by urn.

        Args:
            urn (str): Stable resource or transaction identifier.

        Returns:
            Any | None: By urn returned to the caller.

        Raises:
            None.
        """

    async def check_ownership(self, entity_id: int, user_id: int, tenant_id: int) -> bool:
        """Check ownership.

        Args:
            entity_id (int): Identifier for the entity.
            user_id (int): Internal account identifier.
            tenant_id (int): Identifier for the tenant.

        Returns:
            bool: Whether the check ownership check succeeds.

        Raises:
            None.
        """
        return False

    async def fetch(
        self,
        pk_value: Any,
        *,
        check_ownership: bool = False,
        user_id: int | None = None,
        tenant_id: int | None = None,
    ) -> Any | None:
        """Fetch SQL repository layer.

        Args:
            pk_value (Any): Pk value.
            check_ownership (bool): Check ownership.
            user_id (int | None): Internal account identifier.
            tenant_id (int | None): Identifier for the tenant.

        Returns:
            Any | None: Fetch result for SQLRepositoryLayer.

        Raises:
            None.
        """
        if check_ownership and (user_id is None or tenant_id is None):
            return None
        by_id = isinstance(pk_value, int)
        row = await (self.find_by_id(pk_value) if by_id else self.find_by_urn(pk_value))
        if row is None or not check_ownership:
            return row
        return row if await self.check_ownership(row.id, user_id, tenant_id) else None

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
