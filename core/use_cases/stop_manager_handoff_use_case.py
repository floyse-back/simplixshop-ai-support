from shared.interfaces.repositories.redis_repository import IRedisRepository


class StopManagerHandoffUseCase:
    def __init__(self, repository: IRedisRepository):
        self._repository = repository

    async def execute(self, manager_message_id: int) -> int | None:
        return await self._repository.stop_handoff(manager_message_id)
