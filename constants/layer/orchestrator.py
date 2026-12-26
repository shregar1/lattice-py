from constants.layer.abstraction import ILayerConstant


class Orchestrator(ILayerConstant):
    UPLOAD = "UPLOAD"

    @property
    def entity(self) -> str:
        return type(self).__name__
