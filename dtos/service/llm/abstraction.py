from dtos.service.abstraction import IServiceDTO


class ILLMServiceDTO(IServiceDTO):
    @property
    def entity(self) -> str:
        return type(self).__name__
