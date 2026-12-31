from shared.interfaces.repositories.redis_repository import IRedisRepository


class GetManagerMessageUserUseCase:
    def __init__(self, repository: IRedisRepository):
        self._repository = repository

    async def execute(self, manager_message_id: int) -> int | None:
        return await self._repository.get_manager_message_user(manager_message_id)
