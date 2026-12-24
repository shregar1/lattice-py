from abc import abstractmethod

from utilities.abstraction import IUtility


class ICompressionUtility(IUtility):
    @property
    @abstractmethod
    def entity(self) -> str:
        pass
