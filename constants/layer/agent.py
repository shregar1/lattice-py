from constants.layer.abstraction import ILayerConstant


class Agent(ILayerConstant):
    # Add each agent here. The value is the name itself.

    @property
    def entity(self) -> str:
        return type(self).__name__
