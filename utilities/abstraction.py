from abstractions.utility import UtilityLayer


class IUtility(UtilityLayer):
    @property
    def entity(self) -> str:
        return type(self).__name__
