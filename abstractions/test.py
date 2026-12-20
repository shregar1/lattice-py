from abc import ABC, abstractmethod


class TestLayer(ABC):
    # No constructor here: pytest does not collect test classes that have one.
    @property
    @abstractmethod
    def entity(self) -> str:
        pass
