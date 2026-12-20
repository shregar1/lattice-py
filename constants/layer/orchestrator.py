from constants.layer.abstraction import ILayerConstant


class Orchestrator(ILayerConstant):
    # Add each orchestrator here. The value is the name itself.

    @property
    def entity(self) -> str:
        return type(self).__name__
