from starlette.datastructures import State

from services.abstraction import IService


class ReadinessService(IService):
    def __init__(self, state: State) -> None:
        super().__init__()
        self.state = state

    async def check(self) -> bool:
        state = self.state
        available = state.blacklist.ready and await state.storage.ready()
        if available:
            available = await state.logs.ready()
        if available and state.scanner is not None:
            available = await state.scanner.ready()
        if available and state.records is not state.storage:
            available = await state.records.ready()
        return available
