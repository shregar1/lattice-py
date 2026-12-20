from typing import Any

from abstractions.agent import AgentLayer
from factories.abstraction import IFactory


class AgentFactory(IFactory[AgentLayer]):
    # Add each agent here under its name in constants/layer/agent.py.
    def registry(self) -> dict[str, type[Any]]:
        return {}
