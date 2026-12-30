from abc import ABC, abstractmethod
from typing import Any

from abstractions.abstraction import ILayer
from abstractions.model import ModelLayer


class RepositoryLayer(ILayer):
    """Common context shared by all repositories."""


class SQLRepositoryLayer(RepositoryLayer, ABC):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # Any number of models can be passed by name: order=Order becomes self.order.
        for name, value in kwargs.items():
            if isinstance(value, type) and issubclass(value, ModelLayer):
                setattr(self, name, value)

    @abstractmethod
    async def find_by_id(self, entity_id: int) -> Any | None:
        pass

    @abstractmethod
    async def find_by_urn(self, urn: str) -> Any | None:
        pass

    async def check_ownership(self, entity_id: int, user_id: int, tenant_id: int) -> bool:
        return False

    async def fetch(
        self,
        pk_value: Any,
        *,
        check_ownership: bool = False,
        user_id: int | None = None,
        tenant_id: int | None = None,
    ) -> Any | None:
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
        pass
