from constants.layer.abstraction import ILayerConstant


class Service(ILayerConstant):
    # Add each service here. The value is the name itself.

    @property
    def entity(self) -> str:
        return type(self).__name__
