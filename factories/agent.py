from typing import Any

from agents import IAgent
from factories.abstraction import IFactory


class AgentFactory(IFactory[IAgent]):
    # Add each agent here under the name used to ask for it.
    def registry(self) -> dict[str, type[Any]]:
        return {}
