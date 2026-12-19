from abc import ABC, abstractmethod
from typing import Any

from abstractions.abstraction import ILayer


class RepositoryLayer(ILayer, ABC):
    @abstractmethod
    def find_by_id(self, entity_id: int) -> Any | None:
        pass

    @abstractmethod
    def find_by_urn(self, urn: str) -> Any | None:
        pass

    def check_ownership(self, entity_id: int, user_id: int, tenant_id: int) -> bool:
        return False

    def fetch(
        self,
        pk_value: Any,
        *,
        check_ownership: bool = False,
        user_id: int | None = None,
        tenant_id: int | None = None,
    ) -> Any | None:
        if check_ownership and (user_id is None or tenant_id is None):
            return None
        row = self.find_by_id(pk_value) if isinstance(pk_value, int) else self.find_by_urn(pk_value)
        if row is None or not check_ownership:
            return row
        return row if self.check_ownership(row.id, user_id, tenant_id) else None

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
